from recuperation_bdd import *

def annuler_dernier_coup(bdd, id_partie:str)->bool:
    """Annule le dernier coup joué dans une partie
    
    Args:
        bdd: connexion à la base de données
        id_partie: identifiant de la partie

    Returns:
        bool: True si le coup a été annulé, False sinon
        str: message d'erreur
    """
    # récupérer la pièce à annuler et le joueur
    ind = indice_dernier_coup(bdd, id_partie)
    if ind == 0:  # aune pièce n'a été posée
        return False, "Aucun coup à annuler"
    c = bdd.cursor()
    c.execute("select id_piece, id_joueur from Historique where id_partie=(?) and indice=(?);", (id_partie, ind))
    tpl = c.fetchone()
    id_piece, id_joueur = tpl
    id_piece = int(id_piece)

    # supprimer la pièce de l'historique
    c.execute("delete from Historique where id_partie=(?) and indice=(?);", (id_partie, ind))

    # supprimer la pièce du plateau
    c.execute("delete from Plateau where id_piece=(?) and id_partie=(?) and id_joueur=(?);", (id_piece, id_partie, id_joueur))

    # diminuer le tour du joueur
    tour_joueur = couleur_joueur(bdd, id_partie, id_joueur)
    c.execute("update Parties set tour_joueur=(?) where id_partie=(?);", (tour_joueur, id_partie))

    # piece non placée
    c.execute("update Pieces set place=(?) where id_piece=(?) and id_partie=(?) and id_joueur=(?);", (0, id_piece, id_partie, id_joueur))


    try:
        bdd.commit()
        return True, "Coup annulé"
    except:
        return False, "Une erreur est survenue"


def update_tour(bdd, id_partie:str, nouveau_tour:int)->None:
    """Met à jour le tour du joueur dans la base de données
    
    Args:
        bdd: connexion à la base de données
        id_partie: identifiant de la partie
        nouveau_tour: tour du joueur
    """
    c = bdd.cursor()
    c.execute("UPDATE Parties SET tour_joueur=(?) WHERE id_partie=(?);", (nouveau_tour, id_partie))
    bdd.commit()


def supprimer_partie_bdd(bdd, id_partie:str)->bool:
    """Supprime une partie de la base de données
    
    Args:
        bdd: connexion à la base de données
        id_partie: identifiant de la partie
    """
    c = bdd.cursor()
    try:
        c.execute("DELETE FROM Parties WHERE id_partie=(?);", (id_partie,))
        c.execute("DELETE FROM Joueurs_Partie WHERE id_partie=(?);", (id_partie,))
        c.execute("DELETE FROM Plateau WHERE id_partie=(?);", (id_partie,))
        c.execute("DELETE FROM Pieces WHERE id_partie=(?);", (id_partie,))
        c.execute("DELETE FROM Historique WHERE id_partie=(?);", (id_partie,))
        bdd.commit()
        return True
    except:
        return False

def joueur_arrete_jouer(bdd, id_partie:str, id_joueur:str)->None:
    """Indique qu'un joueur ne joue plus dans une partie
    
    Args:
        bdd: connexion à la base de données
        id_partie: identifiant de la partie
        id_joueur: identifiant du joueur
    """
    c = bdd.cursor()
    c.execute("UPDATE Joueurs_Partie SET playing=0 WHERE id_partie=(?) AND id_joueur=(?);", (id_partie, id_joueur))
    bdd.commit()

def fin_partie_bdd(bdd, id_partie:str)->None:
    '''Indique qu'une partie est finie
    
    Args:
        bdd: connexion à la base de données
        id_partie: identifiant de la partie
    '''
    c = bdd.cursor()
    c.execute("UPDATE Parties SET partie_finie=1 WHERE id_partie=(?);", (id_partie,))
    bdd.commit()


def ajout_niveau(bdd, id_joueur:str, niveau:int)->None:
    '''Ajoute des niveaux à un joueur
    
    Args:
        bdd: connexion à la base de données
        id_joueur: identifiant du joueur
        niveau: nombre de niveaux à ajouter
    '''
    c = bdd.cursor()
    niveau_actuel = recuperer_niveau(bdd, id_joueur)
    c.execute("UPDATE Joueurs SET niveau=(?) WHERE id_joueur=(?);", (niveau + niveau_actuel, id_joueur))
    bdd.commit()

def modifier_mdp(bdd, id_joueur:str, mdp:str)->None:
    '''Modifie le mot de passe d'un joueur
    
    Args:
        bdd: connexion à la base de données
        id_joueur: identifiant du joueur
        mdp: nouveau mot de passe
    '''
    c = bdd.cursor()
    c.execute("UPDATE Connexion SET mot_de_passe=(?) WHERE id_joueur=(?);", (mdp, id_joueur))
    bdd.commit()

def modifier_couleur_favorite(bdd, id_joueur:str, couleur_favorite:int)->None:
    '''Modifie la couleur favorite d'un joueur
    
    Args:
        bdd: connexion à la base de données
        id_joueur: identifiant du joueur
        couleur_favorite: nouvelle couleur favorite
    '''
    c = bdd.cursor()
    c.execute("UPDATE Connexion SET couleur_favorite=(?) WHERE id_joueur=(?);", (couleur_favorite, id_joueur))
    bdd.commit()
