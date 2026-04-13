from config.database import create_connection, close_connection

def list_produits():
    connection = create_connection()
    if not connection :
        return []
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM produits ORDER BY prix ASC")
        return cursor.fetchall()
    
    except Exception as e : 
        print(f"Erreur liste boutique services {e}")
        return []
    
    finally: 
        close_connection(connection)

def add_commande(etablissement, produit_id, quantite):
    
    #verifier si la prop etablissement contient "lycee" ou "ecole"
    etablissement = etablissement.lower()
    if "ecole" not in etablissement and "lycee" not in etablissement:
        return False, "L'établissement doit contenir « école » ou « lycée »"
    
    # Vérifier la quantité maximale par catégorie
    connection = create_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute('''
        SELECT p.categorie, SUM(c.quantite) as total_quantite
        FROM commandes c
        JOIN produits p ON c.produit_id = p.id
        WHERE p.categorie = (SELECT categorie FROM produits WHERE id = %s)
        AND c.statut = 'active'
    ''', (produit_id,))
    
    
    result = cursor.fetchone()

    total_actuel = result['total_quantite'] if result and result['total_quantite'] is not None else 0
    quantite = int(quantite)
    if total_actuel + quantite > 300:
        return False, "Quantité maximale de 300 atteinte"
    
    cursor.execute('''
        INSERT INTO commandes (etablissement, produit_id, quantite, statut)
        VALUES (%s, %s, %s, 'active')
    ''', (etablissement, produit_id, quantite))

    connection.commit()
    cursor.close()
    close_connection(connection)

    return True, "Commande créée"

    
def list_commandes():
    connection = create_connection()
    if not connection :
        return []
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM commandes")
        return cursor.fetchall()
    
    except Exception as e : 
        print(f"Erreur liste commande backoffice {e}")
        return []
    
    finally: 
        close_connection(connection)    
        
        
def stats_commandes_categorie():
    connection = create_connection()
    if not connection:
        return []

    try:
        cursor = connection.cursor(dictionary=True)
        query = """ SELECT p.nom AS categorie, COUNT(c.id) AS total FROM commandes c JOIN produits p ON c.produit_id = p.id GROUP BY p.nom """
        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        close_connection(connection)

def list_commandes_par_date(date):
    connection = create_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(""" SELECT *FROM commandes WHERE DATE(date_commande) = %s """, (date,))

    commandes = cursor.fetchall()

    cursor.close()
    close_connection(connection)

    return commandes

    
def cancel_commande(commande_id):
    connection = create_connection()
    cursor = connection.cursor()

    query = "UPDATE commandes SET statut = %s WHERE id = %s"
    cursor.execute(query, ("inactive", commande_id))

    connection.commit()
    cursor.close()
    connection.close()


def connect_admin_login(email, password):
    connection = create_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM admins WHERE email = %s AND password = %s"
        cursor.execute(query, (email, password))
        login_user = cursor.fetchone()
        return login_user
       
    except Exception as e:
        print(f"Admin - Erreur système : {e}")
        return False
    finally:
        close_connection(connection)