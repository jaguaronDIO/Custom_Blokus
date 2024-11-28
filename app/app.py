from flask import *

import plateau as p
import sqlite3
from ajout_bdd import *
from recuperation_bdd import *

# a supprimer plus tard
from tests_programmes import *

app = Flask(__name__)

# ----------------------------------------------------------
# Chargement et Fermerture de la base de données
DATABASE = "data/BDD.db"


def get_db():
    """Cette fonction permet de créer une connexion à la base
    ou de récupérer la connexion existante"""
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db


@app.teardown_appcontext
def close_connection(exception):
    """Ferme la connexion proprement"""
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


@app.route("/test_bdd")
def test_bdd():
    """Fonction de test pour la base de données. A SUPPRIMER PLUS TARD"""
    test_ajout_bdd(get_db())
    test_recuperation_bdd(get_db())
    return affichage(get_db())


# ----------------------------------------------------------
tab = creer_plateau_vide()
tab[0][0] = 1
tab[0][19] = 2
tab[19][0] = 3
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
    """Construit le tableau de preview et dis si il y a la place d'afficher la pièce

    Returns:
        JSON(tab) : tableau de preview
        JSON(bool) : True si il y a la place d'afficher la pièce false sinon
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
        exploit[-1]
    ]  # prends la partie des données ajax liée à l'orientation et la transforme en int

    type_piece = exploit[
        : len(exploit) - 1
    ]  # prends la partie des données ajax liée au type de pièce
    id_piece = int(type_piece)  # la met sous la bonne forme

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

    is_placed = p.placer_piece(tab, id_piece, y, x, joueur, orientation, True, True)

    if not is_placed:
        tab = [
            cell.copy() for cell in tab_avant
        ]  # si pas placée on revient au tableau d'avant (fais disparaitre la pièce)

    return jsonify(
        tab=tab, bool=is_placed
    )  # renvoie le tableau et si la pièce à été placée sous format json


@app.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dis si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    global tab, tab_avant
    piece = request.get_json()
    exploit = piece["piece"][0]

    orientation = piece["piece"][2]

    joueur = couleurs[exploit[-1]]

    type_piece = exploit[: len(exploit) - 1]
    id_piece = int(type_piece)

    case_coord = piece["piece"][1]
    case_coord = case_coord[1 : len(case_coord) - 1]
    case_coord = case_coord.split(", ")
    case_coord = [int(x) for x in case_coord]
    x, y = case_coord[0], case_coord[1]

    tab = [cell.copy() for cell in tab_avant]

    # avant on fait la même chose que dans preview

    is_placed = p.placer_piece(tab, id_piece, y, x, joueur, orientation)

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


if __name__ == "__main__":
    app.run(debug=True)
