from flask import *
from bdd_connect import *
import uuid
from plateau import *
from ajout_bdd import *
from recuperation_bdd import *
from bdd_connect import *
from modification_bdd import *

couleurs = {"r": 1, "v": 2, "j": 3, "b": 4}

def get_piece_online():
    bdd = get_db()
    game_id = session["id_partie"]
    id_rouge = id_joueur_from_couleur(bdd, game_id, 1)
    id_vert = id_joueur_from_couleur(bdd, game_id, 2)
    id_jaune = id_joueur_from_couleur(bdd, game_id, 3)
    id_bleu = id_joueur_from_couleur(bdd, game_id, 4)
    pj1 = pieces_restantes_joueur(bdd, game_id, id_rouge)
    pj2 = pieces_restantes_joueur(bdd, game_id, id_vert)
    pj3 = pieces_restantes_joueur(bdd, game_id, id_jaune)
    pj4 = pieces_restantes_joueur(bdd, game_id, id_bleu)
    return pj1, pj2, pj3, pj4

def launch_game_online(game_id):
    bdd = get_db()
    session["id_partie"] = game_id
    board = reconstituer_plateau(bdd, game_id)
    session["board"] = board
    id_joueur = joueurs_partie(bdd, game_id)
    session["j1"] = id_joueur[0]
    session["j2"] = id_joueur[1]
    session["j3"] = id_joueur[2]
    session["j4"] = id_joueur[3]
    session["num_tour"] = tour_actuel(bdd, game_id)




def preview_online():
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



def placer_online():
    bdd = get_db()
    game_id = session["id_partie"]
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
    if session["num_tour"] + len(c_jouent_plus(bdd, session["id_partie"])) < 4:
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
        if joue_encore(bdd, session["id_partie"],(tour % 4) + 1):
            update_tour(bdd, game_id, ((tour) % 4) + 1)
        elif joue_encore(bdd, session["id_partie"],((tour+1) % 4) + 1):
            update_tour(bdd, game_id, ((tour + 1) % 4) + 1)
        elif joue_encore(bdd, session["id_partie"],((tour + 2) % 4) + 1):
            update_tour(bdd, game_id, ((tour + 2) % 4) + 1)
        elif joue_encore(bdd, session["id_partie"],((tour + 3) % 4) + 1):
            update_tour(bdd, game_id, ((tour + 3) % 4) + 1)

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


def creer_partie_online(rouge_ia, vert_ia, jaune_ia, bleu_ia, couleur_hote, difficulte):
    db = get_db()

    # création de l'id de la partie
    id_partie = uuid.uuid4().hex

    # déterminnation si ia ou joueurs invités
    if rouge_ia == "on":
        rouge_ia = True
        rouge_pseudo = "Rougeotte"
    else:
        rouge_ia = False
    if vert_ia == "on":
        vert_ia = True
        vert_pseudo = "Vertex"
    else:
        vert_ia = False
    if jaune_ia == "on":
        jaune_ia = True
        jaune_pseudo = "Jaunette"
    else:
        jaune_ia = False
    if bleu_ia == "on":
        bleu_ia = True
        bleu_pseudo = "Bleuette"
    else:
        bleu_ia = False

    # détermination de la difficulté
    if difficulte == "1":
        difficulte = 1
    elif difficulte == "2":
        difficulte = 2
    elif difficulte == "3":
        difficulte = 3
    else:
        difficulte = 0
    
    try:
        couleur_hote=int(couleur_hote)
    except:
        print("Erreur")


    # Id du joueur connecté
    idJ1 = session["id_joueur"]

    s, err = creer_partie_bdd(db, id_partie, session["id_joueur"], difficulte, 1)
    ajouter_joueur_partie(db, idJ1, id_partie, couleur_hote, session["pseudo"])

    initialisation_pieces_joueur(db, id_partie, idJ1)
    print("ch", couleur_hote)

    return id_partie, couleur_hote, difficulte


    
