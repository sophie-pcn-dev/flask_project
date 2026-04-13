from flask import Flask, render_template,  request, redirect, url_for, session, flash
from models import (cancel_commande, add_commande, list_commandes_par_date, list_produits, connect_admin_login, list_commandes, stats_commandes_categorie)
# # from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)

app.secret_key = '123key'
# csrf = CSRFProtect(app)

@app.route('/')
def index():
    produits = list_produits()
    return render_template('base.html', view_produits=produits)

@app.route('/commande', methods=['POST'])
def passer_commande():
    
    etablissement = request.form['etablissement']
    produit_id = request.form['produit_id']
    quantite = request.form['quantite']

    success, message = add_commande(etablissement, produit_id, quantite)

    if not success:
        flash(message, "error")
    else:
        flash("Commande créée avec succès", "success")

    return redirect(url_for('index'))


@app.route('/admin/cancel/<int:commande_id>')
def annuler_commande(commande_id):
    cancel_commande(commande_id)
    flash('Commande annulée avec succès !', 'success')
    return redirect(url_for('admin_dashboard'))

# PARTIE ADMINISTRATEUR = BACKOFFICE

@app.route('/admin/login', methods=['GET', 'POST'])
def login_admin():
    email = ''
    password = ''
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

    #Sélectionner email + mot de passe en utiisant la fonction...
    admin_connect = connect_admin_login(email, password) 
    if  admin_connect and  admin_connect['password'] == password:
        session['id_admin'] =  admin_connect['id']
        session['admin_nom_prenom'] = f"{admin_connect['nom']} {admin_connect['prenom']}"
        session['role'] =  admin_connect['role']
        # flash("Admin - Connexion réussie","success")
        return redirect(url_for('admin_dashboard'))
    else:
        email = ''
        # flash("Admin - Email ou mot de passe incorrecte", "error")  

    return render_template('admin/login.html', email=email)


@app.route('/admin')
def admin_dashboard():
    if 'id_admin' not in session:
        flash("Veuillez vous connecter en tant qu'administrateur", "error")
        return redirect(url_for('login_admin'))
    
    date_filtre = request.args.get('date')
    # afficher commande mais ajout du filtre
    if date_filtre:
        commandes = list_commandes_par_date(date_filtre)
    else:
        commandes = list_commandes()
    # stats commandes : soit total des commandes par catégorie
    stats = stats_commandes_categorie()

    return render_template(
        'admin/admin_dashboard.html',
        admin_nom_prenom=session.get('admin_nom_prenom'),
        id_admin=session.get('id_admin'),
        view_commandes=commandes,
        stats_commandes=stats,
    )

@app.route('/admin/logout', methods=['GET'])
def logout_admin():
    session.clear()
    return redirect(url_for('login_admin'))

if __name__ == '__main__' :
    app.run(debug=True) 
