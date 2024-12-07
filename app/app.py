from flask import *
from bdd_connect import *
import uuid
from plateau import *
from ajout_bdd import *
from recuperation_bdd import *
from bdd_connect import *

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

couleurs = {"r": 1, "v": 2, "j": 3, "b": 4}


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
    session["board"] = [
        cell.copy() for cell in session["board_avant"]
    ]  # passe au tableau d'avant la preview d'avant celle-ci

    piece = request.get_json()  # récupère les données brutes envoyées par ajax
    exploit = piece["piece"][0]

    orientation = piece["piece"][
        2
    ]  # prends la partie des données ajax liée à l'orientation

    joueur = couleurs[
        exploit[0]
    ]  # prends la partie des données ajax liée à l'orientation et la transforme en int

    type_piece = exploit[1:len(exploit)]  # prends la partie des données ajax liée au type de pièce
    id_piece = int(type_piece)  # la met sous le bon format

    case_coord = piece["piece"][1]  # prends la partie des données ajax liée aux coordonnées de la case sur laquelle on veut faie la preview
    case_coord = case_coord[1:len(case_coord) - 1]
    case_coord = case_coord.split(", ")
    case_coord = [int(x) for x in case_coord]
    x, y = (
        case_coord[0],
        case_coord[1],
    )  # suite à quelques opérations on a des coordonnées exploitables
    symetrie = piece["piece"][3]
    is_placed = placer_piece(
        session["board"], id_piece, y, x, joueur, orientation, symetrie, True, True
    )

    if not is_placed:
        session["board"] = [
            cell.copy() for cell in session["board_avant"]
        ]  # si pas placée on revient au tableau d'avant (fait disparaître la pièce)

    return jsonify(
        tab=session["board"], bool=is_placed
    )  # renvoie le tableau et si la pièce à été placée sous format json


@app.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dit si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    bdd = get_db()
    game_id = session["game_id"]
    num_player = tour_actuel(bdd, game_id)
    player_id = id_joueur_from_couleur(bdd, game_id, num_player)
    piece = request.get_json()
    exploit = piece["piece"][0]
    session["num_tour"] = indice_dernier_coup(bdd, game_id)

    orientation = piece["piece"][2]

    joueur = couleurs[exploit[0]]

    type_piece = exploit[1 : len(exploit)]
    id_piece = int(type_piece)
    case_coord = piece["piece"][1]
    case_coord = case_coord[1 : len(case_coord) - 1]
    case_coord = case_coord.split(", ")
    case_coord = [int(x) for x in case_coord]
    x, y = case_coord[0], case_coord[1]
    session["board"] = [cell.copy() for cell in session["board_avant"]]
    if session["num_tour"] < 4:
        premier_tour = True
    else:
        premier_tour = False
    # avant on fait la même chose que dans preview
    symetrie = piece["piece"][3]
    is_placed, pieces = placer_piece(
        session["board"], id_piece, y, x, joueur, orientation, symetrie, premier_tour
    )

    if is_placed:
        session["board_avant"] = [
            cell.copy() for cell in session["board"]
        ]  # si la pièce est placée on change session['board_avant'] on ne pourra donc plus retourner en arrière
        # on ajoute la pièce dans la bdd et on change de tour

        r = ajout_piece_plateau(
            bdd, game_id, player_id, id_piece, orientation, symetrie, pieces
        )
        tour = tour_actuel(bdd, game_id)
        update_tour(bdd, game_id, (tour % 4) + 1)

    # on recupere les pieces restantes de chaque joueur
    id_rouge = id_joueur_from_couleur(bdd, game_id, 1)
    id_vert = id_joueur_from_couleur(bdd, game_id, 2)
    id_jaune = id_joueur_from_couleur(bdd, game_id, 3)
    id_bleu = id_joueur_from_couleur(bdd, game_id, 4)
    pj1 = pieces_restantes_joueur(bdd, game_id, id_rouge)
    pj2 = pieces_restantes_joueur(bdd, game_id, id_vert)
    pj3 = pieces_restantes_joueur(bdd, game_id, id_jaune)
    pj4 = pieces_restantes_joueur(bdd, game_id, id_bleu)

    return jsonify(
        tab=session["board"], pj1=pj1, pj2=pj2, pj3=pj3, pj4=pj4, bool=is_placed
    )  # pareil que preview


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
    db = get_db()

    game_id = uuid.uuid4().hex

    idJ1 = uuid.uuid4().hex
    idJ2 = uuid.uuid4().hex
    idJ3 = uuid.uuid4().hex
    idJ4 = uuid.uuid4().hex

    couleurj1 = request.form.get("couleurj1")
    couleurj2 = request.form.get("couleurj2")
    couleurj3 = request.form.get("couleurj3")
    couleurj4 = request.form.get("couleurj4")

    creer_partie_bdd(db, game_id)
    ajouter_joueur_partie(db, idJ1, game_id, couleurj1)
    ajouter_joueur_partie(db, idJ2, game_id, couleurj2)
    ajouter_joueur_partie(db, idJ3, game_id, couleurj3)
    ajouter_joueur_partie(db, idJ4, game_id, couleurj4)

    initialisation_pieces_joueur(db, game_id, idJ1)
    initialisation_pieces_joueur(db, game_id, idJ2)
    initialisation_pieces_joueur(db, game_id, idJ3)
    initialisation_pieces_joueur(db, game_id, idJ4)

    return redirect("/info_game?game_id=" + game_id)


@app.route("/info_game")
def info_game():
    """Cette route permet de recuperer les infos d'une partie"""
    game_id = request.args.get("game_id", type=str)
    return render_template("info_game.html", game_id=game_id)


@app.route("/launch_game/<string:game_id>")
def launch_game(game_id):
    """Cette route permet de lancer une partie pour la premiere fois ou de relancer une partie deja en cours"""

    bdd = get_db()
    session["game_id"] = game_id
    board = reconstituer_plateau(bdd, game_id)
    session["board"] = board
    id_joueur = joueurs_partie(bdd, game_id)
    session["j1"] = id_joueur[0]
    session["j2"] = id_joueur[1]
    session["j3"] = id_joueur[2]
    session["j4"] = id_joueur[3]
    session["num_tour"] = tour_actuel(bdd, game_id)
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
    bdd = get_db()
    game_id = session["game_id"]
    id_rouge = id_joueur_from_couleur(bdd, game_id, 1)
    id_vert = id_joueur_from_couleur(bdd, game_id, 2)
    id_jaune = id_joueur_from_couleur(bdd, game_id, 3)
    id_bleu = id_joueur_from_couleur(bdd, game_id, 4)
    pj1 = pieces_restantes_joueur(bdd, game_id, id_rouge)
    pj2 = pieces_restantes_joueur(bdd, game_id, id_vert)
    pj3 = pieces_restantes_joueur(bdd, game_id, id_jaune)
    pj4 = pieces_restantes_joueur(bdd, game_id, id_bleu)
    return jsonify(pj1, pj2, pj3, pj4)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=True)

@app.teardown_appcontext
def fermeture(exception):
    close_connection(exception)
