# pièces du jeu blokus


def creer_pieces() -> dict[str, dict[int, list[list[int]]]]:
    """
    Créé un dictionnaire des différentes pièces du jeu blokus
    """
    Dpieces = {}

    DP1 = {}
    P1 = [[1]]
    DP1[0] = P1
    Dpieces[1] = DP1

    DP2 = {}
    P2 = [[1, 1]]
    DP2[0] = P2
    Dpieces[2] = DP2

    DP3 = {}
    P3 = [[1, 1],
          [0, 1]]
    DP3[0] = P3
    Dpieces[3] = DP3

    DP4 = {}
    P4 = [[1, 1, 1]]
    DP4[0] = P4
    Dpieces[4] = DP4

    DP5 = {}
    P5 = [[1, 1],
          [1, 1]]
    DP5[0] = P5
    Dpieces[5] = DP5

    DP6 = {}
    P6 = [[0, 1, 0],
          [1, 1, 1]]
    DP6[0] = P6
    Dpieces[6] = DP6

    DP7 = {}
    P7 = [[1, 1, 1, 1]]
    DP7[0] = P7
    Dpieces[7] = DP7

    DP8 = {}
    P8 = [[0, 0, 1],
          [1, 1, 1]]
    DP8[0] = P8
    Dpieces[8] = DP8

    DP9 = {}
    P9 = [[0, 1, 1],
          [1, 1, 0]]
    DP9[0] = P9
    Dpieces[9] = DP9

    D10 = {}
    P10 = [[1, 0, 0, 0],
           [1, 1, 1, 1]]
    D10[0] = P10
    Dpieces[10] = D10

    DP11 = {}
    P11 = [[0, 1, 0],
           [0, 1, 0],
           [1, 1, 1]]
    DP11[0] = P11
    Dpieces[11] = DP11

    DP12 = {}
    P12 = [[1, 0, 0],
           [1, 0, 0],
           [1, 1, 1]]
    DP12[0] = P12
    Dpieces[12] = DP12

    DP13 = {}
    P13 = [[0, 1, 1, 1],
           [1, 1, 0, 0]]
    DP13[0] = P13
    Dpieces[13] = DP13

    DP14 = {}
    P14 = [[0, 0, 1],
           [1, 1, 1],
           [1, 0, 0]]
    DP14[0] = P14
    Dpieces[14] = DP14

    DP15 = {}
    P15 = [[1, 1, 1, 1, 1]]
    DP15[0] = P15
    Dpieces[15] = DP15

    DP16 = {}
    P16 = [[0, 1, 1],
           [1, 1, 1]]
    DP16[0] = P16
    Dpieces[16] = DP16

    DP17 = {}
    P17 = [[0, 1, 1],
           [1, 1, 0],
           [1, 0, 0]]
    DP17[0] = P17
    Dpieces[17] = DP17

    DP18 = {}
    P18 = [[1, 1],
           [1, 0],
           [1, 1]]
    DP18[0] = P18
    Dpieces[18] = DP18

    DP19 = {}
    P19 = [[0, 1, 1],
           [1, 1, 0],
           [0, 1, 0]]
    DP19[0] = P19
    Dpieces[19] = DP19

    DP20 = {}
    P20 = [[0, 1, 0],
           [1, 1, 1],
           [0, 1, 0]]
    DP20[0] = P20
    Dpieces[20] = DP20

    DP21 = {}
    P21 = [[0, 1, 0, 0],
           [1, 1, 1, 1]]
    DP21[0] = P21
    Dpieces[21] = DP21

    return Dpieces


def rotation_piece():
    """n = nord (0°) = indice 0, e = est (90°) = indice 1, s = sud (180°) = indice 2, o = ouest (270°) = indice 3"""
    pass

def miroir_piece():
    pass