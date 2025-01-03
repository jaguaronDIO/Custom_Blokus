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
    
    plateau = array(creer_plateau_vide())
    plateau_IA = init_IA(plateau)
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau_IA, True) != []
    assert possibilites_placement_piece(joueur, id_piece, plateau_IA, True) != []
    
    plateau[0][0] = 1
    plateau_IA = init_IA(plateau)
    
    assert possibilites_placement_joueur(joueur, L_pieces_restantes, plateau_IA) != []
    assert possibilites_placement_piece(joueur, id_piece, plateau_IA) != []

def test_Appel_IA():
    plateau = array(creer_plateau_vide())
    L_pieces_restantes = [[i for i in range(1, 22)] for _ in range(4)]
    premier_coup = True 
    joueurs_passent = [False for _ in range(4)]
    
    joueur = 1
    difficulte = joueur
    (id_piece, x, y, orientation, symetrie), passe = Appel_IA(plateau, L_pieces_restantes, joueur, premier_coup, difficulte)
    placer_piece(plateau, id_piece, x, y, joueur, orientation, symetrie, premier_coup)
    joueurs_passent[joueur-1] = passe
    L_pieces_restantes[joueur-1].remove(id_piece)
    joueur = 2
    (id_piece, x, y, orientation, symetrie), passe = Appel_IA(plateau, L_pieces_restantes, joueur, premier_coup, difficulte)
    placer_piece(plateau, id_piece, x, y, joueur, orientation, symetrie, premier_coup)
    joueurs_passent[joueur-1] = passe
    L_pieces_restantes[joueur-1].remove(id_piece)
    joueur = 3
    (id_piece, x, y, orientation, symetrie), passe = Appel_IA(plateau, L_pieces_restantes, joueur, premier_coup, difficulte)
    placer_piece(plateau, id_piece, x, y, joueur, orientation, symetrie, premier_coup)
    joueurs_passent[joueur-1] = passe
    L_pieces_restantes[joueur-1].remove(id_piece)
    joueur = 4
    (id_piece, x, y, orientation, symetrie), passe = Appel_IA(plateau, L_pieces_restantes, joueur, premier_coup, difficulte)
    placer_piece(plateau, id_piece, x, y, joueur, orientation, symetrie, premier_coup)
    joueurs_passent[joueur-1] = passe
    L_pieces_restantes[joueur-1].remove(id_piece)
    
    while not(joueurs_passent == [True for _ in range(4)]):
        if joueur == 4:
            joueur = 1
        else:
            joueur += 1
        difficulte = joueur
        if not joueurs_passent[joueur-1]:
            (id_piece, x, y, orientation, symetrie), passe = Appel_IA(plateau, L_pieces_restantes, joueur, premier_coup, difficulte)
            placer_piece(plateau, id_piece, x, y, joueur, orientation, symetrie, premier_coup)
            joueurs_passent[joueur-1] = passe
            L_pieces_restantes[joueur-1].remove(id_piece)
    
    assert possibilites_placement_joueur(1, L_pieces_restantes, plateau) == []
    assert possibilites_placement_joueur(2, L_pieces_restantes, plateau) == []
    assert possibilites_placement_joueur(3, L_pieces_restantes, plateau) == []
    assert possibilites_placement_joueur(4, L_pieces_restantes, plateau) == []