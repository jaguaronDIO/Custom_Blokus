from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room
from historique import *
import hashlib as hs
from gestion import *



compte_bp = Blueprint('compte', __name__)


@compte_bp.route('/inscription', methods=['POST','GET'])
def signin():
    bdd=get_db()
    if request.method == 'GET':
        return render_template("signin.html")
    else:
        pseudo=request.form["Pseudo"]
        id = request.form["Email"]
        mdp = request.form["Mot de passe"]
        couleur_favorite=["Couleur favorite"]
        m=hs.new("sha256")
        m.update(b"mdp")
        mdp=m.hexdigest()
        id_compte=uuid.uuid4().hex
        ajout_joueur_bdd(bdd,id_compte,pseudo)
        ajout_connexion_bdd(bdd,id_compte,mdp,couleur_favorite,pseudo)
        return redirect("/new_game")

@compte_bp.route('/connexion', methods=('POST','GET'))
def register():
    bdd=get_db()
    if request.method == 'POST':
        pseudo1=request.form["Pseudo"]
        mdp=request.form["Mot de passe"]
        m=hs.new("sha256")
        m.update(b"mdp")
        mdp=m.hexdigest()
        vmdp,id_compte,couleur_favorite=recuperation_information_login(bdd,pseudo1)
        if mdp==vmdp:
            ajout_connexion_bdd(bdd,id_compte,mdp,couleur_favorite,pseudo1)
            return redirect("/new_game")
    else:
        return render_template("register.html")

@compte_bp.route("/pseudo_tour_actuel", methods=["POST", "GET"])
def pseudo_tour_actuel():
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