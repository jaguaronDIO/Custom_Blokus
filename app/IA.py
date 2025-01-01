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


def creer_pieces():
    """remplit le dictionnaire dic_piece de toutes les pieces constructibles sans doublons ordonnées par id_piece"""
    for id_piece in range(1, 22):
        dic_piece[id_piece] = []
        for orientation in range(4):
            for symetrie in range(2):
                piece = array(recuperer_piece(id_piece, orientation, symetrie))
                if not array_dans_tab(piece, dic_piece[id_piece]):
                    dic_piece[id_piece].append(piece)
                    dic_piec_or_sym[str(piece)] = (orientation, symetrie)


def creer_plateau_vide_IA() -> ndarray:
    """Créer un plateau IA vide

    Returns:
        ndarray: plateau IA
    """
    plateau = zeros((20, 20), dtype=int)
    plateau[0, 0] = -15
    plateau[0, 19] = -15
    plateau[19, 0] = -15
    plateau[19, 19] = -15
    return plateau


def prochains_emplacements_joueur(joueur: int, plateau: ndarray):
    """fais en sorte que les -joueur correspondent bien aux coins des pièces où seul le joueur joueur peut placer
       des pièces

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
    """Place la piece comme décris en entrée de fonction et mets aux coins des carrés placés des -joueur si les cases
        valaient 0 des -5 si les cases étaient déja négatives et ne place rien sinon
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


