from mage_ai.settings.repo import get_repo_path
from mage_ai.io.config import ConfigFileLoader
from mage_ai.io.mysql import MySQL
from os import path
import pandas as pd

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter

@data_exporter
def export_data_to_mysql(data: dict, *args, **kwargs) -> None:
    """
    Exports dimensions and fact tables to a MySQL database.
    - Uses `io_config.yaml` for configuration.
    - Exports each DataFrame to a separate table in MySQL.
    """
    # Path to the configuration file
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'eseo'

    # Mapping of table names to DataFrames
    table_mapping = {
        'dim_customer': data.get('dim_customer', pd.DataFrame()),
        'dim_date': data.get('dim_date', pd.DataFrame()),
        'dim_discount': data.get('dim_discount', pd.DataFrame()),
        'dim_geographie': data.get('dim_geographie', pd.DataFrame()),
        'dim_order_priority': data.get('dim_order_priority', pd.DataFrame()),
        'dim_product': data.get('dim_product', pd.DataFrame()),
        'dim_returned': data.get('dim_returned', pd.DataFrame()),
        'dim_shipping_mode': data.get('dim_shipping_mode', pd.DataFrame()),
        'fact_bridge': data.get('fact_bridge', pd.DataFrame()),
        'fact_orders': data.get('fact_orders', pd.DataFrame()),
        'fact_shipping': data.get('fact_shipping', pd.DataFrame()),
    }

    # Export DataFrames to MySQL
    with MySQL.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
        for table_name, df in table_mapping.items():
            if df.empty:
                print(f"Skipping export for `{table_name}`: DataFrame is empty.")
                continue
            
            print(f"Exporting table `{table_name}` to MySQL...")
            loader.export(
                df,
                schema_name=None,  # Use None if you don't have a specific schema
                table_name=table_name,
                if_exists='replace',  # 'replace' will replace existing data
                index=False  # Do not include pandas index
            )
            print(f"Table `{table_name}` exported successfully.")
