from flask import *
from bdd_connect import close_connection
import webbrowser
import os

from flask_socketio import SocketIO

# Importation des routes
from routes.routes_online import create_online_routes
from routes.routes_test import test_bp
from routes.routes_historique import historique_bp
from routes.routes_jeu import jeu_bp
from routes.routes_compte import compte_bp
from routes.routes_interface import interface_bp
from routes.routes_local import local_bp

# Configuration de l'application
app = Flask(__name__)
app.config['SECRET_KEY'] = 'sjcHTça5l(11!ù)/fd4BG"'
app.secret_key = "sjcHTça5l(11!ù)/fd4BG"
socketio = SocketIO(app)

# Enregistrement des Blueprints
app.register_blueprint(local_bp)
app.register_blueprint(create_online_routes(socketio))
app.register_blueprint(test_bp)
app.register_blueprint(historique_bp)
app.register_blueprint(jeu_bp)
app.register_blueprint(interface_bp)
app.register_blueprint(compte_bp)

@app.route("/")
def main():
    """cette route permet de lancer la page d'accueil si l'utilisateur est connecté, sinon la page de connexion"""
    try:
        session["id_joueur"]
        session["pseudo"]
        session["niveau"]
        session["couleur_favorite"]
        return render_template("accueil.html", pseudo=session["pseudo"], niveau=session["niveau"])
    except:
        return render_template("connexion.html")


@app.errorhandler(404)
def not_found(e):
    """cette route permet de gérer les erreurs 404"""
    return render_template("404.html")

@app.teardown_appcontext
def fermeture(exception):
    """Ferme la connexion à la base de données"""
    close_connection(exception)

if __name__ == "__main__":
    # webbrowser.open("http://127.0.0.1:5000")  # ouverture automatique du navigateur avec la racine du serveur
    socketio.run(app, debug=True, host='0.0.0.0', use_reloader=True)
