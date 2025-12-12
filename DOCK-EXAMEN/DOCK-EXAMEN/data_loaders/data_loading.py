import io
import pandas as pd
import requests
from pandas import DataFrame

if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

# Path to the io_config.yaml file
config_path = 'io_config.yaml'  # Use relative path
config_profile = 'default'      # Use 'default' profile for this test

# Test query
query = "SHOW TABLES;"  # Example query to list tables in the database

try:
    with MySQL.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
        result = loader.load(query)
        print("Connection successful! Tables in the database:", result)
except Exception as e:
    print("Connection failed:", e)
