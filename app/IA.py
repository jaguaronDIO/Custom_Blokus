from plateau import *
from pieces import *
from jeu_local import *
from random import *
from numpy import *
from memoization import *
from copy import *
from time import *

dic_piece = {}  # stockera les différentes configurations possible de chaque pièce
dic_piec_or_sym = {}

# les dictonnaires suivants servent à comprendre quels joueurs peuvent placer une pièce à partir d'une case
# ayant un numéro négatif sur la plateau IA
dic_plac = {
    -1: (1,),
    -2: (2,),
    -3: (3,),
    -4: (4,),
    -5: (1, 2),
    -6: (1, 3),
    -7: (1, 4),
    -8: (2, 3),
    -9: (2, 4),
    -10: (3, 4),
    -11: (1, 2, 3),
    -12: (2, 3, 4),
    -13: (1, 3, 4),
    -14: (1, 2, 4),
    -15: (1, 2, 3, 4),
}

dic_plac_inv = {
    (): 0,
    (1,): -1,
    (2,): -2,
    (3,): -3,
    (4,): -4,
    (1, 2): -5,
    (1, 3): -6,
    (1, 4): -7,
    (2, 3): -8,
    (2, 4): -9,
    (3, 4): -10,
    (1, 2, 3): -11,
    (2, 3, 4): -12,
    (1, 3, 4): -13,
    (1, 2, 4): -14,
    (1, 2, 3, 4): -15,
}

dic_plac_j = {
    1: (-1, -5, -6, -7, -11, -13, -14, -15),
    2: (-2, -5, -8, -9, -11, -12, -14, -15),
    3: (-3, -6, -8, -10, -11, -12, -13, -15),
    4: (-4, -7, -9, -10, -12, -13, -14, -15),
}


def array_dans_tab(array: ndarray, tab: list[ndarray]) -> bool:
    """Vérifie si un array est dans un tableau d'arrays

    Args:
        array (ndarray): array
        tab (list[ndarray]): tableau d'arrays

    Returns:
        bool: True array est dans tab, False sinon
    """
    for e in tab:
        if array_equal(array, e):
            return True
    return False


def creer_pieces_ia():
    """remplit le dictionnaire dic_piece de toutes les pieces constructibles sans doublons ordonnées par id_piece"""
    for id_piece in range(1, 22):
        dic_piece[id_piece] = []
        for orientation in range(4):
            for symetrie in range(2):
                piece = array(recuperer_piece(id_piece, orientation, symetrie))
                if not array_dans_tab(piece, dic_piece[id_piece]):
                    dic_piece[id_piece].append(piece)
                    dic_piec_or_sym[str(piece)] = (orientation, symetrie)


def recuperer_cases_adjacentes_coins(plateau:ndarray, i: int, j: int) -> list[tuple]:
    """récupère les coordonnées des cases aux coins de la case de coordonnées (i,j)

    Args:
        plateau (ndarray): plateau_IA 
        i (int): numéro de la ligne de la case en question
        j (int): numéro de la colonne de la case en question

    Returns:
        list[tuple]: Liste des coordonnées des cases situées aux coins de la case considérée
    """
    h = i - 1
    b = i + 1
    b_max = 19
    g = j - 1
    d = j + 1
    d_max = 19
    L_pos = []
    if h >= 0:
        if g >= 0 and plateau[h, g] <= 0:
            L_pos.append((h, g))
        if d <= d_max and plateau[h, d] <= 0:
            L_pos.append((h, d))
    if b <= b_max:
        if g >= 0 and plateau[b, g] <= 0:
            L_pos.append((b, g))
        if d <= d_max and plateau[b, d] <= 0:
            L_pos.append((b, d))
    return L_pos


