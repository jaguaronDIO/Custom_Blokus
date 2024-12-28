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