def placer_piece_joueur_plateau_IA(
    plateau: list[list[int]],
    id_piece: int,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    symetrie: int,
):
    """Place une pièce sur le plateau IA en prenant les mêmes arguments que placer_piece (exepté le premier coup).
       N'effectue aucune vérification

    Args:
        plateau (list[list[int]]): plateau IA
        id_piece (int): identifiant de la piece
        x (int): numéro de la colonne ou on veut placer la première case
        y (int): numéro de la ligne ou on veut placer la première case
        joueur (int): numéro du joueur
        orientation (int): numéro d'orientation de la pièce
        symetrie (int): numéro de symétrie de la pièce.
    """
    piece = array(recuperer_piece(id_piece, orientation, symetrie))
    placer_piece_IA(plateau, piece, x, y, joueur)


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
def possibiltes_placement(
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
    """fonction d'évaluation de l'alpha beta, évalue la situation en entrée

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
        coup_poss = possibiltes_placement(joueur, 17, plateau, premier_coup)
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
        coup_poss = possibiltes_placement(joueur, 17, plateau, premier_coup)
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

    coup_poss = possibiltes_placement_list(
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
def possibiltes_placement_list(
    joueur: int,
    L_pieces_restantes: list[list[int]],
    plateau: ndarray,
    premier_coup=False,
) -> list[tuple]:
    """calcule l'ensemble des coup possibles à partir d'une situation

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

    coups_poss = possibiltes_placement_list(
        joueur, L_pieces_restantes, plateau, premier_coup
    )
    if coups_poss == []:
        return None
    return choice(coups_poss)


def IA(
    plateau_IA: ndarray,
    L_pieces_restantes: list[list[int]],
    joueur: int,
    premier_coup: bool,
    difficulte: int,
) -> tuple[ndarray, tuple, bool]:
    """Prends la situation actuelle du jeu et joue un coup en utilisant l'IA correspondant au niveau de difficulté choisi

    Args:
        plateau_IA (ndarray): le plateau uniquement utilisé par l'IA (doit être initialisé au début de la partie par creer_plateau_vide_IA)
        L_pieces_restantes (list[list[int]]): liste contenant quatres liste d'entiers correspondant chacune aux id_pieces restant pour chaque joueur
        par exemple L_pieces_restantes[0] renvoie la liste des id_pieces restant au joueur 1
        joueur (int): numéro du joueur
        premier_coup (bool): vaut True si c'est le premier coup False sinon
        difficulte (int) : choisit l'IA qui va être jouée

    Returns:
        tuple[ndarray, tuple, bool]: l'array du tuple correspond au plateau_IA modifié par le coup de l'IA
                                 le tuple en deuxième élément corresponds au coup de l'IA sous la forme :
                                 (id_piece, x, y, orientation, symetrie)
                                 le booléen correspond à si l'IA passe son tour ou pas
    """

    if difficulte == 1:
        meill_coup = aleatoire(plateau_IA, joueur, premier_coup, L_pieces_restantes)
    elif difficulte == 2:
        meill_coup, val_meill_coup = alpha_beta(
            plateau_IA, joueur, 1, premier_coup, L_pieces_restantes, 2, joueur
        )
    elif difficulte == 3:
        meill_coup, val_meill_coup = alpha_beta(
            plateau_IA, joueur, 1, premier_coup, L_pieces_restantes, 3, joueur
        )
    elif difficulte == 4:
        meill_coup = monte_carlo(
            plateau_IA, joueur, premier_coup, L_pieces_restantes, 4, 10
        )

    if meill_coup is None:
        return plateau_IA, None, True
    id_piece, (x, y), piece, ancrage = meill_coup
    orientation, symetrie = dic_piec_or_sym[str(piece)]
    coup_placable = id_piece, y - ancrage[1], x - ancrage[0], orientation, symetrie
    L_pieces_restantes[joueur - 1].remove(id_piece)
    placer_piece_IA(plateau_IA, piece, y, x, joueur, ancrage)
    return plateau_IA, coup_placable, False


def init_IA() -> ndarray:
    """Initialise une partie où il y a une ou des IA

    Returns:
        ndarray: plateau IA
    """
    plateau_IA = creer_plateau_vide_IA()
    creer_pieces()
    return plateau_IA


if __name__ == "__main__":
    """tests"""

    plateau_IA = init_IA()  # à mettre à jour
    plateau = creer_plateau_vide()
    coup = None

    L_pieces_restantes = [
        [i for i in range(1, 22)] for p in range(4)
    ]  # représente les pj1, pj2, pj3, pj4 dans un seul et même tableau
    # les fonctions IA fonctionnent que avec ça donc il faudra à la place de leur envoyer
    # L_piece_restante leur envoyer [pj1, pj2, pj3, pj4]

    passer_tour1 = False
    passer_tour2 = False
    passer_tour3 = False

    difficulte1 = 2
    difficulte2 = 2
    difficulte3 = 2

    plateau_IA, coup, passer_tour1 = IA(
        plateau_IA, L_pieces_restantes, 1, True, difficulte1
    )  # joue le coup de l'IA attachée au joueur 1 (met à jour le plateau IA aussi)
    id_piece, x, y, orientation, symetrie = (
        coup  # récupère le coup en différentes variables
    )
    joueur = 1
    placer_piece(
        plateau, id_piece, x, y, joueur, orientation, symetrie, True
    )  # joue le coup sur le vrai plateau

    plateau_IA, coup, passer_tour2 = IA(
        plateau_IA, L_pieces_restantes, 2, True, difficulte2
    )  # joue le coup de l'IA attachée au joueur 1 (met à jour le plateau IA aussi)
    id_piece, x, y, orientation, symetrie = (
        coup  # récupère le coup en différentes variables
    )
    joueur = 2
    placer_piece(
        plateau, id_piece, x, y, joueur, orientation, symetrie, True
    )  # joue le coup sur le vrai plateau

    plateau_IA, coup, passer_tour3 = IA(
        plateau_IA, L_pieces_restantes, 3, True, difficulte3
    )  # joue le coup de l'IA attachée au joueur 1 (met à jour le plateau IA aussi)
    id_piece, x, y, orientation, symetrie = (
        coup  # récupère le coup en différentes variables
    )
    joueur = 3
    placer_piece(
        plateau, id_piece, x, y, joueur, orientation, symetrie, True
    )  # joue le coup sur le vrai plateau

    joueur = 4
    id_piece = 1
    x, y = (19, 19)
    orientation = 0
    symetrie = 0
    premier_coup = True
    placer_piece(
        plateau, id_piece, x, y, joueur, orientation, symetrie, premier_coup
    )  # on imagine qu'un joueur joue ce coup
    L_pieces_restantes[joueur - 1].remove(
        id_piece
    )  # on enlève la pièce des pièces pouvant être jouées,
    # on fera certainement autrement avec les pj1, pj2...

    placer_piece_joueur_plateau_IA(
        plateau_IA, id_piece, x, y, joueur, orientation, symetrie
    )  # voilà comment on met à jour le plateau IA une fois qu'un joueur à joué son coup

    print(plateau_IA)
    afficher_plateau_console(plateau)
    # les deux derniers print sont juste là pour voir ce qu'il s'est passé