def recuperer_faux_coins_adjacentes_bords(plateau:ndarray, i: int, j: int) -> list[tuple]:
    """ récupère les coordonnées des cases adjacentes de la case de coordonnées (i,j)

    Args:
        plateau (ndarray): plateau_IA
        i (int): numéro de la ligne de la case en question
        j (int): numéro de la colonne de la case en question

    Returns:
        list[tuple]: Liste des coordonnées des cases adjacentes à la case considérée
    """
    h = i - 1
    b = i + 1
    b_max = 19
    g = j - 1
    d = j + 1
    d_max = 19
    L_pos = []
    if h >= 0 and plateau[h, j] <= 0:
        L_pos.append((h, j))
    if b <= b_max and plateau[b, j] <= 0:
        L_pos.append((b, j))
    if g >= 0 and plateau[i, g] <= 0:
        L_pos.append((i, g))
    if d <= d_max and plateau[i, d] <= 0:
        L_pos.append((i, d))
    return L_pos



def creer_plateau_IA(plateau: ndarray) -> ndarray:
    """Crée un plateau IA à partir d'un plateau normal

    Args:
        plateau (ndarray): plateau

    Returns:
        ndarray: plateau_IA
    """
    plateau_IA = zeros((20, 20), dtype=int)
    # gestion des coins :
    if plateau[0, 0] == 0:
        plateau_IA[0, 0] = -15
    if plateau[0, 19] == 0:
        plateau_IA[0, 19] = -15
    if plateau[19, 0] == 0:
        plateau_IA[19, 0] = -15
    if plateau[19, 19] == 0:
        plateau_IA[19, 19] = -15
    
    # gestion des indices des pièces et ajout de tous les coins possibles
    for i in range(20):
        for j in range(20):
            x = plateau[i, j]  # x indice du joueur, ou 0 = case vide
            if x > 0:  # si c'est une pièce appartennant à un joueur d'indice x
                plateau_IA[i, j] = x
                L_pos = recuperer_cases_adjacentes_coins(plateau_IA, i, j)
                for pos in L_pos:
                    a, b = pos
                    if plateau_IA[a, b] == 0:
                        plateau_IA[a, b] = -x
                    else:
                        lst_joueur_poss = list(dic_plac[plateau_IA[a, b]])
                        if x not in lst_joueur_poss:
                            lst_joueur_poss.append(x)
                            lst_joueur_poss.sort()
                            plateau_IA[a, b] = dic_plac_inv[tuple(lst_joueur_poss)]
                
    for i in range(20):
        for j in range(20):
            x = plateau_IA[i, j]
            if x > 0:  # si c'est une pièce appartennant à un joueur d'indice x
                # suppresion des coins du joueur collés à cette case
                L_pos = recuperer_faux_coins_adjacentes_bords(plateau_IA, i, j)
                for pos in L_pos:  # liste des cases dont on doit supprimer la possibilité de placer une pièce
                    a, b = pos
                    if plateau_IA[a, b] < 0:
                        lst_joueur_poss = list(dic_plac[plateau_IA[a, b]])
                        if x in lst_joueur_poss:
                            lst_joueur_poss.remove(x)
                            plateau_IA[a, b] = dic_plac_inv[tuple(lst_joueur_poss)]
                
                

    return plateau_IA

def prochains_emplacements_joueur(joueur: int, plateau: ndarray):
    """Enlève tous les endroits ou le joueur ne pourra pas jouer le petit carré 

    Args:
        joueur (int): numéro du joueur
        plateau (ndarray): plateau IA
    """
    emplacements_tot = []
    for e in dic_plac_j[joueur]:
        emplacements_tot.append(where(plateau == e))
    for emplacements in emplacements_tot:
        for i in range(len(emplacements[0])):
            x = emplacements[0][i]
            y = emplacements[1][i]
            if not (verifier_regle2(plateau, y, x, joueur)) or not (
                verifier_regle1(plateau, y, x, joueur)
            ):
                lst_poss = list(dic_plac[plateau[x, y]])
                lst_poss.remove(joueur)
                plateau[x, y] = dic_plac_inv[tuple(lst_poss)]


