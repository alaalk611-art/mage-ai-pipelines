import pandas as pd
import os
import pandas as pd
import mysql.connector


import os
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test



@data_loader
def load_tables_from_mysql(*args, **kwargs):
    """
    Charger les tables depuis MySQL en utilisant la commande 'SHOW TABLES'
    """
    # Charger la configuration à partir du fichier YAML
    config_path = r'C:\Users\Dell\Desktop\DOCK-EXAMEN\mage_data\io_config.yaml' # Ajustez le chemin si nécessaire
    config_profile = 'eseo'  # Utiliser la section 'eseo' du fichier YAML

    # Utiliser le loader pour récupérer la configuration MySQL
    loader = ConfigFileLoader(config_path, config_profile)
    mysql_config = loader.load()

    # Extraire les informations de connexion à MySQL
    mysql_host = mysql_config['MYSQL_HOST']
    mysql_user = mysql_config['MYSQL_USER']
    mysql_password = mysql_config['MYSQL_PASSWORD']
    mysql_database = mysql_config['MYSQL_DATABASE']
    mysql_port = mysql_config['MYSQL_PORT']

    # Connexion à la base de données MySQL
    try:
        connection = mysql.connector.connect(
            host=mysql_host,
            user=mysql_user,
            password=mysql_password,
            database=mysql_database,
            port=mysql_port
        )
        print("Connexion à MySQL réussie.")

        # Exécuter la commande SHOW TABLES pour lister toutes les tables
        cursor = connection.cursor()
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()  # Récupérer toutes les tables

        # Afficher les tables dans la console
        print("Tables dans la base de données :")
        for table in tables:
            print(table[0])  # Afficher le nom de chaque table

    except Exception as e:
        print(f"Erreur de connexion ou d'exécution de la requête : {e}")
        return None
    finally:
        # Fermer la connexion MySQL
        if connection.is_connected():
            connection.close()
            print("Connexion MySQL fermée.")

    return tables