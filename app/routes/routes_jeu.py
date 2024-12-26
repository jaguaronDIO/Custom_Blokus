from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room
from historique import *
import hashlib as hs
from gestion import *



jeu_bp = Blueprint('jeu', __name__)


@jeu_bp.route("/preview", methods=["POST", "GET"])
def preview():
    """Construit le tableau de preview et dit si il y a la place d'afficher la pièce

    Returns:
        JSON(tab) : tableau de preview
        JSON(bool) : True si il y a la place d'afficher la pièce False sinon
    """
    return preview_local()


@jeu_bp.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dit si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    return placer_local()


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
    """cette route permet de recuperer le numero du tour de la partie en cours"""
    db = get_db()
    num = tour_actuel(db, session["id_partie"])
    return jsonify(num)


@jeu_bp.route("/get_piece")
def get_piece():
    """cette route permet de recuperer les pièces restantes de chaque joueurs de la partie en cours"""
    pj1, pj2, pj3, pj4 = get_piece_local()
    return jsonify(pj1, pj2, pj3, pj4)


@jeu_bp.route("/annuler_dernier_coup", methods=["POST", "GET"])
def annuler_dernier_coup():
    """cette route permet d'annuler le dernier coup joué"""
    return annuler_dernier_coup_local()



@jeu_bp.route("/MaJTour_bdd", methods=["POST", "GET"])
def MaJTour_bdd():
    """cette route permet de mettre à jour le tour du joueur dans la base de données"""
    donnee = request.get_json()
    tour_actuel = donnee["tour_joueur"]
    bdd = get_db()
    id_partie = session["id_partie"]
    update_tour(bdd, id_partie, tour_actuel)
    return jsonify(True)