def placer_piece_IA(
    plateau: ndarray,
    piece: list[list[int]],
    x: int,
    y: int,
    joueur: int,
    ancrage=(0, 0),
):
    """Place la piece comme décris en entrée de fonction et mets aux coins des carrés placés des nombres négatifs
       correspondant à qui peu jouer le petit carré ici (les liens entres nombres négatifs et qui peut jouer sont
       faits dans les dic_plac)
        Ne fais aucune vérification

    Args:
        plateau (ndarray): plateau IA
        piece (list[list[int]]): pièce
        x (int): colonne on on va placer le point d'ancrage de la pièce
        y (int): ligne on on va placer le point d'ancrage de la pièce
        joueur (int): numéro du joueur
        ancrage (tuple, optional): point d'ancarge de la pièce. Defaults to (0, 0).
    """
    x_ancrage, y_ancrage = ancrage
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                i_ancrage = i - x_ancrage
                j_ancrage = j - y_ancrage
                plateau[y + i_ancrage, x + j_ancrage] = joueur  # placer la pièce
                L_pos_verif = [
                    (y + i_ancrage - 1, x + j_ancrage - 1),
                    (y + i_ancrage - 1, x + j_ancrage + 1),
                    (y + i_ancrage + 1, x + j_ancrage - 1),
                    (y + i_ancrage + 1, x + j_ancrage + 1),
                ]  # liste des 4 positions où on pourra peut-être placer une pièce ensuite (coins)
                for (
                    pos
                ) in (
                    L_pos_verif
                ):  # toute cette partie s'occupe de mettre à jour le plateau IA pour savoir
                    # qui peut placer ces pièces autour de la pièce qu'on est en train de placer
                    a, b = pos
                    if a >= 0 and a < 20 and b >= 0 and b < 20:
                        if plateau[a, b] == 0:
                            plateau[a, b] = -joueur
                        elif plateau[a, b] < 0:
                            lst_joueur_poss = list(dic_plac[plateau[a, b]])
                            if joueur not in lst_joueur_poss:
                                lst_joueur_poss.append(joueur)
                                lst_joueur_poss.sort()
                                plateau[a, b] = dic_plac_inv[tuple(lst_joueur_poss)]

    prochains_emplacements_joueur(
        joueur, plateau
    )  # affine les endroits ou on peut placer ces pièces

def placable(
    plateau: ndarray,
    x: int,
    y: int,
    joueur: int,
    piece: list[list[int]],
    premier_coup: bool,
    ancrage: tuple,
) -> bool:
    """Vérifie si une piece est plaçable ou non en faisant le coup proposé en entrée

    Args:
        plateau (ndarray): plateau IA
        x (int): colonne proposée pour placer le point d'ancrage de la pièce
        y (int): ligne proposée pour placer le point d'ancrage de la pièce
        joueur (int): numéro du joueur qui veut placer la pièce
        piece (list[list[int]]): pièce
        premier_coup (bool): vaut True si c'est le premier coup False sinon.
        ancrage (tuple): point d'ancrage de la pièce.

    Returns:
        bool: True si le coup est possible, False sinon
    """
    x_ancrage, y_ancrage = ancrage

    coin_valide = False  # variable vérifiant si la pièce est connectée à un coin d'une pièce de même couleur
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                i_ancrage = i - x_ancrage
                j_ancrage = j - y_ancrage
                if (
                    y + i_ancrage > 19
                    or x + j_ancrage > 19
                    or y + i_ancrage < 0
                    or x + j_ancrage < 0
                ):  # en dehors du plateau
                    return False
                if plateau[y + i_ancrage, x + j_ancrage] <= 0 and verifier_regle1(
                    plateau, x + j_ancrage, y + i_ancrage, joueur
                ):  # case non occupée et vérifie la regle de ne pas coller une pièce à une autre de sa couleur
                    if (
                        not coin_valide
                    ):  #  si au moins un coin est connecté à la pièce, on ne vérifie pas les autres
                        coin_valide = verifier_regle2(
                            plateau, x + j_ancrage, y + i_ancrage, joueur, premier_coup
                        )
                else:
                    return False
    return coin_valide


