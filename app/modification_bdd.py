from recuperation_bdd import *

def annuler_dernier_coup(bdd, id_partie:str)->bool:
    """Annule le dernier coup joué dans une partie"""
    # récupérer la pièce à annuler et le joueur
    ind = indice_dernier_coup(bdd, id_partie)
    if ind == 0:  # aune pièce n'a été posée
        return False
    c = bdd.cursor()
    c.execute("select id_piece, id_joueur from Historique where id_partie=(?) and indice=(?);", (id_partie, ind))
    id_piece = c.fetchone()[0]
    id_joueur = c.fetchone()[1]

    # supprimer la pièce de l'historique
    c.execute("delete from Historique where id_partie=(?) and indice=(?);", (id_partie, ind))

    # supprimer la pièce du plateau
    c.execute("delete from Plateau where id_piece=(?) and id_partie=(?) and id_joueur=(?);", (id_piece, id_partie, id_joueur))

    # diminuer le tour du joueur
    c.execute("update Partie set tour=(?) where id_partie=(?);", (id_joueur, id_partie))

    # piece non placée
    c.execute("update Piece set placee=(?) where id_piece=(?) and id_partie=(?) and id_joueur=(?);", (0, id_piece, id_partie, id_joueur))


    try:
        bdd.commit()
    except:
        return False
