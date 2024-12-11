from plateau import *
from pieces import *
from jeu_local import *
from random import *

dic_poss_placement = {}


def valider_placement_IA(
    plateau: list[list[int]], joueur: int, profondeur
) -> list[list[int]]:
    """
    Valide le placement temporaire à la profondeur donnée (remplace les -2 par le bon chiffre)
    """
    for i in range(20):
        for j in range(20):
            if plateau[i][j] == -2:
                plateau[i][j] = joueur + 4 * profondeur  #
    return plateau


def restaurer_plateau_IA(plateau: list[list[int]], profondeur: int) -> list[list[int]]:
    """
    Enlève les placements temporaires de pièces à la profondeur profondeur
    """
    for i in range(20):
        for j in range(20):
            if (4 * profondeur + 1 <= plateau[i][j] <= 4 * profondeur + 5) or plateau[
                i
            ][j] == -2:
                plateau[i][j] = 0  # placement final la pièce
    return plateau


def verifier_regle1_IA(
    plateau: list[list[int]], x: int, y: int, joueur: int, profondeur
) -> bool:
    """
    Vérifie la règle : la pièce ne doit pas toucher une pièce de même couleur par un côté.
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
            if plateau[j][i] == joueur or plateau[j][i] == joueur + 4 * (
                profondeur - 1
            ):  # la pièce est collée à une pièce de même couleur : interdit
                return False
    return True


def verifier_regle2_IA(
    plateau: list[list[int]],
    x: int,
    y: int,
    joueur: int,
    profondeur,
    premier_coup=False,
) -> bool:
    """
    Vérifie la règle : la pièce doit être connectée à un coin d'une pièce de même couleur par un côté (sauf première pièce).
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
            if plateau[j][i] == joueur or plateau[j][i] == joueur + 4 * (
                profondeur - 1
            ):
                return True
    return False  # aucun coin détecté : interdit


def placable(
    id_piece: int,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    profondeur: int,
    symetrie=0,
    premier_coup=False,
    placer=False,
):
    """si placer = false vérifie si une pièce est plaçable sinon la pose temporairement avec la notation suivante :
    joueur rouge(1) = 1 modulo 4
    joueur vert(2) = 2 modulo 4
    joueur jaune(3) = 3 modulo 4
    joueur bleu(4) = 4 modulo 4"""
    global plateau
    plateau_copy = [ligne.copy() for ligne in plateau]

    coin_valide = False
    piece = recuperer_piece(
        id_piece, orientation, symetrie
    )  # récupérer la géométrie de la pièce
    L_cases = []  # liste des cases recouvertes par la pièce (x, y)
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                if y + i > 19 or x + j > 19:  # en dehors du plateau
                    return False
                if plateau_copy[y + i][x + j] == 0 and verifier_regle1_IA(
                    plateau_copy, x + j, y + i, joueur, profondeur
                ):  # case non occupée et vérifie la regle de ne pas coller une pièce à une autre de sa couleur
                    if (
                        not coin_valide
                    ):  #  si au moins un coin est connecté à la pièce, on ne vérifie pas les autres
                        coin_valide = verifier_regle2_IA(
                            plateau_copy, x + j, y + i, joueur, profondeur, premier_coup
                        )
                    plateau_copy[y + i][
                        x + j
                    ] = -2  # placer la pièce sur le plateau en attente de validation
                    L_cases.append((x + j, y + i))
                else:
                    return False
    if placer:
        valider_placement_IA(plateau_copy, joueur, profondeur)
        plateau = [ligne.copy() for ligne in plateau_copy]
    if coin_valide:
        return True
    else:
        return False


def possibiltes_placement(
    joueur: int, id_piece: int, plateau: list[list[int]], profondeur, premier_coup=False
):
    if (
        f"{joueur}, {id_piece}, {plateau}, {profondeur}, {premier_coup}"
        in dic_poss_placement
    ):
        return dic_poss_placement[
            f"{joueur}, {id_piece}, {plateau}, {profondeur}, {premier_coup}"
        ]
    endroits_placables = []
    for x in range(20):
        for y in range(20):
            if plateau[x][y] == 0:
                for orientation in range(4):
                    for symetrie in range(2):
                        oui = placable(
                            id_piece,
                            x,
                            y,
                            joueur,
                            orientation,
                            profondeur,
                            symetrie,
                            premier_coup,
                        )
                        if oui:
                            endroits_placables.append(((x, y), orientation, symetrie))
    dic_poss_placement[
        f"{joueur}, {id_piece}, {plateau}, {profondeur}, {premier_coup}"
    ] = endroits_placables
    return endroits_placables


