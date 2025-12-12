import pandas as pd
import requests
from unidecode import unidecode  # Import direct de la fonction `unidecode`

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

@transformer
def clean_data(data, *args, **kwargs):
    """
    Nettoie les colonnes et normalise les données texte :
    - Nettoie les noms des colonnes (minuscules, sans espace ni caractères spéciaux).
    - Supprime les accents et normalise les caractères dans les colonnes texte.
    - Effectue des transformations spécifiques comme l'extraction des parties numériques.
    """
    # Charger les DataFrames depuis le Data Loader
    orders_df, country_df, returns_df, discount_df = [pd.DataFrame(d) if isinstance(d, list) else d for d in data]

    # ---- Nettoyage des noms de colonnes ----
    def clean_columns(df):
        """
        Standardise les noms des colonnes :
        - Enlève les espaces.
        - Remplace les caractères spéciaux par des underscores (_).
        - Convertit en minuscules.
        """
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace(r'[^\w]', '_', regex=True)
        return df

    # Appliquer le nettoyage des colonnes
    orders_df = clean_columns(orders_df)
    country_df = clean_columns(country_df)
    returns_df = clean_columns(returns_df)
    discount_df = clean_columns(discount_df)

    # ---- Suppression des accents et normalisation ----
    def normalize_text(text):
        """
        Supprime les accents et remplace les caractères spéciaux dans les colonnes texte.
        - Exemple : 'Été-2023' → 'Ete 2023'
        """
        if pd.isna(text):
            return text
        # Utiliser la fonction `unidecode` directement
        return unidecode(str(text)).replace('-', ' ').replace('_', ' ')

    # Colonnes à normaliser dans `orders_df`
    for col in ['city', 'state', 'customer_id', 'discount_name']:
        if col in orders_df.columns:
            orders_df[col] = orders_df[col].apply(normalize_text)

    # Colonnes à normaliser dans `country_df`
    for col in ['country_name']:
        if col in country_df.columns:
            country_df[col] = country_df[col].apply(normalize_text)

    # ---- Transformations spécifiques ----
    # Extraire uniquement la partie numérique de `Customer ID` (par exemple : SB-2029018 → 2029018)
    if 'customer_id' in orders_df.columns:
        orders_df['customer_id_numeric'] = orders_df['customer_id'].str.extract('(\d+)')

    # ---- Retour des DataFrames nettoyés ----
    return orders_df, country_df, returns_df, discount_df


