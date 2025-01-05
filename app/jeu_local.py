from flask import *
from IA import Appel_IA
from bdd_connect import *
import uuid
from plateau import *
from ajout_bdd import *
from recuperation_bdd import *
from modification_bdd import *
from gestion import *

couleurs = {"r": 1, "v": 2, "j": 3, "b": 4}

def get_piece_local():
    """Renvoie la liste des pièces restantes des 4 joueurs
    
    Returns:
        tuple: pièces restantes des 4 joueurs
    """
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

def lancer_partie_local(id_partie:str):
    """Lance une partie locale
    """
    bdd = get_db()
    session["id_partie"] = id_partie
    board = reconstituer_plateau(bdd, id_partie)
    session["board"] = board

def creer_partie_local(rouge_ia:str, rouge_pseudo:str, vert_ia:str, vert_pseudo:str, jaune_ia:str, jaune_pseudo:str, bleu_ia:str, bleu_pseudo:str, difficulte:str):
    """Crée une partie locale
    
    Args:
        rouge_ia: on si le joueur rouge est une IA, off sinon
        rouge_pseudo: pseudo du joueur rouge
        vert_ia: on si le joueur vert est une IA, off sinon
        vert_pseudo: pseudo du joueur vert
        jaune_ia: on si le joueur jaune est une IA, off sinon
        jaune_pseudo: pseudo du joueur jaune
        bleu_ia: on si le joueur bleu est une IA, off sinon
        bleu_pseudo: pseudo du joueur bleu
        difficulte: difficulté de l'IA

    Returns:
        tuple: id de la partie, pseudos et difficulté
    """
    bdd = get_db()

    # création de l'id de la partie
    id_partie = uuid.uuid4().hex

    # détermination si ia ou joueurs invités, et affecte les bon ID
    ind_j = 1  # pour savoir combien de joueur non ia sont ajoutés
    if rouge_ia == "on":
        rouge_ia = True
        rouge_pseudo = "Rougeotte (IA)"
        idJ1 = id_joueur_from_pseudo(bdd, rouge_pseudo)
    else:
        rouge_ia = False
        idJ1 = session["id_joueur"]
        ind_j += 1

    if vert_ia == "on":
        vert_ia = True
        vert_pseudo = "Vertex (IA)"
        idJ2 = id_joueur_from_pseudo(bdd, vert_pseudo)
    else:
        vert_ia = False
        if ind_j == 1:
            idJ2 = session["id_joueur"]
        else:
            idJ2 = session["id_joueur"] + "-" + str(ind_j)  # utilisation des compes invités
        ind_j += 1

    if jaune_ia == "on":
        jaune_ia = True
        jaune_pseudo = "Jaunette (IA)"
        idJ3 = id_joueur_from_pseudo(bdd, jaune_pseudo)
    else:
        jaune_ia = False
        if ind_j == 1:
            idJ3 = session["id_joueur"]
        else:
            idJ3 = session["id_joueur"] + "-" + str(ind_j)
        ind_j += 1

    if bleu_ia == "on":
        bleu_ia = True
        bleu_pseudo = "Bleuette (IA)"
        idJ4 = id_joueur_from_pseudo(bdd, bleu_pseudo)
    else:
        bleu_ia = False
        if ind_j == 1:
            idJ4 = session["id_joueur"]
        else:
            idJ4 = session["id_joueur"] + "-" + str(ind_j)
        ind_j += 1

    # détermination de la difficulté
    if difficulte == "1":
        difficulte = 1
    elif difficulte == "2":
        difficulte = 2
    elif difficulte == "3":
        difficulte = 3
    else:
        difficulte = 0

    # Création de la partie
    creer_partie_bdd(bdd, id_partie, session["id_joueur"], difficulte, 0)

    # Ajout des joueurs
    ajouter_joueur_partie(bdd, idJ1, id_partie, 1, rouge_pseudo)
    ajouter_joueur_partie(bdd, idJ2, id_partie, 2, vert_pseudo)
    ajouter_joueur_partie(bdd, idJ3, id_partie, 3, jaune_pseudo)
    ajouter_joueur_partie(bdd, idJ4, id_partie, 4, bleu_pseudo)
 
    # Initialisation des pièces
    initialisation_pieces_joueur(bdd, id_partie, idJ1)
    initialisation_pieces_joueur(bdd, id_partie, idJ2)
    initialisation_pieces_joueur(bdd, id_partie, idJ3)
    initialisation_pieces_joueur(bdd, id_partie, idJ4)

    return id_partie, rouge_pseudo, vert_pseudo, jaune_pseudo, bleu_pseudo, difficulte

