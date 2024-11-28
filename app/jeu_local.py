from flask import Flask, request, render_template, redirect
from bdd_connect import get_db, init_app
from ajout_bdd import creer_partie_bdd, ajouter_joueur_partie
from recuperation_bdd import reconstituer_plateau
import uuid

app = Flask(__name__)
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

    couleurj1 = request.form.get("couleurj1")
    couleurj2 = request.form.get("couleurj2")
    couleurj3 = request.form.get("couleurj3")
    couleurj4 = request.form.get("couleurj4")

    creer_partie_bdd(db, game_id)
    ajouter_joueur_partie(db, idJ4, game_id, couleurj4)
    ajouter_joueur_partie(db, idJ1, game_id, couleurj1)
    ajouter_joueur_partie(db, idJ2, game_id, couleurj2)
    ajouter_joueur_partie(db, idJ3, game_id, couleurj3)

    return redirect("/info_game?game_id=" + game_id)


@app.route("/info_game")
def info_game():
    game_id = request.args.get("game_id", type=str)

    return render_template("info_game.html", game_id=game_id)


@app.route("/get_plateau")
def get_plateau():
    db = get_db()
    game_id = request.args.get("game_id", type=str)
    board = reconstituer_plateau(db, game_id)
    return board


@app.route("/partie")
def partie():
    db = get_db()
    game_id = request.args.get("game_id", type=str)
    board = reconstituer_plateau(db, game_id)
    return render_template("main", game_id=game_id, tab=board)
