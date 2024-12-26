import time
from recuperation_bdd import *

def ajout_joueur_bdd(bdd, id_joueur:str, pseudo:str, bot=0)->tuple[bool, str]:
    """Ajoute ci-possible un joueur à la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    c = bdd.cursor()
    c.execute("select pseudo from Joueurs;")
    for tpl in c.fetchall():
        if tpl[0] == pseudo:
            return False, "Pseudo indisponible"
    # le pseudo est disponible    
    try:
        c.execute("insert into Joueurs (id_joueur, pseudo, niveau, bot) values (?, ?, ?, ?);", (id_joueur, pseudo, 0, bot))
        bdd.commit()
        return True, "Inscription réussie"
    except:
        return False, "Une erreur est survenue"
    
def ajout_connexion_bdd(bdd, id_joueur:str, mot_de_passe:str, couleur_favorite=1)->tuple[bool, str]:
    """Ajoute ci-possible un joueur ses paramètres de connexion à la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    c = bdd.cursor()
    c.execute("select id_joueur from Connexion;")
    for tpl in c.fetchall():
        if tpl[0] == id_joueur:
            return False, "Paramètres de connexion déjà enregistrés"   
    try:
        date_inscription = time.strftime('%d-%m-%Y')
        c.execute("insert into Connexion (id_joueur, mot_de_passe, date_inscription, couleur_favorite) values (?, ?, ?, ?);", (id_joueur, mot_de_passe, date_inscription, couleur_favorite))
        bdd.commit()
        return True, "Ajout des paramètre de connexion : ok"
    except:
        return False, "Une erreur est survenue"

def ajout_connexion_bdd(bdd, id_joueur:str, mot_de_passe:str, couleur_favorite, pseudo:str)->tuple[bool, str]:
    """Ajoute ci-possible un joueur ses paramètres de connexion à la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    c = bdd.cursor()
    c.execute("select id_joueur from Connexion;")
    for tpl in c.fetchall():
        if tpl[0] == id_joueur:
            return False, "Paramètres de connexion déjà enregistrés"   
    try:
        date_inscription = time.strftime('%d-%m-%Y')
        c.execute("insert into Connexion (id_joueur, mot_de_passe, date_inscription, couleur_favorite, pseudo) values (?, ?, ?, ?, ?);", (id_joueur, mot_de_passe, date_inscription, couleur_favorite, pseudo))
        bdd.commit()
        return True, "Ajout des paramètre de connexion : ok"
    except:
        return False, "Une erreur est survenue"


def creer_partie_bdd(bdd, id_partie:str, createur:str, difficulte=0, online=0)->tuple[bool, str]:
    """Créer ci-possible une partie à la base de données.
    Renvoie un booléen selon la réussite et un message associé"""
    date = time.strftime("%Y-%m-%d %H:%M:%S")
    c = bdd.cursor()
    c.execute("select id_partie from Parties;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            return False, "Cette partie existe déjà"
    # la partie peut être créée   
    try:
        c.execute("insert into Parties (id_partie, partie_finie, tour_joueur, date, difficulte, online, createur) values (?, ?, ?, ?, ?, ?, ?);", (id_partie, 0, 1, date, difficulte, online, createur))
        bdd.commit()
        return True, "Partie créée"
    except Exception as e:
        return False, e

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
        c.execute("insert into Joueurs_Partie (id_joueur, id_partie, couleur, playing) values (?, ?, ?, ?);", (id_joueur, id_partie, couleur, 1))
        bdd.commit()

        return True, "Vous avez rejoint la partie"
    except:
        return False, "Une erreur est survenue"

def ajout_piece_plateau(bdd, id_partie:str, id_joueur:str, id_piece:str, orientation:int, symetrie:int, cases:list[tuple[int, int]])->tuple[bool, str]:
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
        c.execute("update Pieces set place=1, orientation=?, symetrie=? where id_piece=(?) and id_partie=(?) and id_joueur=(?);", (orientation, symetrie, id_piece, id_partie, id_joueur))
    except:
        return False, "Une erreur est survenue"
    # mise à jour des cases du plateau
    for position in cases:
        x, y = position[0], position[1]
        try:
            c.execute("insert into Plateau (id_partie, id_piece, id_joueur, x, y) values (?, ?, ?, ?, ?);", (id_partie, id_piece, id_joueur, x, y))
        except:
            return False, "La pièce n'a pas pu être posée"
        
    # mise à jour de l'historique
    indice = indice_dernier_coup(bdd, id_partie) + 1
    try:
        c.execute("insert into Historique (id_partie, id_piece, id_joueur, indice) values (?, ?, ?, ?);", (id_partie, id_piece, id_joueur, indice))
        bdd.commit()
    except:
        return False, "Une erreur est survenue"
    
    return True, "La pièce a été posée"

def initialisation_pieces_joueur(bdd, id_partie:str, id_joueur:str)->bool:
    """Initalise les pièces d'un joueur (place=0)"""
    c = bdd.cursor()
    for i in range(1, 22):
        try:
            c.execute("insert into Pieces (id_partie, id_piece, id_joueur, orientation, symetrie, place) values (?, ?, ?, NULL, NULL, 0);", (id_partie, i, id_joueur))
        except:
            return False, "Les pièces ont déjà été initialisées"
    try:
        bdd.commit()
        return True, "Les pièces ont été initialisées"
    except:
        return False, "Une erreur est survenue"
