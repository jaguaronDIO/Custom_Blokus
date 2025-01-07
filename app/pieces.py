# pièces du jeu blokus
import numpy

def creer_pieces() -> dict[str, dict[int, list[list[int]]]]:
    """
    Créé un dictionnaire des différentes pièces du jeu blokus

    Returns:
    dict[str, dict[int, list[list[int]]]]: dictionnaire des pièces du jeu blokus, clé = identifiant de la pièce (voir discord)
    """
    Dpieces = {}

    P1 = [[1]]
    Dpieces[1] = P1

    P2 = [[1, 1]]
    Dpieces[2] = P2

    P3 = [[1, 1],
          [0, 1]]
    Dpieces[3] = P3

    P4 = [[1, 1, 1]]
    Dpieces[4] = P4

    P5 = [[1, 1],
          [1, 1]]
    Dpieces[5] = P5

    P6 = [[1, 1, 1],
          [0, 1, 0]]
    Dpieces[6] = P6

    P7 = [[1, 1, 1, 1]]
    Dpieces[7] = P7

    P8 = [[1, 1, 1],
          [0, 0, 1]]
    Dpieces[8] = P8

    P9 = [[1, 1, 0],
          [0, 1, 1]]
    Dpieces[9] = P9

    P10 = [[1, 1, 1, 1],
           [0, 0, 0, 1]]
    Dpieces[10] = P10

    P11 = [[1, 1, 1],
           [0, 1, 0],
           [0, 1, 0]]
    Dpieces[11] = P11

    P12 = [[1, 0, 0],
           [1, 0, 0],
           [1, 1, 1]]
    Dpieces[12] = P12

    P13 = [[1, 1, 0, 0],
           [0, 1, 1, 1]]
    Dpieces[13] = P13

    P14 = [[1, 1, 0],
           [0, 1, 0],
           [0, 1, 1]]
    Dpieces[14] = P14

    P15 = [[1, 1, 1, 1, 1]]
    Dpieces[15] = P15

    P16 = [[1, 1, 1],
           [1, 1, 0]]
    Dpieces[16] = P16

    P17 = [[1, 0, 0],
           [1, 1, 0],
           [0, 1, 1]]
    Dpieces[17] = P17

    P18 = [[1, 1],
           [1, 0],
           [1, 1]]
    Dpieces[18] = P18

    P19 = [[1, 1, 0],
           [0, 1, 1],
           [0, 1, 0]]
    Dpieces[19] = P19

    P20 = [[0, 1, 0],
           [1, 1, 1],
           [0, 1, 0]]
    Dpieces[20] = P20

    P21 = [[1, 0],
           [1, 1],
           [1, 0],
           [1, 0]]
    Dpieces[21] = P21

    return Dpieces

Dpieces = creer_pieces()

def transformation_piece(id_piece:int, rotation:int, symetrie:int) -> list[list[int]]:
    """Renvoie la rotation de la pièce / sa symetrie axiale
    n = nord (0°) = indice 0, e = est (90°) = indice 1, s = sud (180°) = indice 2, o = ouest (270°) = indice 3
    
    Args:
       id_piece (int): identifiant de la pièce
       rotation (int): rotation de la pièce (0, 1, 2 ou 3)
       symetrie (int): symétrie axiale verticale (0 ou 1)

       Returns:
       list[list[int]]: pièce transformée

    """
    global Dpieces
    if id_piece not in Dpieces:
        return None
    piece = Dpieces[id_piece][:]
    # pièce orientée vers le nord (par défaut)
    if rotation == 1:  # est
       piece = numpy.rot90(piece, k=-1)
    elif rotation == 2:  # sud
       piece = numpy.rot90(piece, k=2)
    elif rotation == 3:  # ouest
       piece = numpy.rot90(piece, k=1)

    # symétrie axiale verticale
    if symetrie == 1:
       piece = numpy.fliplr(piece)

    return piece