@cached  # memoisation de la fonction
def possibilites_placement_piece(
    joueur: int, id_piece: int, plateau: ndarray, premier_coup=False
) -> list[tuple]:
    """Calcule l'ensemble des coups possibles de la pièce id_piece du joueur joueur

    Args:
        joueur (int): numéro du joueur que l'on considère
        id_piece (int): identifiant de la piece
        plateau (ndarray): plateau IA
        premier_coup (bool, optional): vaut True si c'est le premier coup False sinon. Defaults to False.

    Returns:
        list[tuple]: ensemble des coups possibles de la pièce id_piece du joueur joueur
    """
    endroits_placables = []
    endroits_a_tester = []
    for e1 in dic_plac_j[joueur]:
        endroits_a_tester.append(where(plateau == e1))
    for e in endroits_a_tester:
        for i in range(len(e[0])):
            x = e[0][i]
            y = e[1][i]
            for piece in dic_piece[id_piece]:
                for i in range(len(piece)):  # pour tous les ancrages possibles
                    for j in range(len(piece[i])):  # pour tous les ancrages possibles
                        if piece[i][j] == 1:  # pour tous les ancrages possibles
                            oui = placable(
                                plateau, y, x, joueur, piece, premier_coup, (i, j)
                            )
                            if oui:
                                endroits_placables.append(((x, y), piece, (i, j)))

    return endroits_placables

@cached  # memoisation de la fonction
def eval_grosseur_piece(id_piece: int) -> int:
    """renvoie la taille de la pièce

    Args:
        id_piece (int): identifiant de la piece

    Returns:
        int: taille de la pièce
    """
    piece = dic_piece[id_piece][0]
    score = 0
    for e in piece:
        for i in e:
            score += i
    return score


def eval_placement_centre(x: int, y: int) -> int:
    """donne 1 point si l'emplacement conquis n'est pas au centre plus sinon

    Args:
        x (int): ligne sur laquelle est la case conquise
        y (int): colonne sur laquelle est la case conquise

    Returns:
        int: score
    """
    score = 1
    if (9 <= x <= 10) and (9 <= y <= 10):
        score = 3
    elif (7 <= x <= 12) and (7 <= y <= 12):
        score = 2
    return score


def eval_situation(
    plateau: ndarray, L_pieces_restantes: list[list[int]], joueur: int
) -> int:
    """fonction d'évaluation, évalue la situation en entrée

    Args:
        plateau (ndarray): plateau actuel (celui spécial IA avec les entiers négatifs)
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restants pour chaque joueur
        joueur (int): numéro du joueur maximiseur

    Returns:
        int: score de la situation
    """
    score = 0
    if L_pieces_restantes[joueur - 1] == []:
        score += 15
    for id_piece in L_pieces_restantes[joueur - 1]:
        score -= 2 * eval_grosseur_piece(id_piece)
    cases_prises = where(plateau == joueur)
    for i in range(len(cases_prises[0])):
        x = cases_prises[0][i]
        y = cases_prises[1][i]
        score += eval_placement_centre(x, y)
    for e in dic_plac_j[joueur]:
        score += count_nonzero(plateau == e)
    return score


