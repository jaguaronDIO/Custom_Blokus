from flask import *
from bdd_connect import *
import uuid
from plateau import *
from ajout_bdd import *
from recuperation_bdd import *
from bdd_connect import *
from modification_bdd import *
from flask_socketio import SocketIO, join_room, leave_room, emit
from jeu_local import *
couleurs = {"r": 1, "v": 2, "j": 3, "b": 4}

def recuperer_piece_online():
    bdd = get_db()
    id_partie = session["id_partie"]
    id_rouge = id_joueur_from_couleur(bdd, id_partie, 1)
    id_vert = id_joueur_from_couleur(bdd, id_partie, 2)
    id_jaune = id_joueur_from_couleur(bdd, id_partie, 3)
    id_bleu = id_joueur_from_couleur(bdd, id_partie, 4)
    pj1 = pieces_restantes_joueur(bdd, id_partie, id_rouge)
    pj2 = pieces_restantes_joueur(bdd, id_partie, id_vert)
    pj3 = pieces_restantes_joueur(bdd, id_partie, id_jaune)
    pj4 = pieces_restantes_joueur(bdd, id_partie, id_bleu)
    return pj1, pj2, pj3, pj4

def launch_game_online(game_id):
    bdd = get_db()
    session["id_partie"] = game_id
    board = reconstituer_plateau(bdd, game_id)
    session["board"] = board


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
    id_partie = session["id_partie"]
    num_joueur = recuperer_tour_actuel(bdd, id_partie)
    id_joueur = id_joueur_from_couleur(bdd, id_partie, num_joueur)

    session["board"] = [cell.copy() for cell in session["board_avant"]]

    if indice_dernier_coup(bdd, id_partie) + len(c_jouent_plus(bdd, session["id_partie"])) < 4:
        premier_tour = True
    else:
        premier_tour = False
    # avant on fait la même chose que dans preview

    is_placed, pieces = placer_piece(
        session["board"], id_piece, y, x, num_joueur, orientation, symetrie, premier_tour
    )

    if is_placed:
        session["board_avant"] = [
            cell.copy() for cell in session["board"]
        ]  # si la pièce est placée on change session['board_avant'] on ne pourra donc plus retourner en arrière
        # on ajoute la pièce dans la bdd et on change de tour

        ajout_piece_plateau(
            bdd, id_partie, id_joueur, id_piece, orientation, symetrie, pieces)
        tour = recuperer_tour_actuel(bdd, id_partie)
        if joue_encore(bdd, session["id_partie"],(tour % 4) + 1):
            update_tour(bdd, session["id_partie"], ((tour) % 4) + 1)
        elif joue_encore(bdd, session["id_partie"],((tour + 1) % 4) + 1):
            update_tour(bdd, session["id_partie"], ((tour + 1) % 4) + 1)
        elif joue_encore(bdd, session["id_partie"],((tour + 2) % 4) + 1):
            update_tour(bdd, session["id_partie"], ((tour + 2) % 4) + 1)
        elif joue_encore(bdd, session["id_partie"],((tour + 3) % 4) + 1):
            update_tour(bdd, session["id_partie"], ((tour + 3) % 4) + 1)
        else:
            return jsonify(fin_partie=True)


def creer_partie_online(rouge_ia, vert_ia, jaune_ia, bleu_ia, couleur_hote, difficulte):
    bdd = get_db()

    # création de l'id de la partie
    id_partie = uuid.uuid4().hex

    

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




    s, err = creer_partie_bdd(bdd, id_partie, session["id_joueur"], difficulte, 1)
    # déterminnation si ia ou joueurs invités
    if rouge_ia == "on":
        rouge_ia = True
        rouge_pseudo = "Rougeotte (IA)"
        idJ1 = id_joueur_from_pseudo(bdd, rouge_pseudo)
        ajouter_joueur_partie(bdd, idJ1, id_partie, 1, rouge_pseudo)


    if vert_ia == "on":
        vert_ia = True
        vert_pseudo = "Vertex (IA)"
        idJ2 = id_joueur_from_pseudo(bdd, vert_pseudo)
        ajouter_joueur_partie(bdd, idJ2, id_partie, 2, vert_pseudo)


    if jaune_ia == "on":
        jaune_ia = True
        jaune_pseudo = "Jaunette (IA)"
        idJ3 = id_joueur_from_pseudo(bdd, jaune_pseudo)
        ajouter_joueur_partie(bdd, idJ3, id_partie, 3, jaune_pseudo)

    if bleu_ia == "on":
        bleu_ia = True
        bleu_pseudo = "Bleuette (IA)"
        idJ4 = id_joueur_from_pseudo(bdd, bleu_pseudo)
        ajouter_joueur_partie(bdd, idJ4, id_partie, 4, bleu_pseudo)

    # Id du joueur connecté
    idJ1 = session["id_joueur"]

    ajouter_joueur_partie(bdd, idJ1, id_partie, couleur_hote, session["pseudo"])

    initialisation_pieces_joueur(bdd, id_partie, idJ1)

    return id_partie, couleur_hote, difficulte


    
def online_ready(socketio, utilisateur_ready, id_joueur):
    bdd=get_db()
    id_partie = session["id_partie"]
    sid = request.sid 
    if id_partie not in utilisateur_ready:
        utilisateur_ready[id_partie] = {}

    utilisateur_ready[id_partie][sid] = session["pseudo"]
    createur = createur_partie(bdd, session["id_partie"])
    i=0
    if createur == session["id_joueur"]:
        for pseudo in recuperer_pseudos_ia_partie(bdd, id_partie):
            utilisateur_ready[id_partie][sid+str(i)] = pseudo
            i+=1


    nombre_joueurs_ready=len([i for i in utilisateur_ready[id_partie]])
    l_joueurs_ready = list(utilisateur_ready[id_partie].values())
    joueurs={}
    l_joueurs= pseudo_joueurs_partie(bdd, id_partie)
    for e in l_joueurs:
            if e in l_joueurs_ready:
                joueurs[e]=True
            else:
                joueurs[e]=False

    socketio.emit("ready_out", data={"nombre_joueurs_ready": nombre_joueurs_ready, "joueurs":joueurs}, room=id_partie)


def jouer_coup_ia_online():
    """Récupère le coup que va jouer l'IA"""
    bdd = get_db()
    # récupération des données pour pouvoir utiliser les fonctions de l'IA
    id_partie = session["id_partie"]
    tour_actuel = recuperer_tour_actuel(bdd, id_partie)
    plateau = session["board"]
    L_pieces_restantes = []
    for i in range(1, 5):
        L_pieces_restantes.append(pieces_restantes_joueur(bdd, id_partie, id_joueur_from_couleur(bdd, id_partie, i)))

    difficulte = recuperer_difficulte(bdd, id_partie)
    
    if indice_dernier_coup(bdd, id_partie) < 4:
        premier_coup = True
    else:
        premier_coup = False

    coup, passer_tour = Appel_IA(plateau, L_pieces_restantes, tour_actuel, premier_coup, difficulte)  # enlever le renvoie de plateau_IA
    if passer_tour:
        return jsonify(passer_tour=True)
    
    id_piece, x, y, orientation, symetrie = (
        coup  # récupère le coup en différentes variables
    )
    x, y = int(x), int(y)
    # sinon placement de la pièce
    return placer_local(id_piece, x, y, orientation, symetrie)
