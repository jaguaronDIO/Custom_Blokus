from plateau import *

def test_plateau():
    plateau = creer_plateau_vide()
    # placement de la première pièce
    t1 = placer_piece(plateau, 'P10', 0, 0, 1, 0, True)
    
    assert t1 == True, "La pièce aurait dû être placée"
    # placement de la deuxième pièce en ne respectant pas la règle 1
    t2 = placer_piece(plateau, 'P5', 4, 0, 1, 2, False)
    assert t2 == False, "La pièce n'aurait pas dû être placée (règle 1)"
    # placement de la deuxième pièce en respectant la règle 1 et 2
    t3 = placer_piece(plateau, 'P5', 4, 2, 1, 2, False)
    assert t3 == True, 'La pièce aurait pas dû être placée'
    # placement de la troisième pièce en ne respectant pas la règle 2
    t3 = placer_piece(plateau, 'P20', 10, 10, 1, 0, False)
    assert t3 == False, "La pièce n'aurait pas dû être placée (règle 2)"

    afficher_plateau_console(plateau)



if __name__ == '__main__':
    print("1) Test de plateau.py")
    test_plateau()
    print("Fin des tests")