@cached  # memoisation de la fonction
def alpha_beta(
    plateau: ndarray,
    joueur: int,
    profondeur: int,
    premier_coup: bool,
    L_pieces_restantes: list[list[int]],
    profondeur_max: int,
    joueur_actuel: int,
    alpha=-float("inf"),
    beta=float("inf"),
) -> tuple[tuple, int]:
    """Choisit le meilleur coup selon l'algorithme alpha beta pruning en fonction de la situation

    Args:
        plateau (ndarray): plateau actuel (celui spécial IA avec les entiers négatifs)
        joueur (int): numéro du joueur maximiseur
        profondeur (int): profondeur actuelle dans le sens des appels récursifs (1 appel = +1 de profondeur)
        premier_coup (bool): vaut True si c'est le premier coup False sinon
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur
        profondeur_max (int): profondeur maximale qu'on peut atteindre (cas de base)
        joueur_actuel (int): numéro du joueur actuel dans les appels de fonction si différent de joueur alors c'est un minimiseur
        alpha (float, optional): alpha de l'algorithme alpha beta pruning. Defaults to -float("inf").
        beta (float, optional): beta de l'algorithme alpha beta pruning. Defaults to float("inf").

    Returns:
        tuple[tuple, int]: le premier indice de ce tuple correspond a un tuple qui correspond au meilleur coup selon l'algorithme
                           le deuxième indice correspond à la valeur de ce coup selon l'algorithme
    """
    if profondeur == profondeur_max:
        e = eval_situation(plateau, L_pieces_restantes, joueur)

        return (), e

    if (
        premier_coup
    ):  # le premier coup est hardcodé vu que c'est celui qui a la meilleure évaluation au début
        coup_poss = possibilites_placement_piece(joueur, 17, plateau, premier_coup)
        L_pieces_restantes[joueur - 1].remove(17)
        val_meill_coup = -float("inf")
        meill_coup = None
        for coup in coup_poss:
            (x, y), piece, ancrage = coup
            plateau_copy = plateau.copy()
            placer_piece_IA(
                plateau_copy,
                piece,
                y,
                x,
                joueur_actuel,
                ancrage,
            )
            val_coup_act = eval_situation(plateau_copy, L_pieces_restantes, joueur)
            if val_coup_act > val_meill_coup:
                val_meill_coup = val_coup_act
                meill_coup = (17, coup[0], coup[1], coup[2])
        L_pieces_restantes[joueur - 1].append(17)
        return meill_coup, val_meill_coup

    meill_coup = None
    if joueur_actuel == joueur:
        val_meill_coup = -float("inf")
    else:
        val_meill_coup = float("inf")

    endroits_a_tester = []
    for e1 in dic_plac_j[joueur_actuel]:
        endroits_a_tester.append(where(plateau == e1))
    L_pieces_restantes[joueur_actuel - 1].sort(
        reverse=True
    )  # on regarde d'abord les plus grandes pour que l'alpha beta puisse couper des branches au plus tôt possible
    for e in endroits_a_tester:
        if alpha >= beta:
            break
        for id_piece in L_pieces_restantes[joueur_actuel - 1]:
            if alpha >= beta:
                break
            for i in range(len(e[0])):
                if alpha >= beta:
                    break
                x = e[0][i]
                y = e[1][i]
                for piece in dic_piece[id_piece]:
                    if alpha >= beta:
                        break
                    for i in range(len(piece)):
                        if alpha >= beta:
                            break
                        for j in range(len(piece[i])):
                            if alpha >= beta:
                                break
                            if piece[i][j] == 1:
                                oui = placable(
                                    plateau,
                                    y,
                                    x,
                                    joueur_actuel,
                                    piece,
                                    premier_coup,
                                    (i, j),
                                )
                                if (
                                    oui
                                ):  # on vérifie si le coup est possible et on teste le coup

                                    coup = id_piece, (x, y), piece, (i, j)

                                    L_pieces_restantes_copy = deepcopy(
                                        L_pieces_restantes
                                    )

                                    L_pieces_restantes_copy[joueur_actuel - 1].remove(
                                        id_piece
                                    )

                                    plateau_copy = plateau.copy()
                                    placer_piece_IA(
                                        plateau_copy,
                                        piece,
                                        y,
                                        x,
                                        joueur_actuel,
                                        (i, j),
                                    )

                                    if joueur_actuel == 4:
                                        val_coup_actuel = alpha_beta(
                                            plateau_copy,
                                            joueur,
                                            profondeur + 1,
                                            premier_coup,
                                            L_pieces_restantes_copy,
                                            profondeur_max,
                                            1,
                                            alpha,
                                            beta,
                                        )[1]
                                    else:
                                        val_coup_actuel = alpha_beta(
                                            plateau_copy,
                                            joueur,
                                            profondeur + 1,
                                            premier_coup,
                                            L_pieces_restantes_copy,
                                            profondeur_max,
                                            joueur_actuel + 1,
                                            alpha,
                                            beta,
                                        )[1]

                                    if (
                                        joueur_actuel == joueur
                                    ):  # si on est le joueur qui nous intéresse on devient maximiseur
                                        if val_coup_actuel > alpha:
                                            alpha = val_coup_actuel
                                        if val_meill_coup < val_coup_actuel:
                                            val_meill_coup = val_coup_actuel
                                            meill_coup = coup
                                    else:  # sinon on est minimiseur
                                        if val_coup_actuel < beta:
                                            beta = val_coup_actuel
                                        if val_meill_coup > val_coup_actuel:
                                            val_meill_coup = val_coup_actuel
                                            meill_coup = coup

    if meill_coup is None:  # si le joueur actuel ne peut plus jouer
        if (
            joueur_actuel != joueur
        ):  # si c'est un autre joueur que celui qui nous intéresse on passe sont tour
            if joueur_actuel == 4:
                return alpha_beta(
                    plateau,
                    joueur,
                    profondeur + 1,
                    premier_coup,
                    L_pieces_restantes,
                    profondeur_max,
                    1,
                    alpha,
                    beta,
                )
            else:
                return alpha_beta(
                    plateau,
                    joueur,
                    profondeur + 1,
                    premier_coup,
                    L_pieces_restantes,
                    profondeur_max,
                    joueur_actuel + 1,
                    alpha,
                    beta,
                )
        else:  # sinon il ne sert plus à rien de continuer on s'arrête ici
            return None, eval_situation(plateau, L_pieces_restantes, joueur)
    return meill_coup, val_meill_coup


