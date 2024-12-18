from flask import *
from bdd_connect import *
import uuid
from plateau import *
from ajout_bdd import *
from recuperation_bdd import *
from bdd_connect import *
from jeu_local import *
import hashlib as hs

app = Flask(__name__)

# ----------------------------------------------------------
# a supprimer plus tard

from tests_programmes import *


@app.route("/test_bdd")
def test_bdd():
    bd = get_db()
    test_ajout_bdd(bd)
    test_recuperation_bdd(bd)
    return affichage(bd)


# ----------------------------------------------------------

app.secret_key = "mdpsecretdefou"


@app.route("/")
def main():
    bdd = get_db()
    game_ids = liste_parties(bdd)
    return render_template("parties.html", data=game_ids)


@app.route("/preview", methods=["POST", "GET"])
def preview():
    """Construit le tableau de preview et dit si il y a la place d'afficher la pièce

    Returns:
        JSON(tab) : tableau de preview
        JSON(bool) : True si il y a la place d'afficher la pièce False sinon
    """
    return preview_local()

@app.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dit si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    return placer_local()


@app.route("/back", methods=["POST", "GET"])
def back():
    """Retourne à l'état du jeu d'avant la preview

    Returns:
        JSON(tab): tableau d'avant la preview
    """
    session["board"] = [cell.copy() for cell in session["board_avant"]]
    return jsonify(tab=session["board"])


@app.route("/new_game")
def new_game():
    """cette route permet a l'utilisateur de creer une nouvelle partie"""
    return render_template("new_game.html")


@app.route("/create_game", methods=["POST"])
def create_game():
    """On initialise une nouvelle partie et on l'inscrit dans la bdd"""
    game_id = create_game_local()
    return redirect("/info_game?game_id=" + game_id)


@app.route("/info_game")
def info_game():
    """Cette route permet de recuperer les infos d'une partie"""
    game_id = request.args.get("game_id", type=str)
    return render_template("info_game.html", game_id=game_id)


@app.route("/launch_game/<string:game_id>")
def launch_game(game_id):
    """Cette route permet de lancer une partie pour la premiere fois ou de relancer une partie deja en cours"""
    launch_game_local(game_id)
    return redirect("/partie")


@app.route("/get_plateau/<string:game_id>")
def get_plateau(game_id):
    """cette route permet de recuperer le plateau d'une partie"""
    bdd = get_db()
    board = reconstituer_plateau(bdd, game_id)
    return board


@app.route("/partie")
def partie():
    """Cette route permet de jouer à une partie"""
    game_id = session["game_id"]
    board = session["board"]
    session["board_avant"] = [cell.copy() for cell in board]
    return render_template("main.html", game_id=game_id, tab=board)


@app.route("/tour")
def tour():
    """cette route permet de recuperer le numero du tour de la partie en cours"""
    db = get_db()
    num = tour_actuel(db, session["game_id"])
    return jsonify(num)


@app.route("/get_piece")
def get_piece():
    """cette route permet de recuperer les pièces restantes de chaque joueurs de la partie en cours"""
    pj1, pj2, pj3, pj4 = get_piece_local()
    return jsonify(pj1, pj2, pj3, pj4)

@app.route('/inscription', methods=['POST','GET'])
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

@app.route('/connexion', methods=('POST','GET'))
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
    

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', use_reloader=True)

@app.teardown_appcontext
def fermeture(exception):
    close_connection(exception)