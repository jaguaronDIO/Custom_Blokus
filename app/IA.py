from plateau import *
from pieces import *
from jeu_local import *
from random import *
from numpy import *
from memoization import *

dic_poss_placement = {}


def creer_plateau_vide_IA() -> ndarray:
    """
    Crée un plateau de jeu vide de 20x20 cases
    """
    plateau = zeros((20, 20), dtype=int)
    plateau[0, 0] = -5
    plateau[0, 19] = -5
    plateau[19, 0] = -5
    plateau[19, 19] = -5
    return plateau


def prochains_emplacements_joueur(joueur, plateau):
    emplacements = where(plateau == -joueur)
    for i in range(len(emplacements[0])):
        x = emplacements[0][i]
        y = emplacements[1][i]
        if not (verifier_regle2(plateau, y, x, joueur)) or not (
            verifier_regle1(plateau, y, x, joueur)
        ):
            plateau[x, y] = 0


def prochains_emplacements_tous(plateau):
    emplacements = where(plateau == -5)
    for i in range(len(emplacements[0])):
        x = emplacements[0][i]
        y = emplacements[1][i]
        if (
            (x, y) != (0, 19)
            and (x, y) != (19, 19)
            and (x, y) != (19, 0)
            and (x, y) != (0, 0)
        ):
            if not (verifier_regle2(plateau, y, x, 1)) or not (
                verifier_regle1(plateau, y, x, 1)
            ):
                if not (verifier_regle2(plateau, y, x, 2)) or not (
                    verifier_regle1(plateau, y, x, 2)
                ):
                    if not (verifier_regle2(plateau, y, x, 3)) or not (
                        verifier_regle1(plateau, y, x, 3)
                    ):
                        if not (verifier_regle2(plateau, y, x, 4)) or not (
                            verifier_regle1(plateau, y, x, 4)
                        ):
                            plateau[x, y] = 0


def placer_piece_IA(
    plateau: list[list[int]],
    id_piece: int,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    symetrie=0,
) -> bool:
    """
    Place une pièce sur le plateau de jeu à partir du point d'ancrage (x,y) correspondant à la case en haut à gauche de la pièce (peut être vide)
    """
    piece = recuperer_piece(
        id_piece, orientation, symetrie
    )  # récupérer la géométrie de la pièce
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                plateau[y + i, x + j] = joueur  # placer la pièce
                L_pos_verif = [
                    (y + i - 1, x + j - 1),
                    (y + i - 1, x + j + 1),
                    (y + i + 1, x + j - 1),
                    (y + i + 1, x + j + 1),
                ]  # liste des 4 positions à vérifier (coins)
                for pos in L_pos_verif:
                    a, b = pos
                    if a >= 0 and a < 20 and b >= 0 and b < 20:
                        if plateau[a, b] == 0:
                            plateau[a, b] = -joueur
                        elif plateau[a, b] < 0 and plateau[a, b] != -joueur:
                            plateau[a, b] = -5
    prochains_emplacements_joueur(joueur, plateau)
    prochains_emplacements_tous(plateau)


def placable(
    plateau: list[list[int]],
    id_piece: int,
    x: int,
    y: int,
    joueur: int,
    orientation: int,
    symetrie=0,
    premier_coup=False,
) -> bool:
    """
    Place une pièce sur le plateau de jeu à partir du point d'ancrage (x,y) correspondant à la case en haut à gauche de la pièce (peut être vide)
    """
    piece = recuperer_piece(
        id_piece, orientation, symetrie
    )  # récupérer la géométrie de la pièce

    coin_valide = False  # variable vérifiant si la pièce est connectée à un coin d'une pièce de même couleur
    for i in range(len(piece)):
        for j in range(len(piece[i])):
            if piece[i][j] == 1:  # une case de la pièce est a placer sur le plateau
                if y + i > 19 or x + j > 19:  # en dehors du plateau
                    return False
                if plateau[y + i, x + j] <= 0 and verifier_regle1(
                    plateau, x + j, y + i, joueur
                ):  # case non occupée et vérifie la regle de ne pas coller une pièce à une autre de sa couleur
                    if (
                        not coin_valide
                    ):  #  si au moins un coin est connecté à la pièce, on ne vérifie pas les autres
                        coin_valide = verifier_regle2(
                            plateau, x + j, y + i, joueur, premier_coup
                        )
                else:
                    return False
    # La pièce est placée temporaiement sur le plateau
    # si elle est connectée à un coin d'une pièce de même couleur, on valide son placement
    return coin_valide


