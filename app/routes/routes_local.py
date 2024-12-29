from flask import *
from jeu_local import *
from gestion import *

local_bp = Blueprint('local', __name__)

@local_bp.route("/annuler_dernier_coup", methods=["POST", "GET"])
def annuler_dernier_coup():
    """cette route permet d'annuler le dernier coup joué"""
    return annuler_dernier_coup_local()

@local_bp.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dit si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    return placer_local()

@local_bp.route("/stop_jeu", methods=["POST"])
def stop_jeu():
    bdd=get_db()
    tour_joueur = request.get_json()["tour_joueur"]
    joueur_arrete_jouer(bdd, session["id_partie"], session["id_joueur"]+"-"+str(tour_joueur))
    if joue_encore(bdd, session["id_partie"],(tour_joueur % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur) % 4) + 1)
    elif joue_encore(bdd, session["id_partie"],((tour_joueur + 1) % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur + 1) % 4) + 1)
    elif joue_encore(bdd, session["id_partie"],((tour_joueur + 2) % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur + 2) % 4) + 1)
    elif joue_encore(bdd, session["id_partie"],((tour_joueur + 3) % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur + 3) % 4) + 1)
    else:
        fin_partie(bdd, session["id_partie"])
    return jsonify(True)