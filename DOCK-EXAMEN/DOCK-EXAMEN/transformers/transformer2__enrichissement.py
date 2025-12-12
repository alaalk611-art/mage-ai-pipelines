import pandas as pd
import requests
import re

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer

@transformer
def enrich_geography(data, *args, **kwargs):
    """
    Enrich geographic data for missing postal codes using an API.
    Divides the dataset into those with valid postal codes and those requiring enrichment.
    """
    # Load DataFrames
    orders_df, country_df, returns_df, discount_df = [pd.DataFrame(d) if isinstance(d, list) else d for d in data]

    # Normalize column names
    orders_df.columns = orders_df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
    country_df.columns = country_df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')

    # Normalize postal codes
    def normalize_postal_code(postal_code):
        if pd.isna(postal_code):
            return None
        postal_code = str(postal_code)
        match = re.search(r'\d+', postal_code)
        return match.group(0).zfill(5) if match else None

    orders_df['postal_code'] = orders_df['postal_code'].apply(normalize_postal_code)

    # Divide rows into those with and without postal codes
    df_with_postal_code = orders_df[orders_df['postal_code'].notna()]
    df_without_postal_code = orders_df[orders_df['postal_code'].isna()]

    # Prepare rows for API calls
    rows_to_enrich = df_without_postal_code[['city_adress_facturation', 'state_adress_facturation', 'alpha_2_code']].drop_duplicates()
    rows_to_enrich = rows_to_enrich.rename(columns={
        'city_adress_facturation': 'city',
        'state_adress_facturation': 'state_name',
        'alpha_2_code': 'country_name'
    })

    # Cache for API responses
    geo_cache = {}

    # API Call Function
    def fetch_geography_data(row):
        """
        Call OpenDataSoft API to enrich geographic data.
        """
        base_url = "https://data.opendatasoft.com/api/explore/v2.1/catalog/datasets/geonames-postal-code@public/records"
        params = {
            "where": f'country_code="{row["country_name"]}" AND place_name="{row["city"]}" AND admin_name1="{row["state_name"]}"',
            "limit": 1,
        }
        key = (row['country_name'], row['city'], row['state_name'])
        if key not in geo_cache:
            try:
                response = requests.get(base_url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    records = data.get('records', [])
                    if records:
                        fields = records[0].get('record', {}).get('fields', {})
                        geo_cache[key] = {
                            'postal_code': normalize_postal_code(fields.get('postal_code', None)),
                            'latitude': fields.get('latitude', None),
                            'longitude': fields.get('longitude', None),
                            'region_name': fields.get('admin_name2', 'Unknown Region'),
                            'continent': fields.get('continent', 'Unknown Continent'),
                        }
                    else:
                        geo_cache[key] = {'postal_code': None, 'latitude': None, 'longitude': None,
                                          'region_name': 'Unknown Region', 'continent': 'Unknown Continent'}
                else:
                    print(f"API error {response.status_code} for {key}")
                    geo_cache[key] = {'postal_code': None, 'latitude': None, 'longitude': None,
                                      'region_name': 'Unknown Region', 'continent': 'Unknown Continent'}
            except requests.exceptions.RequestException as e:
                print(f"Error fetching data for {key}: {e}")
                geo_cache[key] = {'postal_code': None, 'latitude': None, 'longitude': None,
                                  'region_name': 'Unknown Region', 'continent': 'Unknown Continent'}
        return geo_cache[key]

    # Apply enrichment for rows without postal codes
    rows_to_enrich.apply(fetch_geography_data, axis=1)

    # Combine enriched rows and rows with postal codes
    enriched_geography = pd.DataFrame.from_records(
        [{
            'geo_id': index + 1,  # Incrementing geo_id
            'city': row['city'],
            'code_postal': geo_cache.get((row['country_name'], row['city'], row['state_name']), {}).get('postal_code'),
            'state_name': row['state_name'],
            'country_name': row['country_name'],
            'region_name': geo_cache.get((row['country_name'], row['city'], row['state_name']), {}).get('region_name'),
            'continent': geo_cache.get((row['country_name'], row['city'], row['state_name']), {}).get('continent'),
            'latitude': geo_cache.get((row['country_name'], row['city'], row['state_name']), {}).get('latitude'),
            'longitude': geo_cache.get((row['country_name'], row['city'], row['state_name']), {}).get('longitude')
        } for index, row in rows_to_enrich.iterrows()]
    )

    enriched_geography = enriched_geography.drop_duplicates()

    # Combine both datasets
    final_dim_geography = pd.concat([df_with_postal_code, enriched_geography], ignore_index=True)

    return final_dim_geography