def monte_carlo(
    plateau: ndarray,
    joueur: int,
    premier_coup: bool,
    L_pieces_restantes: list[list[int]],
    max_profondeur: int,
    simulations: int,
) -> tuple[tuple, int]:
    """Calcule le meilleur coup selon l'algorithme de Monte Carlo

    Args:
        plateau (ndarray): plateau IA
        joueur (int): numéro du joueur
        premier_coup (bool): vaut True si c'est le premier coup False sinon
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur
        max_profondeur (int): profondeur maximale à atteindre dans les simulations
        simulations (int): nombre de simulations à effectuer pour chaque coup placé

    Returns:
        tuple[tuple, int]: meilleur coup selon cette IA
    """
    if (
        premier_coup
    ):  # le premier coup est hardcodé vu que c'est celui qui a la meilleure évaluation au début
        coup_poss = possibilites_placement_piece(joueur, 17, plateau, premier_coup)
        L_pieces_restantes[joueur - 1].remove(17)
        val_meill_coup = -float("inf")
        meill_coup = None
        for coup in coup_poss:
            (x, y), piece, ancrage = coup
            plateau_copy = plateau.copy()
            placer_piece_IA(
                plateau_copy,
                piece,
                y,
                x,
                joueur,
                ancrage,
            )
            val_coup_act = eval_situation(plateau_copy, L_pieces_restantes, joueur)
            if val_coup_act > val_meill_coup:
                val_meill_coup = val_coup_act
                meill_coup = (17, coup[0], coup[1], coup[2])
        L_pieces_restantes[joueur - 1].append(17)
        return meill_coup

    coup_poss = possibilites_placement_joueur(
        joueur, L_pieces_restantes, plateau
    )  # il ne sert à rien de calculer les coups
    # possibles au fur et à mesure comme dans l'alpha beta
    # car de toute les façons on va tous les tester

    meill_coup = None
    val_meill_coup = -float("inf")
    for coup in coup_poss:
        id_piece, (x, y), piece, ancrage = coup
        L_pieces_restantes[joueur - 1].remove(id_piece)
        score_total = 0
        for _ in range(simulations):
            plateau_copy = plateau.copy()
            L_pieces_restantes_copy = deepcopy(
                L_pieces_restantes
            )  # fais une copie en prenant compte le fait que c'est
            # un tableau de tableaux
            placer_piece_IA(
                plateau_copy,
                piece,
                y,
                x,
                joueur,
                ancrage,
            )
            score = simulation(
                plateau_copy, L_pieces_restantes_copy, joueur, max_profondeur
            )
            score_total += score

        val_coup_act = score_total / simulations
        if val_coup_act > val_meill_coup:
            val_meill_coup = val_coup_act
            meill_coup = coup

        L_pieces_restantes[joueur - 1].append(id_piece)
    return meill_coup


