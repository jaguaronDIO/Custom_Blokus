from pieces import *

D_pieces = creer_pieces()


def creer_plateau_vide() -> list[list[int]]:
    """
    Crée un plateau de jeu vide de 20x20 cases
    """
    return [[0] * 20 for _ in range(20)]


def afficher_plateau_console(plateau: list[list[int]]) -> None:
    """
    Affiche le plateau de jeu dans la console
    """
    for ligne in plateau:
        print(ligne)


def recuperer_piece(id_piece: str, orientation: int) -> list[list[int]]:
    """
    Récupère la géométrie d'une pièce à partir de son identifiant et de son orientation
    """
    global D_pieces
    if not id_piece in D_pieces:
        return None
    return D_pieces[id_piece][orientation]


def verifier_regle1(plateau: list[list[int]], x: int, y: int, joueur: int) -> bool:
    return True


def verifier_regle2(
    plateau: list[list[int]], x: int, y: int, joueur: int, premier_coup=False
) -> bool:
    return True


def valider_placement(plateau: list[list[int]], joueur: int) -> list[list[int]]:
    """
    Valide le placement temporaire d'une pièce sur le plateau (remplace les 5 par le numéro du joueur)
    Aucune vérfication n'est effectuée
    """
    for i in range(20):
        for j in range(20):
            if plateau[i][j] == 5:
                plateau[i][j] = joueur  # placement final la pièce
    return plateau


def restaurer_plateau(plateau: list[list[int]]) -> list[list[int]]:
    """
    Enlève le placement temporaire de la pièce (remplacement des 5 par des 0)
    """
    for i in range(20):
        for j in range(20):
            if plateau[i][j] == 5:
                plateau[i][j] = 0  # placement final la pièce
    return plateau


def placer_piece(
    plateau: list[list[int]],
    id_piece: str,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    premier_coup=False,
) -> bool:
    """
    Place une pièce sur le plateau de jeu à partir du point d'ancrage (x,y) correspondant à la case en haut à gauche de la pièce (peut être vide)
    """
    piece = recuperer_piece(id_piece, orientation)  # récupérer la géométrie de la pièce
    if piece is None:
        raise ValueError("Id Pièce inconnue")

    L_cases = []  # liste des cases recouvertes par la pièce (x, y)
    coin_valide = False  # variable vérifiant si la pièce est connectée à un coin d'une pièce de même couleur
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                if x + i >= 20 or y + j >= 20:  # en dehors du plateau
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
    # La pièce est placée temporaiement sur le plateau
    # si elle est connectée à un coin d'une pièce de même couleur, on valide son placement
    if coin_valide:
        plateau = valider_placement(plateau, joueur)
        print(L_cases)
        return True
    else:
        plateau = restaurer_plateau(plateau)
        return False
