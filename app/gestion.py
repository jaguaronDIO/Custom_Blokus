from flask import *
from recuperation_bdd import *
from bdd_connect import *

def traiter_donnees_liste_parties(mode:int)->list:
    """Renvoie les informations des parties d'un joueur.
    
    Args:
        mode: mode de jeu, local ou en ligne
    
    Returns:
        list: liste des informations des parties
    """
    bdd = get_db()
    id_joueur = session["id_joueur"]
    L_donnees = liste_parties_j(bdd, id_joueur, mode)
    L_infos_parties = []
    D_dif = {0:"Touriste", 1:"Facile", 2:"Moyen", 3:"Difficile"}
    D_etat = {0:"En cours", 1:"Terminée"}
    for i in range(len(L_donnees)):  # formatage des données
        id_partie, difficulte, etat, date = L_donnees[i]
        difficulte = D_dif[difficulte]
        etat = D_etat[etat]
        L_infos_parties.append((id_partie, difficulte, etat, date))
    return L_infos_parties

def calculer_points_partie_local():
    """Renvoie le nombre de points des 4 joueurs dans une partie.
    -1 points par cube des pièces restantes
    + 15 points si toutes les pièces ont été placées
    + 5 points si la pièce 1 a été placée en dernier
    
    Returns:
        list: liste des points des joueurs dans l'ordre
    """
    bdd = get_db()
    id_partie = session["id_partie"]
    id_j1 = id_joueur_from_couleur(bdd, id_partie, 1)
    id_j2 = id_joueur_from_couleur(bdd, id_partie, 2)
    id_j3 = id_joueur_from_couleur(bdd, id_partie, 3)
    id_j4 = id_joueur_from_couleur(bdd, id_partie, 4)

    point_j1 = calculer_points_j(bdd, id_partie, id_j1)
    point_j2 = calculer_points_j(bdd, id_partie, id_j2)
    point_j3 = calculer_points_j(bdd, id_partie, id_j3)
    point_j4 = calculer_points_j(bdd, id_partie, id_j4)

    return [(point_j1, 1), (point_j2, 2), (point_j3, 3), (point_j4, 4)]