def simulation(
    plateau: ndarray,
    L_pieces_restantes: list[list[int]],
    joueur: int,
    max_profondeur: int,
) -> int:
    """Simule une partie jusqu'à la profondeur (dans le sens des appels récursifs) maxprofondeur

    Args:
        plateau (ndarray): plateau IA
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur
        joueur (int): numéro du joueur
        max_profondeur (int): profonseur maximale à atteindre

    Returns:
        int: évaluation de la situation pour le joueur joueur à la fin de la simulation
    """

    if joueur == 4:  # on passe au joueur suivant on a déja joué notre coup avant
        joueur_actuel = 1
    else:
        joueur_actuel = joueur + 1
    joueur_passe = [False, False, False, False]
    for _ in range(max_profondeur):
        if (
            joueur_passe[0] and joueur_passe[1] and joueur_passe[2] and joueur_passe[3]
        ):  # si c'est une fin de partie on arrête la simualation
            break
        if not joueur_passe[joueur_actuel - 1]:  # si le joueur actuel peut encore jouer

            endroits_a_tester = []
            for e1 in dic_plac_j[joueur_actuel]:
                endroits_a_tester.append(where(plateau == e1))

            shuffle(
                L_pieces_restantes[joueur_actuel - 1]
            )  # simule le choix de pièce aléatoire

            passer_j_suiv = False

            for (
                e
            ) in (
                endroits_a_tester
            ):  # vu que le plateau est déja mélangé aléatoirement il suffit de jouer le premier coup possible en suivant l'ordre des pièces du tableau en question
                if passer_j_suiv:
                    break
                for id_piece in L_pieces_restantes[joueur_actuel - 1]:
                    if passer_j_suiv:
                        break
                    for i in range(len(e[0])):
                        if passer_j_suiv:
                            break
                        x = e[0][i]
                        y = e[1][i]
                        for piece in dic_piece[id_piece]:
                            if passer_j_suiv:
                                break
                            for i in range(len(piece)):
                                if passer_j_suiv:
                                    break
                                for j in range(len(piece[i])):
                                    if passer_j_suiv:
                                        break
                                    if piece[i][j] == 1:
                                        oui = placable(
                                            plateau,
                                            y,
                                            x,
                                            joueur_actuel,
                                            piece,
                                            False,
                                            (i, j),
                                        )
                                        if oui:

                                            placer_piece_IA(
                                                plateau,
                                                piece,
                                                y,
                                                x,
                                                joueur_actuel,
                                                (i, j),
                                            )
                                            L_pieces_restantes[
                                                joueur_actuel - 1
                                            ].remove(id_piece)

                                            passer_j_suiv = True  # lorsqu'on a trouvé un coup applicable on arrête d'en chercher, on l'applique et on passe au joueur suivant

        if not (passer_j_suiv):
            joueur_passe[joueur_actuel - 1] = True

        if joueur_actuel == 4:  # Passage au joueur suivant
            joueur_actuel = 1
        else:
            joueur_actuel += 1

    return eval_situation(plateau, L_pieces_restantes, joueur)


def score_fin_partie(L_pieces_restantes: list[list[int]]) -> list[int]:
    """Calcule le score de fin de partie sans prendre en compte le petit carré

    Args:
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur

    Returns:
        list[int] : liste des scores de chaque joueur

    """
    score = [0, 0, 0, 0]
    for j in range(4):
        if L_pieces_restantes[j - 1] == []:
            score[j - 1] += 15
        else:
            for id_piece in L_pieces_restantes[j - 1]:
                score[j - 1] -= eval_grosseur_piece(id_piece)
    return score


