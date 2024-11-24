from flask import *
from plateau import *
import sqlite3
from ajout_bdd import *
from suppression_bdd import *
from recuperation_bdd import *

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
    return affichage(get_db())


# ----------------------------------------------------------
tab = creer_plateau_vide()
for i in range(1, 5):
    tab[i][i] = i

pseudo = "admin"
niveau = float("inf")
partie_id = 1


@app.route("/")
def main():
    return render_template(
        "main.html",
        tab=tab,
        pseudo=pseudo,
        niveau=niveau,
        partie_id=partie_id,
    )


@app.route("/update", methods=["POST", "GET"])
def update():

    piece = request.get_json()
    print(piece)
    exploit = piece["piece"][0]
    couleur = exploit[-1]
    type_piece = int(exploit[: len(exploit) - 1])
    case_id = piece["piece"][1]
    print("couleur = ", couleur)
    print("type_piece = ", type_piece)
    print("cas_id=", case_id)

    return jsonify(result="Success", data=piece)


if __name__ == "__main__":
    app.run(debug=True)