def eval_poss_placements(endroits_placables: list[tuple[tuple, int, int]]):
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


def eval_ensemble_coups_possibles(plateau, L_pieces_restantes, joueur, profondeur):
    ensemble_coups_tot = {}
    score = 0
    for id_piece in L_pieces_restantes:
        endroits_placables = possibiltes_placement(
            joueur, id_piece, plateau, profondeur
        )
        ensemble_coups_tot[id_piece] = (
            endroits_placables.copy()
        )  # pour pouvoir jouer les coups après
        score -= eval_poss_placements(
            endroits_placables
        )  # pour pouvoir évaluer si il y a beaucoup de possibilités après un coup
    return score, ensemble_coups_tot


def eval_piece_situation(joueur, id_piece, plateau, profondeur, premier_coup):
    endroits_placables = possibiltes_placement(
        joueur, id_piece, plateau, profondeur, premier_coup
    )
    score = eval_poss_placements(endroits_placables)
    score += eval_grosseur_piece(id_piece)
    return score, endroits_placables


def eval_coup(joueur, plateau, x, y, profondeur, L_pieces_restantes):
    score = eval_placement_centre(x, y)
    score += eval_ensemble_coups_possibles(
        plateau, L_pieces_restantes, joueur, profondeur
    )[0]
    return score


def choix_coup(plateau, joueur, profondeur, premier_coup):
    coup_poss = eval_ensemble_coups_possibles(
        plateau, L_pieces_restantes, joueur, profondeur
    )[1]
    meill_coup = None
    val_meill_coup = -float("inf")

    for id_piece, coups_piece in coup_poss.items():
        val_piece = eval_piece_situation(
            joueur, id_piece, plateau, profondeur, premier_coup
        )[0]
        L_pieces_restantes.remove(id_piece)

        for coup in coups_piece:
            val_coup_act = val_piece
            (x, y), orientation, symetrie = coup
            plateau_copy = [lignes.copy() for lignes in plateau]
            placer_piece(
                plateau_copy,
                id_piece,
                x,
                y,
                joueur,
                orientation,
                symetrie,
                premier_coup,
            )
            val_coup_act += eval_coup(
                joueur, plateau_copy, x, y, profondeur + 1, L_pieces_restantes
            )

            if val_coup_act > val_meill_coup:
                val_meill_coup = val_coup_act
                meill_coup = (id_piece, coup)

        L_pieces_restantes.append(id_piece)
    return meill_coup


if __name__ == "__main__":
    """tests"""
    plateau = creer_plateau_vide()
    id_piece = 21
    joueur = 1
    placable( id_piece, 0, 0, joueur, 1, 1, 0, True, True)
    afficher_plateau_console(plateau)
    # print(possibiltes_placement(1, 21, plateau, False))
    # print(eval_poss_placements(1, 21, plateau, False))
    L_pieces_restantes = [i for i in range(1, 22)]
    L_pieces_restantes.remove(id_piece)
    # print(eval_ensemble_coups_possibles(plateau, L_pieces_restantes, joueur, 2))
    
    print(choix_coup(plateau, joueur, 2, False))

    # placable(plateau, 1, 1, 2, 4, 0, 2, 0, False, True)
    # afficher_plateau_console(plateau)
    # L_pieces_restantes.remove(1)
    # print(eval_ensemble_coups_possibles(plateau, L_pieces_restantes, 4, 3))

    # restaurer_plateau_IA(plateau, 2)
    # print("\n")
    # afficher_plateau_console(plateau)
    # restaurer_plateau_IA(plateau, 1)
    # print("\n")
    # afficher_plateau_console(plateau)
