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
    bdd = get_db()
    tour_joueur = request.get_json()["tour_joueur"]
    id_joueur_arrete = id_joueur_from_couleur(bdd, session["id_partie"], tour_joueur)
    joueur_arrete_jouer(bdd, session["id_partie"], id_joueur_arrete)
    if joue_encore(bdd, session["id_partie"],(tour_joueur % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur) % 4) + 1)
    elif joue_encore(bdd, session["id_partie"],((tour_joueur + 1) % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur + 1) % 4) + 1)
    elif joue_encore(bdd, session["id_partie"],((tour_joueur + 2) % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur + 2) % 4) + 1)
    elif joue_encore(bdd, session["id_partie"],((tour_joueur + 3) % 4) + 1):
        update_tour(bdd, session["id_partie"], ((tour_joueur + 3) % 4) + 1)
    else:
        if not partie_terminee_ou_pas(bdd, session["id_partie"]):  # si déjà marqué comme terminée, on ne redonne pas de points
            ajout_niveau(bdd, session["id_joueur"], 1)
            session["niveau"] = recuperer_niveau(bdd, session["id_joueur"])
        fin_partie_bdd(bdd, session["id_partie"])
        return jsonify(fin_partie=True)
    return jsonify(fin_partie=False)

@local_bp.route("/fin_de_partie", methods=["GET"])
def fin_de_partie():
    bdd = get_db()
    id_partie = session["id_partie"]
    if partie_terminee_ou_pas(bdd, id_partie):
        return fin_partie_local()
    return redirect("/")


@local_bp.route("/jouer_coup_ia", methods=["POST"])
def jouer_coup_ia():
    """cette route permet de jouer un coup pour une IA"""
    return jouer_coup_ia_local()