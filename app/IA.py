from plateau import *
from pieces import *
from jeu_local import *
from random import *


def placable(
    plateau: list[list[int]],
    id_piece: int,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    symetrie=0,
    premier_coup=False,
):

    coin_valide = False
    piece = recuperer_piece(
        id_piece, orientation, symetrie
    )  # récupérer la géométrie de la pièce
    L_cases = []  # liste des cases recouvertes par la pièce (x, y)
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                if y + i > 19 or x + j > 19:  # en dehors du plateau
                    plateau = restaurer_plateau(plateau)
                    return False
                if plateau[y + i][x + j] == 0 and verifier_regle1(
                    plateau, x + j, y + i, joueur
                ):  # case non occupée et vérifie la regle de ne pas coller une pièce à une autre de sa couleur
                    if (
                        not coin_valide
                    ):  #  si au moins un coin est connecté à la pièce, on ne vérifie pas les autres
                        coin_valide = verifier_regle2(
                            plateau, x + j, y + i, joueur, premier_coup
                        )
                    plateau[y + i][
                        x + j
                    ] = 5  # placer la pièce sur le plateau en attente de validation
                    L_cases.append((x + j, y + i))
                else:
                    plateau = restaurer_plateau(plateau)
                    return False

    plateau = restaurer_plateau(plateau)
    if coin_valide:
        return True
    else:
        return False


def possibiltes_placement(
    joueur: int, id_piece: int, plateau: list[list[int]], premier_coup = False
):
    endroits_placables = []
    for x in range(20):
        for y in range(20):
            if plateau[x][y] == 0:
                for orientation in range(4):
                    for symetrie in range(2):
                        oui = placable(
                            plateau,
                            id_piece,
                            x,
                            y,
                            joueur,
                            orientation,
                            symetrie,
                            premier_coup,
                        )
                        if oui:
                            endroits_placables.append(((x, y), orientation, symetrie))
    return endroits_placables


def eval_poss_placements(
    endroits_placables :list[tuple[tuple, int, int]]
):
    lst_coord = []
    for e in endroits_placables:
        if e[0] not in lst_coord:
            lst_coord.append(e[0])
    score = -len(lst_coord)
    return score


def eval_grosseur_piece(id_piece):
    piece = recuperer_piece(id_piece, 0, 0)
    score = 0
    for e in piece:
        for i in e:
            score += i
    return score


def eval_placement_centre(x, y):
    score = 0
    if (9 <= x <= 10) and (9 <= y <= 10):
        score = 2
    elif (7 <= x <= 12) and (7 <= y <= 12):
        score = 1
    return score

def eval_ensemble_coups_possibles(plateau, L_pieces_restantes, joueur):
    ensemble_coups_tot = {}
    score = 0
    for id_piece in L_pieces_restantes:
        endroits_placables = possibiltes_placement(joueur, id_piece, plateau)
        ensemble_coups_tot[id_piece] = endroits_placables.copy() # pour pouvoir jouer les coups après
        score -= eval_poss_placements(endroits_placables) # pour pouvoir évaluer si il y a beaucoup de possibilités après un coup
    return score, ensemble_coups_tot
    


if __name__ == "__main__":
    """tests"""
    plateau = creer_plateau_vide()
    id_piece = 18
    placer_piece(plateau, id_piece, 0, 0, 1, 1, 0, True)
    afficher_plateau_console(plateau)
    # print(possibiltes_placement(1, 21, plateau, False))
    # print(eval_poss_placements(1, 21, plateau, False))
    L_pieces_restantes = [i for i in range(1, 22)]
    L_pieces_restantes.remove(id_piece)
    print(eval_ensemble_coups_possibles(plateau, L_pieces_restantes, 1))
