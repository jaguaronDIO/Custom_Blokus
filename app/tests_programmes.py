from plateau import *
from modification_bdd import *
from ajout_bdd import *


"""def test_plateau():
    plateau = creer_plateau_vide()
    # placement de la première pièce
    t1 = placer_piece(plateau, 10, 0, 0, 1, 0, 0, True)

    assert t1 == True, "La pièce aurait dû être placée"
    # placement de la deuxième pièce en ne respectant pas la règle 1
    t2 = placer_piece(plateau, 5, 4, 0, 1, 2, 0, False)
    assert t2 == False, "La pièce n'aurait pas dû être placée (règle 1)"
    # placement de la deuxième pièce en respectant la règle 1 et 2
    t3 = placer_piece(plateau, 5, 4, 2, 1, 2, 0, False)
    assert t3 == True, "La pièce aurait pas dû être placée"
    # placement de la troisième pièce en ne respectant pas la règle 2
    t3 = placer_piece(plateau, 20, 10, 10, 1, 0, 0, False)
    assert t3 == False, "La pièce n'aurait pas dû être placée (règle 2)"

    afficher_plateau_console(plateau)"""


"""def test_ajout_bdd(bdd):
    bon, message = ajout_joueur_bdd(bdd, "1330dsve", "admin1")
    print(bon, message)
    bon, message = ajout_joueur_bdd(bdd, "aaa", "admin2")
    print(bon, message)
    bon, message = creer_partie_bdd(bdd, "1")
    print(bon, message)
    bon, message = ajouter_joueur_partie(bdd, "1330dsve", "1", 1, "admin1")
    print(bon, message)
    bon, message = ajouter_joueur_partie(bdd, "aaa", "1", 1, "admin2")
    print(bon, message)
    bon, message = ajouter_joueur_partie(bdd, "aaa", "1", 2, "admin2")
    print(bon, message)

    initialisation_pieces_joueur(bdd, "1", "1330dsve")
    initialisation_pieces_joueur(bdd, "1", "aaa")

    bon, message = ajout_piece_plateau(
        bdd, "1", "1330dsve", 10, 0, 0, [(0, 0), (0, 1), (1, 1), (2, 1), (3, 1)]
    )
    print(bon, message)
    bon, message = ajout_piece_plateau(
        bdd, "1", "1330dsve", 5, 2, 0, [(4, 2), (5, 2), (4, 3), (5, 3)]
    )
    print(bon, message)
    bon, message = ajout_piece_plateau(
        bdd, "1", "aaa", 5, 2, 0, [(6, 2), (7, 2), (6, 3), (7, 3)]
    )
    print(bon, message)
    bon, message = ajout_piece_plateau(
        bdd, "1", "aaa", 8, 2, 0, [(9, 9), (9, 8), (9, 7), (9, 6)]
    )
    print(bon, message)"""


"""def test_recuperation_bdd(bdd):
    plateau = reconstituer_plateau(bdd, "1")
    # afficher_plateau_console(plateau)
    plateau_2 = etat_plateau_jusque(bdd, "1", 2)
    # afficher_plateau_console(plateau_2)
    # print(pieces_restantes_joueur(bdd, "1", "aaa"))
    print(annuler_dernier_coup(bdd, "1"))"""


"""if __name__ == "__main__":
    print("1) Test de plateau.py")
    test_plateau()

    print("Fin des tests")"""
