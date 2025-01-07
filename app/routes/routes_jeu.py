from flask import *
from jeu_local import *
from jeu_online import *
from recuperation_bdd import *

jeu_bp = Blueprint('jeu', __name__)


@jeu_bp.route("/preview", methods=["POST", "GET"])
def preview():
    """Construit le tableau de preview et dit si il y a la place d'afficher la pièce

    Returns:
        JSON(tab) : tableau de preview
        JSON(bool) : True si il y a la place d'afficher la pièce False sinon
    """
    return preview_local()


@jeu_bp.route("/back", methods=["POST", "GET"])
def back():
    """Retourne à l'état du jeu d'avant la preview

    Returns:
        JSON(tab): tableau d'avant la preview
    """
    session["board"] = [cell.copy() for cell in session["board_avant"]]
    return jsonify(tab=session["board"])

@jeu_bp.route("/tour")
def tour():
    """cette route permet de recuperer le numero du tour de la partie en cours, et si c'est une IA"""
    bdd = get_db()
    id_partie = session["id_partie"]
    num = recuperer_tour_actuel(bdd, id_partie)
    L_ia = recuperer_liste_couleurs_ia(bdd, id_partie)
    boolIA = False
    if num in L_ia:
        boolIA = True
    return jsonify(boolIA, num)

@jeu_bp.route("/recuperer_piece")
def recuperer_piece():
    """cette route permet de recuperer les pièces restantes de chaque joueurs de la partie en cours"""
    pj1, pj2, pj3, pj4 = recuperer_piece_local()
    return jsonify(pj1, pj2, pj3, pj4)


@jeu_bp.route("/MaJTour_bdd", methods=["POST", "GET"])
def MaJTour_bdd():
    """cette route permet de mettre à jour le tour du joueur dans la base de données"""
    donnee = request.get_json()
    tour_actuel = donnee["tour_joueur"]
    bdd = get_db()
    id_partie = session["id_partie"]
    update_tour(bdd, id_partie, tour_actuel)
    return jsonify(True)

@jeu_bp.route("/couleur_jouent_plus", methods=["GET"])
def couleur_jouent_plus():
    '''Cette route renvoie les couleurs d'une partie qui ne jouent plus'''
    bdd = get_db()
    L_couleurs_fin = c_jouent_plus(bdd, session["id_partie"])
    return jsonify(L_couleurs_fin)
