from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room
from historique import *
import hashlib as hs
from gestion import *



test_bp = Blueprint('test', __name__)


@test_bp.route("/test")
def test():
    bdd = get_db()
    ajout_joueur_bdd(bdd, "test", "JSuisUnTest", bot=0)
    ajout_joueur_bdd(bdd, "test-2", "JSuisUnTest-2", bot=0)
    ajout_joueur_bdd(bdd, "test-3", "JSuisUnTest-3", bot=0)
    ajout_joueur_bdd(bdd, "test-4", "JSuisUnTest-4", bot=0)
    session["id_joueur"] = "test"
    session["pseudo"] = "JSuisUnTest"
    return "connecté avec joueur test"

@test_bp.route("/choix_pseudo/<int:pseudo>")
def choix_pseudo(pseudo):
    if pseudo == 1:
        session["id_joueur"] = "qwerty"
        session["pseudo"] = "7lox"
    elif pseudo == 2:
        session["id_joueur"]="azert"
        session["pseudo"] = "7low"
    elif pseudo == 3:
        session["id_joueur"]="azert3"
        session["pseudo"] = "7low3"
    elif pseudo == 4:
        session["id_joueur"]="azert4"
        session["pseudo"] = "7low4"
    return redirect("/")



@test_bp.route('/session')
def get_session():
    return jsonify({"session_data": session})