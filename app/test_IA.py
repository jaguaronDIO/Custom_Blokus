from IA import *
from pytest import *


def test_possibilte_placement():
    plateau = array([[1 for _ in range(20)] for _ in range(20)])
    plateau_IA = init_IA(plateau)
    joueur = 1
    L_pieces_restantes = [[i for i in range(1, 22)] for _ in range(4)]
    id_piece = 1
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau_IA) == []
    assert possibilites_placement_piece(joueur, id_piece, plateau_IA) == []
    
    plateau = array([[0 for _ in range(20)] for _ in range(20)])
    plateau_IA = init_IA(plateau)
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau_IA, True) != []
    assert possibilites_placement_piece(joueur, id_piece, plateau_IA, True) != []
    
    plateau[0][0] = 1
    plateau_IA = init_IA(plateau)
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau_IA) != []
    assert possibilites_placement_piece(joueur, id_piece, plateau_IA) != []
    