from flask import *
from bdd_connect import *
import uuid
from plateau import *
from ajout_bdd import *
from recuperation_bdd import *
from modification_bdd import *

couleurs = {"r": 1, "v": 2, "j": 3, "b": 4}

def get_piece_local():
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
    return pj1, pj2, pj3, pj4

def launch_game_local(game_id):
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


def create_game_local():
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

    return game_id

def preview_local():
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



def placer_local():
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
    )

def annuler_dernier_coup_local():
    """Renvoie le plateau à l'état précédent"""
    bdd = get_db()
    id_partie = session["game_id"]
    reussite = False
    reussite, message = annuler_dernier_coup(bdd, id_partie)
    plateau = reconstituer_plateau(bdd, id_partie)
    session["board"] = plateau
    session["board_avant"] = [cell.copy() for cell in plateau]

    id_rouge = id_joueur_from_couleur(bdd, id_partie, 1)
    id_vert = id_joueur_from_couleur(bdd, id_partie, 2)
    id_jaune = id_joueur_from_couleur(bdd, id_partie, 3)
    id_bleu = id_joueur_from_couleur(bdd, id_partie, 4)
    pj1 = pieces_restantes_joueur(bdd, id_partie, id_rouge)
    pj2 = pieces_restantes_joueur(bdd, id_partie, id_vert)
    pj3 = pieces_restantes_joueur(bdd, id_partie, id_jaune)
    pj4 = pieces_restantes_joueur(bdd, id_partie, id_bleu)
    print(pj1, pj2, pj3, pj4)

    return jsonify(
        tab=session["board"], reussite = reussite, message=message, pj1=pj1, pj2=pj2, pj3=pj3, pj4=pj4)
