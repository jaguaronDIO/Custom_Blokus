from plateau import *
from pieces import *
from jeu_local import *
from random import *


def territoire(joueur: int, plateau: list[list[int]]) -> int:
    """donne des points en fonction du territoire acquis par le joueur (le centre vaut plus de points)"""
    points = 0
    for i in range(20):
        for j in range(20):
            if plateau[i][j] == joueur:
                if (9 <= i <= 10) and (9 <= j <= 10):
                    points += 3
                elif (7 <= i <= 12) and (7 <= j <= 12):
                    points += 2
                else:
                    points += 1
    return points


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
    joueur: int, id_piece: int, plateau: list[list[int]], premier_coup: bool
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
    joueur: int, id_piece: int, plateau: list[list[int]], premier_coup: bool
):
    endroits_placables = possibiltes_placement(joueur, id_piece, plateau, premier_coup)
    lst_coord = []
    for e in endroits_placables:
        if e[0] not in lst_coord:
            lst_coord.append(e[0])
    return len(lst_coord)


if __name__ == "__main__":
    """tests"""
    plateau = creer_plateau_vide()
    placer_piece(plateau, 14, 0, 0, 1, 1, 0, True)
    afficher_plateau_console(plateau)
    print(possibiltes_placement(1, 21, plateau, False))
    print(eval_poss_placements(1, 21, plateau, False))
