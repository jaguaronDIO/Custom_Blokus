# pièces du jeu blokus

def creer_pieces()->dict[str, list[list[int]]]:
       """
       Créé un dictionnaire des différentes pièces du jeu blokus et les possibilités d'orientation
       n = nord (0°), e = est (90°), s = sud (180°), o = ouest (270°)
       """
       Dpieces = {} 

       P1n = [[1]]
       P1e = P1n
       P1s = P1n
       P1o = P1n
       Dpieces['P1n'] = P1n
       Dpieces['P1e'] = P1e
       Dpieces['P1s'] = P1s
       Dpieces['P1o'] = P1o

       P2n = [[1,1]]
       P2e = [[1],
              [1]]
       P2s = P2n
       P2o = P2e
       Dpieces['P2n'] = P2n
       Dpieces['P2e'] = P2e
       Dpieces['P2s'] = P2s
       Dpieces['P2o'] = P2o
       
       P3n = [[1,1],
              [0,1]]
       P3e = [[0,1],
              [1,1]]
       P3s = [[1,0],
              [1,1]]
       P3o = [[1,1],
              [1,0]]
       Dpieces['P3n'] = P3n
       Dpieces['P3e'] = P3e
       Dpieces['P3s'] = P3s
       Dpieces['P3o'] = P3o

       P4n = [[1, 1, 1]]
       P4e = [[1],
              [1],
              [1]]
       P4s = P4n
       P4o = P4e
       Dpieces['P4n'] = P4n
       Dpieces['P4e'] = P4e
       Dpieces['P4s'] = P4s
       Dpieces['P4o'] = P4o

       P5n = [[1, 1],
              [1, 1]]
       P5e = P5n
       P5s = P5n
       P5o = P5n
       Dpieces['P5n'] = P5n
       Dpieces['P5e'] = P5e
       Dpieces['P5s'] = P5s
       Dpieces['P5o'] = P5o

       P6n = [[0, 1, 0],
              [1, 1, 1]]
       P6e = [[1, 0],
              [1, 1],
              [1, 0]]
       P6s = [[1, 1, 1],
              [0, 1, 0]]
       P6o = [[0, 1],
              [1, 1],
              [0, 1]]
       Dpieces['P6n'] = P6n
       Dpieces['P6e'] = P6e
       Dpieces['P6s'] = P6s
       Dpieces['P6o'] = P6o

       P7n = [[1,1,1,1]]
       P7e = [[1],
              [1],
              [1],
              [1]]
       P7s = P7n
       P7o = P7e
       Dpieces['P7n'] = P7n
       Dpieces['P7e'] = P7e
       Dpieces['P7s'] = P7s
       Dpieces['P7o'] = P7o

       P8n = [[0,0,1],
              [1,1,1]]
       P8e = [[1,1],
              [0,1],
              [0,1]]
       P8s = [[1,1,1],
              [1,0,0]]
       P8o = [[1,0],
              [1,0],
              [1,1]]
       Dpieces['P8n'] = P8n
       Dpieces['P8e'] = P8e
       Dpieces['P8s'] = P8s
       Dpieces['P8o'] = P8o

       P9n = [[0,1,1],
              [1,1,0]]
       P9e = [[1,0],
              [1,1],
              [0,1]]
       P9s = [[0,1,1],
              [1,1,0]]
       P9o = [[1,0],
              [1,1],
              [0,1]]
       Dpieces['P9n'] = P9n
       Dpieces['P9e'] = P9e
       Dpieces['P9s'] = P9s
       Dpieces['P9o'] = P9o

       P10n = [[1,0,0,0],
              [1,1,1,1]]
       P10e = [[1,1],
              [1,0],
              [1,0],
              [1,0]]
       P10s = [[1,1,1,1],
              [0,0,0,1]]
       P10o = [[0,1],
              [0,1],
              [0,1],
              [1,1]]
       Dpieces['P10n'] = P10n
       Dpieces['P10e'] = P10e
       Dpieces['P10s'] = P10s
       Dpieces['P10o'] = P10o

       P11n = [[0,1,0],
              [0,1,0],
              [1,1,1]]
       P11e = [[1,1,1],
              [0,1,0],
              [0,1,0]]
       P11s = [[1,1,1],
              [0,1,0],
              [0,1,0]]
       P11o = [[0,1,0],
              [0,1,0],
              [1,1,1]]
       Dpieces['P11n'] = P11n
       Dpieces['P11e'] = P11e
       Dpieces['P11s'] = P11s
       Dpieces['P11o'] = P11o

       P12n = [[1,0,0],
              [1,0,0],
              [1,1,1]]
       P12e = [[1,1,1],
              [1,0,0],
              [1,0,0]]
       P12s = [[1,1,1],
              [0,0,1],
              [0,0,1]]
       P12o = [[0,0,1],
              [0,0,1],
              [1,1,1]]
       Dpieces['P12n'] = P12n
       Dpieces['P12e'] = P12e
       Dpieces['P12s'] = P12s
       Dpieces['P12o'] = P12o

       P13n = [[0,1,1,1],
              [1,1,0,0]]
       P13e = [[1,0],
              [1,0],
              [1,1],
              [1,0]]
       P13s = [[0,0,1,1],
              [1,1,1,0]]
       P13o = [[0,1],
              [1,1],
              [0,1],
              [0,1]]
       Dpieces['P13n'] = P13n
       Dpieces['P13e'] = P13e
       Dpieces['P13s'] = P13s
       Dpieces['P13o'] = P13o

       P14n = [[0,0,1],
              [1,1,1],
              [1,0,0]]
       P14e = [[1,1,0],
              [0,1,0],
              [0,1,1]]
       P14s = [[0,0,1],
              [1,1,1],
              [1,0,0]]
       P14o = [[1,1,0],
              [0,1,0],
              [0,1,1]]
       Dpieces['P14n'] = P14n
       Dpieces['P14e'] = P14e
       Dpieces['P14s'] = P14s
       Dpieces['P14o'] = P14o

       P15n = [[1,1,1,1,1]]
       P15e = [[1],
              [1],
              [1],
              [1],
              [1]]
       P15s = [[1,1,1,1,1]]
       P15o = [[1],
              [1],
              [1],
              [1],
              [1]]
       Dpieces['P15n'] = P15n
       Dpieces['P15e'] = P15e
       Dpieces['P15s'] = P15s
       Dpieces['P15o'] = P15o

       P16n = [[0,1,1],
              [1,1,1]]
       P16e = [[1,0],
              [1,1],
              [1,1]]
       P16s = [[1,1,1],
              [0,1,1]]
       P16o = [[1,1],
              [1,1],
              [0,1]]
       Dpieces['P16n'] = P16n
       Dpieces['P16e'] = P16e
       Dpieces['P16s'] = P16s
       Dpieces['P16o'] = P16o

       P17n = [[0,1,1],
              [1,1,0],
              [1,0,0]]
       P17e = [[1,1,1],
              [0,1,0],
              [0,1,0]]
       P17s = [[0,0,1],
              [0,1,1],
              [1,1,0]]
       P17o = [[0,1,0],
              [0,1,0],
              [1,1,1]]
       Dpieces['P17n'] = P17n
       Dpieces['P17e'] = P17e
       Dpieces['P17s'] = P17s
       Dpieces['P17o'] = P17o

       P18n = [[1,1],
              [1,0],
              [1,1]]
       P18e = [[1,1,1],
              [0,1,0]]
       P18s = [[1,1],
              [0,1],
              [1,1]]
       P18o = [[0,1,0],
              [1,1,1]]
       Dpieces['P18n'] = P18n
       Dpieces['P18e'] = P18e
       Dpieces['P18s'] = P18s
       Dpieces['P18o'] = P18o

       P19n = [[0,1,1],
              [1,1,0],
              [0,1,0]]
       P19e = [[1,0,0],
              [1,1,1],
              [0,0,1]]
       P19s = [[0,1,0],
              [0,1,1],
              [1,1,0]]
       P19o = [[1,0,0],
              [1,1,1],
              [0,0,1]]
       Dpieces['P19n'] = P19n
       Dpieces['P19e'] = P19e
       Dpieces['P19s'] = P19s
       Dpieces['P19o'] = P19o

       P20n = [[0,1,0],
              [1,1,1],
              [0,1,0]]
       P20e = [[0,1,0],
              [1,1,1],
              [0,1,0]]
       P20s = [[0,1,0],
              [1,1,1],
              [0,1,0]]
       P20o = [[0,1,0],
              [1,1,1],
              [0,1,0]]
       Dpieces['P20n'] = P20n
       Dpieces['P20e'] = P20e
       Dpieces['P20s'] = P20s
       Dpieces['P20o'] = P20o

       P21n = [[0,1,0,0],
              [1,1,1,1]]
       P21e = [[1,1],
              [0,1],
              [0,1],
              [0,1]]
       P21s = [[1,1,1,1],
              [0,0,1,0]]
       P21o = [[1,0],
              [1,0],
              [1,0],
              [1,1]]
       Dpieces['P21n'] = P21n
       Dpieces['P21e'] = P21e
       Dpieces['P21s'] = P21s
       Dpieces['P21o'] = P21o

       return Dpieces
