import streamlit as st
import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import plotly.io as pio
import json
import urllib.request
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from fpdf import FPDF
import io
import base64

pio.templates.default = "plotly_dark"

from src.data_processing import load_and_clean_data
from src.visualizations import create_timeline_chart, create_breakdown_chart

load_dotenv()

APP_TITLE = os.getenv("APP_TITLE")
if not APP_TITLE:
    APP_TITLE = "Disparitions d'Enfants : Comprendre l'Iceberg (1980-2026)"

st.set_page_config(page_title=APP_TITLE, layout="wide", initial_sidebar_state="expanded")

# --- STYLE ---
st.markdown("""
    <style>
    .main { background-color: #0e1117 !important; }
    .block-container { background-color: #0e1117 !important; padding-top: 2rem; }
    h1, h2, h3 { color: #ffffff !important; font-family: 'Helvetica Neue', sans-serif; }
    p, li, div, span, label { color: #e0e0e0 !important; }
    .stAlert { background-color: #262730 !important; color: #ffffff !important; border-color: #4a4b50; }
    .metric-card { background-color: #1f2129; padding: 20px; border-radius: 10px; border: 1px solid #333; text-align: center; margin-bottom: 20px; }
    .metric-value { font-size: 2.5em; font-weight: bold; color: #00CCFF; }
    .metric-label { font-size: 1.1em; color: #aaaaaa; }
    .warning-box { background-color: #332b2b; border-left: 5px solid #ff4444; padding: 15px; margin: 20px 0; border-radius: 4px; color: #e0e0e0; }
    .source-table { width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 0.9em; }
    .source-table th, .source-table td { border: 1px solid #444; padding: 10px; text-align: left; }
    .source-table th { background-color: #1f2129; color: #00CCFF; }
    .badge { padding: 4px 8px; border-radius: 4px; font-size: 0.8em; font-weight: bold; }
    .badge-official { background-color: #006400; color: white; }
    .badge-simulated { background-color: #800080; color: white; }
    </style>
""", unsafe_allow_html=True)

