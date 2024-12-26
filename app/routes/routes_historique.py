
from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room
from historique import *
import hashlib as hs
from gestion import *



historique_bp = Blueprint('historique', __name__)

@historique_bp.route("/historique")
def historique():
    """cette route permet de lancer l'interface de l'historique d'une partie"""
    try:
        id_partie = session["id_partie"]
    except:
        return redirect("/affichage_parties")

    return chargement_hist_initial(id_partie)

@historique_bp.route("/historique_lien/<string:id_partie>")
def historique_lien(id_partie):
    """Cette route permet de lancer l'historique d'une partie"""
    session["id_partie"] = id_partie
    return redirect("/historique")

@historique_bp.route("/precedent", methods=["POST", "GET"])
def precedent():
    """cette route permet de récupérer le plateau à l'état précédent"""
    return historique_precedent()

@historique_bp.route("/suivant", methods=["POST", "GET"])
def suivant():
    """cette route permet de récupérer le plateau à l'état suivant"""
    return historique_suivant()

@historique_bp.route("/defilement_historique", methods=["POST", "GET"])
def defilement_historique():
    """cette route permet de récupérer le plateau à l'indice de la barre de défilement"""
    return defilement_historique_index()