from Plateau import *

def test_plateau():
    plateau = creer_plateau_vide()
    t1 = placer_piece(plateau, 'P4', 0, 0, 1, 'n', True)
    assert t1 == True, "La pièce aurait dû être placée"


if __name__ == '__main__':
    test_plateau()
    print("Fin des tests")