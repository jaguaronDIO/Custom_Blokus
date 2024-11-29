import time
from recuperation_bdd import *

def ajout_joueur_bdd(bdd, id_joueur:str, pseudo:str)->tuple[bool, str]:
    """Ajoute ci-possible un joueur à la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    c = bdd.cursor()
    c.execute("select pseudo from Joueurs;")
    for tpl in c.fetchall():
        if tpl[0] == pseudo:
            return False, "Pseudo indisponible"
    # le pseudo est disponible    
    try:
        c.execute("insert into Joueurs (id_joueur, pseudo, niveau) values (?, ?, ?);", (id_joueur, pseudo, 0))
        bdd.commit()
        return True, "Inscription réussie"
    except:
        return False, "Une erreur est survenue"

def creer_partie_bdd(bdd, id_partie:str)->tuple[bool, str]:
    """Créer ci-possible une partie à la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    date = time.strftime('%d-%m-%Y')
    c = bdd.cursor()
    c.execute("select id_partie from Parties;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            return False, "Cette partie existe déjà"
    # la partie peut être créée   
    try:
        c.execute("insert into Parties (id_partie, partie_finie, tour_joueur, date) values (?, ?, ?, ?);", (id_partie, 0, 1, date))
        bdd.commit()
        return True, "Partie créée"
    except:
        return False, "Une erreur est survenue"

def ajouter_joueur_partie(bdd, id_joueur:str, id_partie:str, couleur:int)->tuple[bool, str]:
    """Associe un joueur à une partie dans la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    c = bdd.cursor()
    if not verifier_existence_partie(bdd, id_partie):
        return False, "Cette partie n'existe pas"
    c.execute("select id_joueur, couleur from Joueurs_Partie where id_partie=(?);", (id_partie,))
    for tpl in c.fetchall():
        if tpl[0] == id_joueur:
            return False, "Vous êtes déjà dans cette partie"
        if tpl[1] == couleur:
            return False, "Cette couleur est déjà prise"
    # le joueur peut être ajouté à la partie
    try:
        c.execute("insert into Joueurs_Partie (id_joueur, id_partie, couleur) values (?, ?, ?);", (id_joueur, id_partie, couleur))
        bdd.commit()

        return True, "Vous avez rejoint la partie"
    except Exception as e:
        print(e)
        return False, "Une erreur est survenue"


def ajout_piece_plateau(bdd, id_partie:str, id_joueur:str, id_piece:str, sens:int, cases:list[tuple[int, int]])->tuple[bool, str]:
    """Ajoute à la table plateau les cases recouverte par la pièce"""
    if not verifier_existence_partie(bdd, id_partie):
        return False, "Id partie incorrect"
    if not verifier_existence_joueur_partie(bdd, id_partie, id_joueur):
        return False, "Id joueur incorrect"
    
    L_pieces_indispo = pieces_posees_joueur(bdd, id_partie, id_joueur)
    if id_piece in L_pieces_indispo:
        return False, "Cette pièce a déjà été posée"
    
    # la pièce peut être posée
    c = bdd.cursor()
    try:
        c.execute("UPDATE Pieces SET sens = ?, place = ? WHERE id_partie = ? AND id_piece = ? AND id_joueur = ?;", (sens, 1, id_partie, id_piece, id_joueur))
    except Exception as e:
        print(e)
        return False, e
    # mise à jour des cases du plateau
    for position in cases:
        x, y = position[0], position[1]
        try:
            c.execute("insert into Plateau (id_partie, id_piece, id_joueur, x, y) values (?, ?, ?, ?, ?);", (id_partie, id_piece, id_joueur, x, y))
        except:
            return False, "La pièce n'a pas pu être posée"
        
    # mise à jour de l'historique
    indice = num_tour_partie(bdd, id_partie) + 1
    try:
        c.execute("insert into Historique (id_partie, id_piece, id_joueur, indice) values (?, ?, ?, ?);", (id_partie, id_piece, id_joueur, indice))
        bdd.commit()
    except:
        return False, "Une erreur est survenue"
    
    return True, "La pièce a été posée"

def ajout_pieces_debut_partie(bdd, id_partie:str, id_joueur:list[str])->tuple[bool, str]:
    c = bdd.cursor()
    for id in id_joueur:
        for e in range(1,22):
            try:
                c.execute("insert into Pieces (id_partie, id_piece, id_joueur, sens, place) values (?, ?, ?, ?, ?);", (id_partie, e, id, -1, 0))

            except Exception as e:
                print(e)
                return False, e
    bdd.commit()

def update_tour(bdd, id_partie):
    c = bdd.cursor()
    tour = tour_actuel(bdd, id_partie)
    c.execute("UPDATE Parties SET tour_joueur = ? WHERE id_partie = ? ;", ((tour%4)+1, id_partie))
    bdd.commit()


