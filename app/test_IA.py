from IA import *
from pytest import *


def test_possibilte_placement():
    plateau = array([[1 for _ in range(20)] for _ in range(20)])
    joueur = 1
    L_pieces_restantes = [[i for i in range(1, 22)] for _ in range(4)]
    id_piece = 1
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau) == []
    assert possibilites_placement_piece(joueur, id_piece, plateau) == []
    
    plateau = array([[0 for _ in range(20)] for _ in range(20)])
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau, True) != []
    assert possibilites_placement_piece(joueur, id_piece, plateau, True) != []
    
    plateau[0][0] = 1
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau) != []
    assert possibilites_placement_piece(joueur, id_piece, plateau) != []
    