def preview_local():
    """Prévisualise le placement d'une pièce sur le plateau
    
    Returns:
        tuple: plateau modifé et si la pièce a été placée
    """
    session["board"] = [
        cell.copy() for cell in session["board_avant"]
    ]  # passe au tableau d'avant la preview d'avant celle-ci

    piece = request.get_json()  # récupère les données brutes envoyées par ajax
    exploit = piece["piece"][0]

    orientation = piece["piece"][
        2
    ]  # prend la partie des données ajax liée à l'orientation

    joueur = couleurs[
        exploit[0]
    ]  # prend la partie des données ajax liée à l'orientation et la transforme en int

    type_piece = exploit[1:len(exploit)]  # prends la partie des données ajax liée au type de pièce
    id_piece = int(type_piece)  # la met sous le bon format

    case_coord = piece["piece"][1]  # prend la partie des données ajax liée aux coordonnées de la case sur laquelle on veut faire la preview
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

    if session["board"] == session["board_avant"]:  # si le plateau n'a pas changé, la piece n'est pas prévisualisée, donc on renvoit false
        return jsonify(tab=session["board"], bool=False)

    if not is_placed:
        session["board"] = [
            cell.copy() for cell in session["board_avant"]
        ]  # si pas placée on revient au tableau d'avant (fait disparaître la pièce)

    return jsonify(
        tab=session["board"], bool=is_placed
    )  # renvoie le tableau et si la pièce à été placée sous format json



def placer_local(id_piece, x, y, orientation, symetrie):
    """Place une pièce sur le plateau

    Args:
        id_piece: id de la pièce
        x: coordonnée x
        y: coordonnée y
        orientation: orientation de la pièce
        symetrie: symétrie de la pièce

    Returns:
        tuple: plateau modifié et si la pièce a été placée OU si fin de partie
    """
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

    # on recupere les pieces restantes de chaque joueur
    id_rouge = id_joueur_from_couleur(bdd, id_partie, 1)
    id_vert = id_joueur_from_couleur(bdd, id_partie, 2)
    id_jaune = id_joueur_from_couleur(bdd, id_partie, 3)
    id_bleu = id_joueur_from_couleur(bdd, id_partie, 4)
    pj1 = pieces_restantes_joueur(bdd, id_partie, id_rouge)
    pj2 = pieces_restantes_joueur(bdd, id_partie, id_vert)
    pj3 = pieces_restantes_joueur(bdd, id_partie, id_jaune)
    pj4 = pieces_restantes_joueur(bdd, id_partie, id_bleu)

    return jsonify(
        tab=session["board"], pj1=pj1, pj2=pj2, pj3=pj3, pj4=pj4, bool=is_placed
    )

def annuler_dernier_coup_local():
    """Renvoie le plateau à l'état précédent
    
    Returns:
        tuple: plateau modifié et si le coup a été annulé
    """
    bdd = get_db()
    id_partie = session["id_partie"]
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

    return jsonify(
        tab=session["board"], reussite = reussite, message=message, pj1=pj1, pj2=pj2, pj3=pj3, pj4=pj4)

def pseudo_tour_actuel_local(bdd, id_partie):
    """Renvoie le pseudo du joueur dont c'est le tour et sa couleur
    
    Args:
        bdd: connexion à la base de données
        id_partie: identifiant de la partie

    Returns:
        tuple: pseudo et couleur du joueur
    """
    num = recuperer_tour_actuel(bdd, id_partie)
    id_joueur = id_joueur_from_couleur(bdd, id_partie, num)
    pseudo = recuperer_pseudo_local(bdd, id_partie, id_joueur)
    D_couleur = {1: "rouge", 2: "vert", 3: "jaune", 4: "bleu"}
    return pseudo, D_couleur[num]


def fin_partie_local():
    """Affiche la page de fin de partie et attribue les points
    
    Returns:
        template: page de fin de partie avec les points de chaque joueur
    """
    bdd = get_db()
    id_partie = session["id_partie"]
    L_points = calculer_points_partie_local()  # contient les points de chaque joueur sous forme de tuple (points, id_couleur_joueur)
    L_points = sorted(L_points, key=lambda tup: tup[0], reverse=True)  # tri par points en fonction du premier élément du tuple

    L_joueurs_couleur_points = []
    for elem in L_points:
        couleur = elem[1]
        id_joueur = id_joueur_from_couleur(bdd, id_partie, couleur)
        pseudo = recuperer_pseudo_local(bdd, id_partie, id_joueur)
        L_joueurs_couleur_points.append((pseudo, couleur, elem[0]))

    return render_template("page_de_fin.html", id_partie=id_partie, pseudo=session["pseudo"], L_joueurs_couleur_points=L_joueurs_couleur_points)

def jouer_coup_ia_local():
    """Récupère le coup que va jouer l'IA
    
    Returns:
        redirection vers placer_local si la pièce est placée, sinon renvoie passer_tour=True
    """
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
