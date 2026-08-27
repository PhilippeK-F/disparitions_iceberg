import pandas as pd
import numpy as np
import os
from dotenv import load_dotenv

load_dotenv()

def load_and_clean_data():
    """
    Charge et nettoie les données brutes.
    Gère les valeurs 'NA', normalise les colonnes et fusionne les jeux de données.
    """
    raw_path = os.getenv("DATA_RAW_PATH")
    
    # Chemins complets
    path_disparitions = os.path.join(raw_path, "disparitions_mineurs_france_1980_2026.csv")
    path_divorces = os.path.join(raw_path, "contexte_divorce_france.csv")

    # Vérification existence fichiers
    if not os.path.exists(path_disparitions):
        raise FileNotFoundError(f"Le fichier {path_disparitions} est introuvable.")
    if not os.path.exists(path_divorces):
        raise FileNotFoundError(f"Le fichier {path_divorces} est introuvable.")

# --- LECTURE ROBUSTE ---
    # On force la lecture en CSV standard (virgule) avec encodage UTF-8
    # On utilise 'on_bad_lines' pour ignorer d'éventuelles lignes mal formées
    
    try:
        # Essai 1 : Séparateur Virgule (Standard CSV)
        df_disparitions = pd.read_csv(path_disparitions, sep=',', encoding='utf-8', on_bad_lines='skip')
    except Exception as e:
        print(f"Erreur lecture virgule : {e}")
        try:
            # Essai 2 : Séparateur Tabulation (Si le fichier a changé)
            df_disparitions = pd.read_csv(path_disparitions, sep='\t', encoding='utf-8', on_bad_lines='skip')
        except Exception:
            # Essai 3 : Encodage Latin-1 (Parfois nécessaire pour les vieux fichiers Windows)
            df_disparitions = pd.read_csv(path_disparitions, sep=',', encoding='latin-1', on_bad_lines='skip')

    try:
        df_divorces = pd.read_csv(path_divorces, sep=',', encoding='utf-8', on_bad_lines='skip')
    except Exception:
        df_divorces = pd.read_csv(path_divorces, sep='\t', encoding='utf-8', on_bad_lines='skip')

    # Nettoyage immédiat des noms de colonnes (espaces invisibles)
    df_disparitions.columns = df_disparitions.columns.str.strip()
    df_divorces.columns = df_divorces.columns.str.strip()

    # DEBUG : Affichage dans le terminal
    print(f"Colonnes détectées : {df_disparitions.columns.tolist()}")

    # Nettoyage des noms de colonnes (supprimer les espaces invisibles)
    df_disparitions.columns = df_disparitions.columns.str.strip()
    df_divorces.columns = df_divorces.columns.str.strip()

    # Vérification explicite de la colonne critique
    if 'total_signalements' not in df_disparitions.columns:
        raise KeyError(f"La colonne 'total_signalements' est introuvable. Colonnes disponibles : {df_disparitions.columns.tolist()}")

    # --- NETTOYAGE DES DONNÉES ---
    
    # Remplacement des 'NA' textuels par de vrais NaN
    df_disparitions = df_disparitions.replace('NA', np.nan)
    df_divorces = df_divorces.replace('NA', np.nan)
    
    # Conversion des colonnes numériques avec extraction robuste des chiffres
    cols_numeriques = ['total_signalements', 'nb_fugues', 'nb_enlevements_parentaux', 'nb_inquietantes']
    
    for col in cols_numeriques:
        if col in df_disparitions.columns:
            # Force le type string, extrait le premier groupe de chiffres, convertit en float
            df_disparitions[col] = df_disparitions[col].astype(str).str.extract(r'(\d+)').astype(float)

    # Nettoyage spécifique pour les divorces (colonne valeur)
    if 'valeur' in df_divorces.columns:
        df_divorces['valeur'] = df_divorces['valeur'].astype(str).str.extract(r'(\d+\.?\d*)').astype(float)

    # --- INDICATEUR DE FIABILITÉ ---
    def define_reliability(row):
        if pd.isna(row.get('total_signalements')):
            return 'missing'
        year = row['annee']
        note = str(row.get('note_contextuelle', '')).lower()
        
        if 2000 <= year <= 2004:
            return 'large_definition'
        if year == 2010:
            return 'estimate'
        if year == 2017:
            return 'large_definition'
        if 2022 <= year <= 2025:
            return 'high_reliability'
        if year == 2009:
            return 'high_reliability'
        if year == 1991:
            return 'estimate'
        
        return 'standard'

    df_disparitions['fiabilite'] = df_disparitions.apply(define_reliability, axis=1)

    return df_disparitions, df_divorces