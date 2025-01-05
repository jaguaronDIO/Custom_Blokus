from pieces import *
def creer_plateau_vide() -> list[list[int]]:
    """
    Crée un plateau de jeu vide de 20x20 cases

    Returns:
    list[list[int]]: plateau de jeu vide
    """
    return [[0] * 20 for _ in range(20)]


def afficher_plateau_console(plateau: list[list[int]]) -> None:
    """
    Affiche le plateau de jeu dans la console

    Args:
    plateau (list[list[int]]): plateau de jeu

    Returns:
    None
    """
    for ligne in plateau:
        print(ligne)


def recuperer_piece(id_piece: int, orientation: int, symetrie: int) -> list[list[int]]:
    """
    Récupère la géométrie d'une pièce à partir de son identifiant et de son orientation

    Args:
    id_piece (int): identifiant de la pièce
    orientation (int): orientation de la pièce (0, 1, 2 ou 3)
    Symetrie (int): symetrie de la pièce (0 ou 1)

    Returns:
    list[list[int]]: géométrie de la pièce transformée
    """
    piece = transformation_piece(id_piece, orientation, symetrie)
    if piece is None:
        raise ValueError("Id Pièce inconnue")
    return piece


def verifier_regle1(plateau: list[list[int]], x: int, y: int, joueur: int) -> bool:
    """
    Vérifie la règle : la pièce ne doit pas toucher une pièce de même couleur par un côté.

    Args:
    plateau (list[list[int]]): plateau de jeu
    x (int): abscisse de la case à vérifier
    y (int): ordonnée de la case à vérifier
    joueur (int): numéro du joueur

    Returns:
    bool: True si la pièce ne touche pas une pièce de même couleur par un côté, False sinon
    """

    L_pos_verif = [
        (x - 1, y),
        (x + 1, y),
        (x, y - 1),
        (x, y + 1),
    ]  # liste des 4 positions à vérifier (cases adjacentes)
    for pos in L_pos_verif:
        i, j = pos
        if (
            i >= 0 and i < 20 and j >= 0 and j < 20
        ):  # vérifier que la position est dans le plateau
            if (
                plateau[j][i] == joueur
            ):  # la pièce est collée à une pièce de même couleur : interdit
                return False
    return True


def verifier_regle2(
    plateau: list[list[int]],
    x: int,
    y: int,
    joueur: int,
    premier_coup=False,
) -> bool:
    """
    Vérifie la règle : la pièce doit être connectée à un coin d'une pièce de même couleur par un côté (sauf première pièce).

    Args:
    plateau (list[list[int]]): plateau de jeu
    x (int): abscisse de la case à vérifier
    y (int): ordonnée de la case à vérifier
    joueur (int): numéro du joueur
    premier_coup (bool): True si c'est le premier coup du joueur, False sinon

    Returns:
    bool: True si la pièce est connectée à un coin d'une pièce de même couleur, False sinon
    """

    if premier_coup:  # première pièce doit être placée sur un coin du plateau
        pos = (x, y)
        if (
            pos == (0, 0) or pos == (0, 19) or pos == (19, 0) or pos == (19, 19)
        ):  # les 4 coins du plateau
            return True
        return False
    L_pos_verif = [
        (x - 1, y - 1),
        (x - 1, y + 1),
        (x + 1, y - 1),
        (x + 1, y + 1),
    ]  # liste des 4 positions à vérifier (coins)
    for pos in L_pos_verif:
        i, j = pos
        if i >= 0 and i < 20 and j >= 0 and j < 20:
            if plateau[j][i] == joueur:
                return True
    return False  # aucun coin détecté : interdit




def valider_placement(plateau: list[list[int]], joueur: int, noir:bool) -> list[list[int]]:
    """
    Valide le placement temporaire d'une pièce sur le plateau (remplace les 5 par le numéro du joueur)
    Aucune vérfication n'est effectuée

    Args:
    plateau (list[list[int]]): plateau de jeu
    joueur (int): numéro du joueur
    noir (bool): si la pièce est en noir ou non (pour la preview)

    Returns:
    list[list[int]]: plateau de jeu avec la pièce validée
    """
    for i in range(20):
        for j in range(20):
            if plateau[i][j] == 5:
                if not (noir):
                    plateau[i][j] = joueur  # placement final la pièce
                else:
                    plateau[i][j] = -1 # pour la preview quand la pièce passe en noir
    return plateau


def restaurer_plateau(plateau: list[list[int]]) -> list[list[int]]:
    """
    Enlève le placement temporaire de la pièce (remplacement des 5 par des 0)

    Args:
    plateau (list[list[int]]): plateau de jeu

    Returns:
    list[list[int]]: plateau de jeu sans le placement temporaire
    """
    for i in range(20):
        for j in range(20):
            if plateau[i][j] == 5:
                plateau[i][j] = 0  # placement final la pièce
    return plateau


def placer_piece(
    plateau: list[list[int]],
    id_piece: int,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    symetrie=0,
    premier_coup=False,
    preview=False,
) -> bool:
    """
    Place une pièce sur le plateau de jeu à partir du point d'ancrage (x,y) correspondant à la case en haut à gauche de la pièce (peut être vide)
    
    Args:
    plateau (list[list[int]]): plateau de jeu
    id_piece (int): identifiant de la pièce
    x (int): abscisse du point d'ancrage
    y (int): ordonnée du point d'ancrage
    joueur (int): numéro du joueur
    orientation (int): orientation de la pièce (0, 1, 2 ou 3)
    symetrie (int): symétrie de la pièce (0 ou 1)
    premier_coup (bool): True si c'est le premier coup du joueur, False sinon
    preview (bool): True si c'est une prévisualisation, False sinon

    Returns:
    bool: True si la pièce a pu être placée, False sinon
    """
    piece = recuperer_piece(id_piece, orientation, symetrie)  # récupérer la géométrie de la pièce
    L_cases = []  # liste des cases recouvertes par la pièce (x, y)
    noir = False # met la pièce en noir ou non pour la preview uniquement
    if preview: # si preview on ne tiens pas en compte les règles
        coin_valide = True
    else:
        coin_valide = False  # variable vérifiant si la pièce est connectée à un coin d'une pièce de même couleur
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                if y + i > 19 or x + j > 19:  # en dehors du plateau
                    plateau = restaurer_plateau(plateau)
                    return False, []
                if preview:
                    if plateau[y + i][x + j] != 0:
                        noir = True
                    plateau[y + i][
                        x + j
                    ] = 5  # placer la pièce sur le plateau en attente de validation
                    L_cases.append((x + j, y + i))
                else:
                    if plateau[y + i][x + j] == 0 and verifier_regle1(plateau, x + j, y + i, joueur):  # case non occupée et vérifie la regle de ne pas coller une pièce à une autre de sa couleur
                        if (not coin_valide):  #  si au moins un coin est connecté à la pièce, on ne vérifie pas les autres
                            coin_valide = verifier_regle2(plateau, x + j, y + i, joueur, premier_coup)
                        plateau[y + i][x + j] = 5  # placer la pièce sur le plateau en attente de validation
                        L_cases.append((x + j, y + i))
                    else:
                        plateau = restaurer_plateau(plateau)
                        return False, []
    # La pièce est placée temporaiement sur le plateau
    # si elle est connectée à un coin d'une pièce de même couleur, on valide son placement
    if coin_valide:
        plateau = valider_placement(plateau, joueur, noir)
        return True, L_cases
    else:
        plateau = restaurer_plateau(plateau)
        return False, []
