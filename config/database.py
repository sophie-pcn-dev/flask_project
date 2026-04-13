import mysql.connector
from mysql.connector import Error

def create_connection():
  
    try:
        # Configuration pour votre localhost
        connection = mysql.connector.connect(
            host='localhost',
            database='bdd_boulangerie',     
            user='root',             
            password='',                  
            charset='utf8mb4',
            collation='utf8mb4_general_ci'  
        )
        if connection.is_connected():
            print("Connexion réussie")
            return connection
    except Error as e:
        print(f"Erreur lors de la connexion {e}")
        return None
    
def close_connection(connection): 
    if connection and connection.is_connected():
        connection.close()
        print('connexion fermée')