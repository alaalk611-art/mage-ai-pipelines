import pandas as pd
import os
import mysql.connector
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test



@data_loader
def load_data_from_excel(*args, **kwargs):
    """
    Load data from Excel and JSON files and return DataFrames.
    """
    # File paths
    excel_file_path = '/home/src/Data/Dataset_eval_final (1).xlsx'
    json_file_path = '/home/src/Data/discount_eval (1).json'

    # Ensure the files exist
    if not os.path.exists(excel_file_path):
        raise FileNotFoundError(f"Excel file not found at {excel_file_path}")
    if not os.path.exists(json_file_path):
        raise FileNotFoundError(f"JSON file not found at {json_file_path}")

    # Load Excel sheets as DataFrames
    try:
        orders_df = pd.read_excel(excel_file_path, sheet_name='Orders')
        country_df = pd.read_excel(excel_file_path, sheet_name='Country')
        returns_df = pd.read_excel(excel_file_path, sheet_name='Returns')
    except Exception as e:
        raise ValueError(f"Error reading Excel file: {e}")

    # Load JSON as DataFrame
    try:
        discount_df = pd.read_json(json_file_path)
    except Exception as e:
        raise ValueError(f"Error reading JSON file: {e}")

    

    # Return DataFrames
    return orders_df, country_df, returns_df, discount_df


    
