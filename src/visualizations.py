import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

def create_timeline_chart(df_disparitions):
    if df_disparitions.empty:
        return go.Figure() # Retourne un graphique vide si pas de données

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    df_high = df_disparitions[df_disparitions['fiabilite'] == 'high_reliability']
    df_large = df_disparitions[df_disparitions['fiabilite'] == 'large_definition']
    df_estimate = df_disparitions[df_disparitions['fiabilite'] == 'estimate']

    # 1. Haute fiabilité
    if not df_high.empty:
        fig.add_trace(go.Scatter(
            x=df_high['annee'], y=df_high['total_signalements'],
            mode='lines+markers', name='Données Détaillées',
            line=dict(color='#00CCFF', width=3)
        ))

    # 2. Définition large
    if not df_large.empty:
        fig.add_trace(go.Scatter(
            x=df_large['annee'], y=df_large['total_signalements'],
            mode='lines+markers', name='Définition Large',
            line=dict(color='#FFA500', width=2, dash='dash')
        ))

    # 3. Estimations
    if not df_estimate.empty:
        fig.add_trace(go.Scatter(
            x=df_estimate['annee'], y=df_estimate['total_signalements'],
            mode='markers', name='Estimations',
            marker=dict(color='#00FF00', size=10, symbol='circle-open', line_width=2)
        ))

    # Annotations (dynamiques selon la plage, mais on garde les fixes pour l'exemple)
    # On pourrait filtrer les annotations par la plage d'années ici si besoin
    annotations = [
        dict(x=2006, y=45000, text="Création Alerte", showarrow=True, ax=0, ay=-40, 
             font=dict(color="white"), bgcolor="rgba(0,0,0,0.8)", bordercolor="white", borderwidth=1),
        dict(x=2009, y=47000, text="116 000", showarrow=True, ax=0, ay=-40, 
             font=dict(color="white"), bgcolor="rgba(0,0,0,0.8)", bordercolor="white", borderwidth=1),
        dict(x=2017, y=50000, text="Réforme Divorce", showarrow=False, 
             font=dict(color="white"), bgcolor="rgba(0,0,0,0.8)", bordercolor="white", borderwidth=1),
        dict(x=2020, y=40000, text="Covid-19", showarrow=True, ax=0, ay=-40, 
             font=dict(color="white"), bgcolor="rgba(0,0,0,0.8)", bordercolor="white", borderwidth=1)
    ]

    fig.update_layout(
        title="Évolution des signalements (Période sélectionnée)",
        xaxis_title="Année",
        yaxis_title="Nombre de signalements",
        annotations=annotations,
        template="none",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color="white", family="Arial"),
        xaxis=dict(gridcolor='#333333', zerolinecolor='#555555', tickfont=dict(color="white")),
        yaxis=dict(gridcolor='#333333', zerolinecolor='#555555', tickfont=dict(color="white")),
        legend=dict(font=dict(color="white")),
        height=600,
        hovermode="x unified",
        margin=dict(l=60, r=20, t=60, b=60)
    )
    
    return fig

def create_breakdown_chart(df_disparitions):
    # Filtrer les lignes ayant les 3 catégories
    df_viz = df_disparitions.dropna(subset=['nb_fugues', 'nb_enlevements_parentaux', 'nb_inquietantes'])
    
    if df_viz.empty:
        return None

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_viz['annee'], y=df_viz['nb_fugues'],
        mode='lines+markers', stackgroup='one',
        name='Fugues',
        line=dict(width=0.5, color='#00CCFF'),
        fillcolor='rgba(0, 204, 255, 0.5)'
    ))
    
    fig.add_trace(go.Scatter(
        x=df_viz['annee'], y=df_viz['nb_enlevements_parentaux'],
        mode='lines+markers', stackgroup='one',
        name='Enlèvements',
        line=dict(width=0.5, color='#FFA500'),
        fillcolor='rgba(255, 165, 0, 0.5)'
    ))

    fig.add_trace(go.Scatter(
        x=df_viz['annee'], y=df_viz['nb_inquietantes'],
        mode='lines+markers', stackgroup='one',
        name='Inquiétantes',
        line=dict(width=0.5, color='#FF4444'),
        fillcolor='rgba(255, 68, 68, 0.5)'
    ))

    fig.update_layout(
        title="Répartition par type",
        template="none",
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color="white", family="Arial"),
        xaxis=dict(gridcolor='#333333', tickfont=dict(color="white")),
        yaxis=dict(gridcolor='#333333', tickfont=dict(color="white")),
        legend=dict(font=dict(color="white")),
        height=400,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    return fig