@cached  # memoisation de la fonction
def possibilites_placement_joueur(
    joueur: int,
    L_pieces_restantes: list[list[int]],
    plateau: ndarray,
    premier_coup=False,
) -> list[tuple]:
    """calcule l'ensemble des coup possibles pour un joueur à partir d'une situation

    Args:
        joueur (int): numéro de joueur
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur
        plateau (ndarray): plateau IA
        premier_coup (bool, optional): vaut True si c'est le premier coup False sinon. Defaults to False.

    Returns:
        list[tuple]: _description_
    """

    endroits_placables = []
    endroits_a_tester = []
    for e1 in dic_plac_j[joueur]:
        endroits_a_tester.append(where(plateau == e1))
    for e in endroits_a_tester:
        for id_piece in L_pieces_restantes[joueur - 1]:
            for i in range(len(e[0])):
                x = e[0][i]
                y = e[1][i]
                for piece in dic_piece[id_piece]:
                    for i in range(len(piece)):
                        for j in range(len(piece[i])):
                            if piece[i][j] == 1:
                                oui = placable(
                                    plateau, y, x, joueur, piece, premier_coup, (i, j)
                                )
                                if oui:
                                    endroits_placables.append(
                                        (id_piece, (x, y), piece, (i, j))
                                    )

    return endroits_placables


def aleatoire(
    plateau: ndarray,
    joueur: int,
    premier_coup: bool,
    L_pieces_restantes: list[list[int]],
) -> tuple:
    """IA aléatoire

    Args:
        plateau (ndarray): plateau IA
        joueur (int): numéro du joueur
        premier_coup (bool): vaut True si c'est le premier coup False sinon
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur

    Returns:
        tuple: coup choisi aléatoirement
    """

    coups_poss = possibilites_placement_joueur(
        joueur, L_pieces_restantes, plateau, premier_coup
    )
    if coups_poss == []:
        return None
    return choice(coups_poss)

def init_IA(plateau) -> ndarray:
    """Initialise une partie où il y a une ou des IA

    Returns:
        ndarray: plateau IA
    """
    plateau = array(plateau)
    plateau_IA = creer_plateau_IA(plateau)
    if dic_piece == {}:  # si le dictionnaire des pièces n'est pas encore initialisé
        creer_pieces_ia()
    return plateau_IA


def Appel_IA(
    plateau: ndarray,
    L_pieces_restantes: list[list[int]],
    joueur: int,
    premier_coup: bool,
    difficulte: int,
) -> tuple[tuple, bool]:
    """Prends la situation actuelle du jeu et joue un coup en utilisant l'IA correspondant au niveau de difficulté choisi

    Args:
        plateau_IA (ndarray): le plateau uniquement utilisé par l'IA (doit être initialisé au début de la partie par creer_plateau_vide_IA)
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur
        par exemple L_pieces_restantes[0] renvoie la liste des id_pieces restant au joueur 1
        joueur (int): numéro du joueur
        premier_coup (bool): vaut True si c'est le premier coup False sinon
        difficulte (int) : choisit l'IA qui va être jouée

    Returns:
        le tuple correspond au coup de l'IA sous la forme :
        (id_piece, x, y, orientation, symetrie)
        le booléen correspond à si l'IA passe son tour ou pas
    """
    plateau_IA = init_IA(plateau)
    print(plateau_IA)

    if difficulte == 0:
        meill_coup = aleatoire(plateau_IA, joueur, premier_coup, L_pieces_restantes)
    elif difficulte == 1:
        meill_coup, val_meill_coup = alpha_beta(
            plateau_IA, joueur, 1, premier_coup, L_pieces_restantes, 2, joueur
        )
    elif difficulte == 2:
        meill_coup, val_meill_coup = alpha_beta(
            plateau_IA, joueur, 1, premier_coup, L_pieces_restantes, 3, joueur
        )
    elif difficulte == 3:
        meill_coup = monte_carlo(
            plateau_IA, joueur, premier_coup, L_pieces_restantes, 4, 10
        )

    if meill_coup is None:
        return None, True
    id_piece, (x, y), piece, ancrage = meill_coup
    orientation, symetrie = dic_piec_or_sym[str(piece)]
    coup_placable = id_piece,  x - ancrage[0], y - ancrage[1], orientation, symetrie
    L_pieces_restantes[joueur - 1].remove(id_piece)
    return coup_placable, False

