from flask import *
from bdd_connect import get_db
from connexion_inscription import *
from jeu_local import *

compte_bp = Blueprint('compte', __name__)

@compte_bp.route("/connexion", methods=["POST", "GET"])
def connexion():
    """Cette route permet de connecter un joueur"""
    if request.method == "GET":
        return render_template("connexion.html")
    
    pseudo = request.form['pseudo']
    mdp = request.form['mdp']
    return connexion_jeu(pseudo, mdp)

@compte_bp.route("/inscription", methods=["POST", "GET"])
def inscription():
    """Cette route permet d'inscrire un joueur"""
    if request.method == "GET":
        return render_template("inscription.html")
    
    pseudo = request.form['pseudo']
    mdp = request.form['mdp']
    couleur_favorite = request.form['couleur_favorite']
    return inscription_jeu(pseudo, mdp, couleur_favorite)


@compte_bp.route("/pseudo_tour_actuel", methods=["POST", "GET"])
def pseudo_recuperer_tour_actuel():
    """cette route permet de renvoyer le pseudo du joueur dont c'est le tour et sa couleur"""
    bdd = get_db()
    id_partie = session["id_partie"]
    pseudo, couleur = pseudo_tour_actuel_local(bdd, id_partie)
    return jsonify([pseudo, couleur])

@compte_bp.route("/deconnexion")
def deconnexion():
    """cette route permet de déconnecter un utilisateur"""
    session.clear()
    return redirect("/")

@compte_bp.route("/changement_parametres_compte", methods=["POST"])
def changement_parametres_compte():
    """Cette route permet de changer les paramètres du compte"""
    mdp = request.form['mdp']
    couleur_favorite = request.form['couleur_favorite']
    ancienmdp = request.form['ancien_mdp']
    couleur_favorite = request.form['couleur_favorite']
    return changement_parametres_compte_bdd(mdp, ancienmdp, couleur_favorite)