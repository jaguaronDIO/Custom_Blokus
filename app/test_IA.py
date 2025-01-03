from IA import *
from pytest import *


def test_possibilte_placement():
    plateau = array([[1 for _ in range(20)] for _ in range(20)])
    joueur = 1
    L_pieces_restantes = [[i for i in range(1, 22)] for _ in range(4)]
    
    assert possibilites_placement_liste(joueur, L_pieces_restantes, plateau) == []