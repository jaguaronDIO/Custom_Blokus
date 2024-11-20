import time
from recuperation_bdd import verifier_existence_partie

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

def creer_partie_bdd(bdd, id_partie):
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
        c.execute("insert into Parties (id_partie, partie_finie, tour_joueur, date) values (?, ?, ?, ?);", (id_partie, 0, 0, date))
        bdd.commit()
        return True, "Partie créée"
    except:
        return False, "Une erreur est survenue"

def ajouter_joueur_partie(bdd, id_joueur, id_partie, couleur):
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
    except:
        return False, "Une erreur est survenue"