# --- FONCTIONS UTILITAIRES ---
def create_pdf_report(df_kpi, range_annees):
    """Génère un PDF simple du rapport"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Titre
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "Rapport : Disparitions d'Enfants (1980-2026)", ln=True, align='C')
    pdf.ln(10)
    
    # Contexte
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 10, "Ce rapport est généré automatiquement depuis l'application de visualisation de données.\nObjectif : Sensibilisation sans alarmisme. Derrière chaque point, il y a un enfant.")
    pdf.ln(5)
    
    # Période
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, f"Période analysée : {range_annees[0]} - {range_annees[1]}", ln=True)
    pdf.ln(5)
    
    # KPIs
    if not df_kpi.empty:
        last_y = int(df_kpi['annee'].max())
        last_row = df_kpi[df_kpi['annee']==last_y].iloc[0]
        tot = int(last_row['total_signalements'])
        pct = (last_row['nb_fugues']/tot)*100 if tot>0 else 0
        
        pdf.set_fill_color(200, 220, 255)
        pdf.cell(0, 10, f"Chiffres Clés (Année {last_y}) :", ln=True, fill=True)
        pdf.ln(5)
        pdf.cell(90, 10, f"Total Signalements : {tot:,}", ln=False)
        pdf.cell(90, 10, f"Part des Fugues : {pct:.1f}%", ln=True)
        pdf.cell(0, 10, "Taux de résolution estimé : ~98%", ln=True)
        pdf.ln(10)
    
    # Avertissement
    pdf.set_text_color(200, 0, 0)
    pdf.set_font("Arial", 'I', 10)
    pdf.multi_cell(0, 10, "ATTENTION : Certaines données (Âge, Région) sont des simulations statistiques basées sur des ratios qualitatifs et non des comptages officiels. Ce document est à usage pédagogique.")
    pdf.set_text_color(0, 0, 0)
    
    pdf.ln(10)
    pdf.cell(0, 10, "Document généré par l'application Streamlit - Auteur du projet : Philippe Kirstetter-Fender, Data Engineer.", ln=True, align='C')
    
    return bytes(pdf.output(dest='S'))

# --- GEOJSON ---
@st.cache_data
def load_france_geojson():
    url = "https://raw.githubusercontent.com/gregoiredavid/france-geojson/master/regions.geojson"
    try:
        with urllib.request.urlopen(url) as response:
            return json.load(response)
    except:
        return None

# --- CHARGEMENT DONNÉES ---
st.sidebar.title("Filtres & Options")
try:
    df_disparitions, df_divorces = load_and_clean_data()
    raw_path = os.getenv("DATA_RAW_PATH")
    
    # Chargement Âge
    df_age = None
    path_age = os.path.join(raw_path, "disparitions_par_age_france.csv")
    if os.path.exists(path_age):
        df_age = pd.read_csv(path_age, sep=',', engine='python')
        df_age.columns = df_age.columns.str.strip()
        df_age['annee'] = pd.to_numeric(df_age['annee'], errors='coerce')
        df_age['nombre_estime'] = pd.to_numeric(df_age['nombre_estime'], errors='coerce')

    # Chargement Région
    df_region = None
    path_region = os.path.join(raw_path, "disparitions_par_region_france.csv")
    if os.path.exists(path_region):
        df_region = pd.read_csv(path_region, sep=',', engine='python')
        df_region.columns = df_region.columns.str.strip()
        if 'code_region' in df_region.columns:
            df_region["code_region"] = df_region["code_region"].astype(str).str.zfill(2)

    # Filtres
    df_valid_years = df_disparitions.dropna(subset=['total_signalements'])
    annees_dispo = df_valid_years['annee'].dropna().astype(int).sort_values()
    range_annees = st.sidebar.slider("Période", int(annees_dispo.min()), int(annees_dispo.max()), (int(annees_dispo.min()), int(annees_dispo.max())))
    
    mask = (df_disparitions['annee'] >= range_annees[0]) & (df_disparitions['annee'] <= range_annees[1])
    df_filtered = df_disparitions[mask].copy()
    
    show_estimates = st.sidebar.checkbox("Afficher estimations", value=True)
    if not show_estimates:
        df_filtered = df_filtered[df_filtered['fiabilite'] == 'high_reliability']

except Exception as e:
    st.error(f"Erreur chargement : {e}")
    st.stop()

# --- INTERFACE À ONGLETS ---
tab_dashboard, tab_methodo, tab_ml = st.tabs(["📊 Dashboard", "📚 Méthodologie & Données", "🤖 Analyse Prédictive (ML)"])

# === ONGLET 1 : DASHBOARD ===
with tab_dashboard:
    st.title("Dashboard de Suivi")
    
    # Bouton PDF
    col_pdf, col_space = st.columns([1, 10])
    with col_pdf:
        df_kpi_temp = df_filtered.dropna(subset=['total_signalements', 'nb_fugues'])
        if not df_kpi_temp.empty:
            pdf_bytes = create_pdf_report(df_kpi_temp, range_annees)
            st.download_button(
                label="📄 Télécharger PDF",
                data=pdf_bytes,
                file_name=f"rapport_disparitions_{range_annees[0]}_{range_annees[1]}.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    st.markdown("""
    <div style='background-color: #1f2129; padding: 15px; border-radius: 8px; border-left: 6px solid #00CCFF; margin-bottom: 20px;'>
        <p style='margin:0;'>Visualisation sans alarmisme. Derrière chaque point, un enfant.</p>
    </div>
    """, unsafe_allow_html=True)

    # KPIs
    df_kpi = df_filtered.dropna(subset=['total_signalements', 'nb_fugues'])
    if not df_kpi.empty:
        last_y = int(df_kpi['annee'].max())
        last_row = df_kpi[df_kpi['annee']==last_y].iloc[0]
        tot = last_row['total_signalements']
        pct = (last_row['nb_fugues']/tot)*100 if tot>0 else 0
        
        c1,c2,c3 = st.columns(3)
        c1.markdown(f"<div class='metric-card'><div class='metric-label'>Données complètes ({last_y})</div><div class='metric-value'>{int(tot):,}</div></div>", unsafe_allow_html=True)
        c2.markdown(f"<div class='metric-card'><div class='metric-label'>Part des Fugues</div><div class='metric-value'>{pct:.1f}%</div></div>", unsafe_allow_html=True)
        c3.markdown(f"<div class='metric-card'><div class='metric-label'>Enfants retrouvés</div><div class='metric-value' style='color:#00FF00;'>~98%</div></div>", unsafe_allow_html=True)

    st.subheader("1. Évolution globale")
    st.plotly_chart(create_timeline_chart(df_filtered), use_container_width=True)
    
    st.subheader("2. Répartition par type")
    fig_type = create_breakdown_chart(df_filtered)
    if fig_type: st.plotly_chart(fig_type, use_container_width=True)
    else: st.warning("Données détaillées indisponibles.")

    st.subheader("3. Profil par âge (Estimation)")
    if df_age is not None:
        df_age_f = df_age[(df_age['annee']>=range_annees[0]) & (df_age['annee']<=range_annees[1])]
        if not df_age_f.empty:
            st.markdown("<div class='warning-box'>⚠️ Données simulées basées sur les ratios qualitatifs 116 000.</div>", unsafe_allow_html=True)
            fig_age = go.Figure()
            for t in ["0-3 ans", "4-10 ans", "11-15 ans", "16-17 ans"]:
                d = df_age_f[df_age_f['tranche_age']==t]
                if not d.empty: fig_age.add_trace(go.Bar(x=d['annee'], y=d['nombre_estime'], name=t))
            fig_age.update_layout(barmode='stack', template="none", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color="white"), height=500)
            st.plotly_chart(fig_age, use_container_width=True)
    
    st.subheader("4. Carte Régionale")
    if df_region is not None:
        st.markdown("<div class='warning-box'>⚠️ Simulation basée sur la démographie Insee.</div>", unsafe_allow_html=True)
        metric = st.radio("Métrique", ["taux_pour_1000", "nombre_signalements_estime"], horizontal=True)
        geo = load_france_geojson()
        if geo:
            fig_map = px.choropleth_mapbox(df_region, geojson=geo, locations="code_region", featureidkey="properties.code", color=metric, color_continuous_scale="Reds", mapbox_style="carto-positron", zoom=4.5, center={"lat": 46.6, "lon": 2.5})
            fig_map.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(color="white"))
            st.plotly_chart(fig_map, use_container_width=True)

# === ONGLET 2 : MÉTHODOLOGIE & EXPORT ===
with tab_methodo:
    st.title("Méthodologie & Téléchargement des Données")
    st.markdown("""
    Transparence radicale : vous pouvez télécharger ici les jeux de données nettoyés utilisés par l'application.
    """)

    # Tableau des sources
    data_sources = [
        {"Dataset": "Évolution Temporelle", "Source": "Min. Intérieur, 116 000", "Type": "Mixte", "Note": "Trous 1980-1990, 2011-2021."},
        {"Dataset": "Répartition par Âge", "Source": "Simulation interne", "Type": "🟣 Simulé", "Note": "Basé sur ratios qualitatifs."},
        {"Dataset": "Carte Régionale", "Source": "Simulation + Insee", "Type": "🟣 Simulé", "Note": "Corrélation densité population."},
    ]
    df_sources = pd.DataFrame(data_sources)
    st.markdown(f"""
    <table class="source-table">
        <thead><tr><th>Jeu de données</th><th>Source</th><th>Confiance</th><th>Note</th></tr></thead>
        <tbody>
            {''.join([f"<tr><td>{r['Dataset']}</td><td>{r['Source']}</td><td><span class='badge badge-{'official' if 'Officiel' in r['Type'] else 'simulated'}'>{r['Type']}</span></td><td>{r['Note']}</td></tr>" for _, r in df_sources.iterrows()])}
        </tbody>
    </table>
    """, unsafe_allow_html=True)

    st.subheader("📥 Télécharger les Données Brutes (CSV)")
    st.markdown("Ces fichiers sont prêts à être réutilisés (Excel, R, Python).")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if not df_disparitions.empty:
            csv_main = df_disparitions.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Données Temporelles", csv_main, "disparitions_temporelles.csv", "text/csv", key='dl_main')
    
    with col2:
        if df_age is not None:
            csv_age = df_age.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Données par Âge", csv_age, "disparitions_age.csv", "text/csv", key='dl_age')
            
    with col3:
        if df_region is not None:
            csv_reg = df_region.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Données Régionales", csv_reg, "disparitions_regions.csv", "text/csv", key='dl_reg')

# === ONGLET 3 : MACHINE LEARNING ===
with tab_ml:
    st.title("🤖 Analyse Prédictive (Machine Learning)")
    st.warning("⚠️ **Avertissement :** Les résultats sont des tendances mathématiques sur des données discontinues. À interpréter avec prudence.")

    df_ml = df_disparitions.dropna(subset=['total_signalements']).copy()
    
    if len(df_ml) < 5:
        st.error("Pas assez de données valides.")
    else:
        X = df_ml['annee'].values.reshape(-1, 1)
        y = df_ml['total_signalements'].values
        
        model_rf = RandomForestRegressor(n_estimators=100, random_state=42)
        model_lr = LinearRegression()
        model_rf.fit(X, y)
        model_lr.fit(X, y)
        
        last_year = int(X.max())
        future_years = np.array([[last_year + 1], [last_year + 2], [last_year + 3]])
        future_years_flat = future_years.flatten()
        
        pred_rf = model_rf.predict(future_years)
        pred_lr = model_lr.predict(future_years)
        
        train_pred = model_rf.predict(X)
        mse = np.mean((y - train_pred) ** 2)
        std_err = np.sqrt(mse)
        
        lower_bound = pred_rf - 1.96 * std_err
        upper_bound = pred_rf + 1.96 * std_err
        
        fig_ml = go.Figure()
        fig_ml.add_trace(go.Scatter(x=df_ml['annee'], y=df_ml['total_signalements'], mode='lines+markers', name='Historique', line=dict(color='#00CCFF', width=3)))
        fig_ml.add_trace(go.Scatter(x=future_years_flat, y=pred_rf, mode='lines+markers', name='Prédiction RF', line=dict(color='#FFA500', width=3, dash='dot')))
        fig_ml.add_trace(go.Scatter(x=np.concatenate([future_years_flat, future_years_flat[::-1]]), y=np.concatenate([upper_bound, lower_bound[::-1]]), fill='toself', fillcolor='rgba(255, 165, 0, 0.2)', line=dict(color='rgba(255,255,255,0)'), name='Intervalle 95%'))
        fig_ml.add_trace(go.Scatter(x=future_years_flat, y=pred_lr, mode='lines', name='Tendance Linéaire', line=dict(color='white', width=1, dash='dash')))
        
        fig_ml.update_layout(title=f"Projection 2026-{last_year+3}", template="none", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color="white"), height=600)
        st.plotly_chart(fig_ml, use_container_width=True)
        
        c1, c2 = st.columns(2)
        c1.metric(f"Prédiction {last_year+1}", f"{int(pred_rf[0]):,}")
        c2.metric(f"Prédiction {last_year+2}", f"{int(pred_rf[1]):,}")

st.markdown("---")
st.caption("Projet pédagogique. Urgence : 116 000.")