def possibiltes_placement(
    joueur: int, id_piece: int, plateau: list[list[int]], premier_coup=False
):
    if f"{joueur}, {id_piece}, {plateau}, {premier_coup}" in dic_poss_placement:
        return dic_poss_placement[f"{joueur}, {id_piece}, {plateau}, {premier_coup}"]
    endroits_placables = []
    endroits_a_tester_joueur = where(plateau == -joueur)
    endroits_a_tester_tous = where(plateau == -5)
    endroits_a_tester = (endroits_a_tester_joueur, endroits_a_tester_tous)
    for e in endroits_a_tester:
        for i in range(len(e[0])):
            x = e[0][i]
            y = e[1][i]
            # print(y, x, joueur)
            for orientation in range(4):
                for symetrie in range(2):
                    oui = placable(
                        plateau,
                        id_piece,
                        y,
                        x,
                        joueur,
                        orientation,
                        symetrie,
                        premier_coup,
                    )
                    if oui:
                        endroits_placables.append(((x, y), orientation, symetrie))

    dic_poss_placement[f"{joueur}, {id_piece}, {plateau}, {premier_coup}"] = (
        endroits_placables
    )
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


def ensemble_coups_possibles(plateau, L_pieces_restantes, joueur):
    ensemble_coups_tot = {}
    for id_piece in L_pieces_restantes:
        endroits_placables = possibiltes_placement(joueur, id_piece, plateau)
        ensemble_coups_tot[id_piece] = (
            endroits_placables.copy()
        )  # pour pouvoir jouer les coups après
    return ensemble_coups_tot


def eval_piece_situation(joueur, id_piece, plateau, premier_coup):
    endroits_placables = possibiltes_placement(joueur, id_piece, plateau, premier_coup)
    score = eval_poss_placements(endroits_placables)
    score += eval_grosseur_piece(id_piece)
    return score, endroits_placables


def eval_coup(joueur, plateau, x, y):
    score = eval_placement_centre(x, y)
    score += count_nonzero(plateau == -joueur)
    score += count_nonzero(plateau == -5)
    return score

@cached
def choix_coup(
    plateau, joueur, profondeur, premier_coup, L_pieces_restantes, profondeur_max
):
    """problèmes avec le premier coup s'en charger plus tard
    trop long pour l'instant à optimiser avec alpha beta"""
    if profondeur == profondeur_max:
        return (), 0
    coup_poss = ensemble_coups_possibles(
        plateau, L_pieces_restantes[joueur - 1], joueur
    )
    meill_coup = None
    val_meill_coup = -float("inf")

    for id_piece, coups_piece in coup_poss.items():
        val_piece = eval_piece_situation(joueur, id_piece, plateau, premier_coup)[0]
        L_pieces_restantes[joueur - 1].remove(id_piece)

        for coup in coups_piece:
            val_coup_act = val_piece
            (x, y), orientation, symetrie = coup
            plateau_copy = plateau.copy()
            placer_piece_IA(
                plateau_copy,
                id_piece,
                y,
                x,
                joueur,
                orientation,
                symetrie,
            )
            val_coup_act += eval_coup(joueur, plateau_copy, x, y)
            if joueur == 4:
                val_coup_act -= choix_coup(
                    plateau_copy,
                    1,
                    profondeur + 1,
                    premier_coup,
                    L_pieces_restantes,
                    profondeur_max,
                )[
                    1
                ]  # NOTE A MOI-MEME FAIRE ATTENTION AU PREMIER COUP
            else:
                val_coup_act -= choix_coup(
                    plateau_copy,
                    joueur + 1,
                    profondeur + 1,
                    premier_coup,
                    L_pieces_restantes,
                    profondeur_max,
                )[1]

            if val_coup_act > val_meill_coup:
                val_meill_coup = val_coup_act
                meill_coup = (id_piece, coup)

        L_pieces_restantes[joueur - 1].append(id_piece)
    return meill_coup, val_meill_coup


if __name__ == "__main__":
    """tests"""
    plateau = creer_plateau_vide_IA()
    id_piece = 21
    joueur = 1
    print(placable(plateau, id_piece, 0, 0, joueur, 1, 0, True))
    placer_piece_IA(plateau, id_piece, 0, 0, joueur, 1, 0)
    placer_piece_IA(plateau, 1, 0, 19, 2, 0, 0)
    placer_piece_IA(plateau, 1, 19, 0, 3, 0, 0)
    placer_piece_IA(plateau, 1, 19, 19, 4, 0, 0)
    print(plateau)
    # print(possibiltes_placement(1, 21, plateau, False))
    # print(eval_poss_placements(1, 21, plateau, False))
    print(placable(plateau, id_piece, 18, 1, 3, 1, 0))
    L_pieces_restantes = [[i for i in range(1, 22)] for p in range(4)]
    L_pieces_restantes[0].remove(id_piece)
    L_pieces_restantes[1].remove(1)
    L_pieces_restantes[2].remove(1)
    L_pieces_restantes[3].remove(1)
    profondeur_max = 4
    print(choix_coup(plateau, joueur, 1, False, L_pieces_restantes, profondeur_max))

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
