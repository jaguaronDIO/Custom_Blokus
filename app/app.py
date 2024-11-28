from flask import *
from  bdd_connect import get_db, init_app
import uuid
import plateau as p
import sqlite3
from ajout_bdd import *
from recuperation_bdd import *
from bdd_connect import *

app = Flask(__name__)
init_bdd(app)
# ----------------------------------------------------------
# a supprimer plus tard
from tests_programmes import *

app = Flask(__name__)


tab = p.creer_plateau_vide()
tab[0][0] = 1
tab[0][19] = 3
tab[19][0] = 2
tab[19][19] = 4

tab_avant = [cell.copy() for cell in tab]

couleurs = {"r": 1, "v": 2, "j": 3, "b": 4}

pseudo = "admin"
niveau = float("inf")
partie_id = 1


@app.route("/")
def main():
    """Construit la page de jeu

    Returns:
        HTML: page de jeu
    """
    return render_template(
        "main.html",
        tab=tab,
        pseudo=pseudo,
        niveau=niveau,
        partie_id=partie_id,
    )


@app.route("/preview", methods=["POST", "GET"])
def preview():
    """Construit le tableau de preview et dit si il y a la place d'afficher la pièce

    Returns:
        JSON(tab) : tableau de preview
        JSON(bool) : True si il y a la place d'afficher la pièce False sinon
    """
    global tab
    tab = [
        cell.copy() for cell in tab_avant
    ]  # passe au tableau d'avant la preview d'avant celle-ci

    piece = request.get_json()  # récupère les données brutes envoyées par ajax
    exploit = piece["piece"][0]

    orientation = piece["piece"][
        2
    ]  # prends la partie des données ajax liée à l'orientation

    joueur = couleurs[
        exploit[0]
    ]  # prends la partie des données ajax liée à l'orientation et la transforme en int

    type_piece = exploit[
        1 : len(exploit)
    ]  # prends la partie des données ajax liée au type de pièce
    id_piece = int(type_piece)  # la met sous le bon format

    case_coord = piece["piece"][
        1
    ]  # prends la partie des données ajax liée aux coordonnées de la case sur laquelle on veut faie la preview
    case_coord = case_coord[1 : len(case_coord) - 1]
    case_coord = case_coord.split(", ")
    case_coord = [int(x) for x in case_coord]
    x, y = (
        case_coord[0],
        case_coord[1],
    )  # suite à quelques opérations on a des coordonnées exploitables
    symetrie = 0  # A CHANGER -!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!
    is_placed = placer_piece(tab, id_piece, y, x, joueur, orientation, symetrie, True, True)

    if not is_placed:
        tab = [
            cell.copy() for cell in tab_avant
        ]  # si pas placée on revient au tableau d'avant (fais disparaitre la pièce)

    return jsonify(
        tab=tab, bool=is_placed
    )  # renvoie le tableau et si la pièce à été placée sous format json


@app.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dit si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    global tab, tab_avant
    bdd=get_db()
    piece = request.get_json()
    exploit = piece["piece"][0]

    orientation = piece["piece"][2]

    joueur = couleurs[exploit[0]]

    type_piece = exploit[1 : len(exploit)]
    id_piece = int(type_piece)

    case_coord = piece["piece"][1]
    case_coord = case_coord[1 : len(case_coord) - 1]
    case_coord = case_coord.split(", ")
    case_coord = [int(x) for x in case_coord]
    x, y = case_coord[0], case_coord[1]

    tab = [cell.copy() for cell in tab_avant]

    # avant on fait la même chose que dans preview
    symetrie = 0  # A CHANGER -!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!-!
    is_placed = placer_piece(tab, id_piece, y, x, joueur, orientation, symetrie)

    if is_placed:
        tab_avant = [
            cell.copy() for cell in tab
        ]  # si la pièce est placée on change tab_avant on ne pourra donc plus retourner en arrière
        
    return jsonify(tab=tab, bool=is_placed)  # pareil que preview


@app.route("/back", methods=["POST", "GET"])
def back():
    """Retourne à l'état du jeu d'avant la preview

    Returns:
        JSON(tab): tableau d'avant la preview
    """
    global tab, tab_avant
    tab = [cell.copy() for cell in tab_avant]

    return jsonify(tab=tab)

init_app(app) 

@app.route("/new_game")
def new_game():
    return render_template("new_game.html")

@app.route("/create_game", methods=["POST"])
def create_game():
    db = get_db()

    game_id = uuid.uuid4().hex

    idJ1 = uuid.uuid4().hex
    idJ2 = uuid.uuid4().hex
    idJ3 = uuid.uuid4().hex
    idJ4 = uuid.uuid4().hex

    couleurj1 =  request.form.get('couleurj1')
    couleurj2 =  request.form.get('couleurj2')
    couleurj3 =  request.form.get('couleurj3')
    couleurj4 =  request.form.get('couleurj4')

    creer_partie_bdd(db, game_id)
    ajouter_joueur_partie(db, idJ4, game_id, couleurj4)
    ajouter_joueur_partie(db, idJ1, game_id, couleurj1)
    ajouter_joueur_partie(db, idJ2, game_id, couleurj2)
    ajouter_joueur_partie(db, idJ3, game_id, couleurj3)

    ajout_pieces_debut_partie(db, game_id, [idJ1, idJ2, idJ3, idJ4])

    return redirect("/info_game?game_id="+game_id)

@app.route("/info_game")
def info_game():
    game_id = request.args.get('game_id', type=str)

    return render_template("info_game.html", game_id=game_id)

@app.route("/get_plateau")
def get_plateau():
    db = get_db()
    game_id = request.args.get('game_id', type=str)
    board=reconstituer_plateau(db, game_id)
    return board


@app.route("/partie")
def partie():
    db = get_db()
    game_id = request.args.get('game_id', type=str)
    board=reconstituer_plateau(db, game_id)
    return render_template("main.html", game_id=game_id, tab = board, partie_id=game_id) 

@app.route("/tour")
def tour():
    db = get_db()
    game_id = request.args.get('game_id', type=str)
    num=tour_actuel(db, game_id)
    return jsonify(num)

if __name__ == "__main__":
    app.run(debug=True)
