from Plateau import *

def test_plateau():
    plateau = creer_plateau_vide()
    # placement de la première pièce
    t1 = placer_piece(plateau, 'P10', 0, 0, 1, 'n', True)
    
    assert t1 == True, "La pièce aurait dû être placée"
    # placement de la deuxième pièce en ne respectant pas la règle 1
    t2 = placer_piece(plateau, 'P5', 4, 0, 1, 's', False)
    assert t2 == False, "La pièce n'aurait pas dû être placée (règle 1)"
    # placement de la deuxième pièce en respectant la règle 1 et 2
    t3 = placer_piece(plateau, 'P5', 4, 2, 1, 's', False)
    assert t3 == True, 'La pièce aurait pas dû être placée'
    # placement de la troisième pièce en ne respectant pas la règle 2
    t3 = placer_piece(plateau, 'P20', 10, 10, 1, 'n', False)
    assert t3 == False, "La pièce n'aurait pas dû être placée (règle 2)"

    afficher_plateau_console(plateau)



if __name__ == '__main__':
    test_plateau()
    print("Fin des tests")