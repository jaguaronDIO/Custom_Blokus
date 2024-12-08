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


if __name__ == "__main__":
    """tests"""
    plateau = creer_plateau_vide()
    for j in range(20):
        plateau[9][j] = randint(0, 4)
    afficher_plateau_console(plateau)
    print(territoire(1, plateau))
