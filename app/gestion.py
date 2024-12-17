from flask import *
from recuperation_bdd import *
from bdd_connect import *

def traiter_donnees_liste_parties():
    """Renvoie les informations des parties d'un joueur."""
    bdd = get_db()
    id_joueur = session["id_joueur"]
    L_donnees = liste_parties_j(bdd, id_joueur, 0)
    L_infos_parties = []
    D_dif = {0:"Facile", 1:"Moyen", 2:"Difficile", 3:"Expert"}
    D_etat = {0:"En cours", 1:"Terminée"}
    for i in range(len(L_donnees)):  # formatage des données
        id_partie, difficulte, etat, date = L_donnees[i]
        difficulte = D_dif[difficulte]
        etat = D_etat[etat]
        L_infos_parties.append((id_partie, difficulte, etat, date))
    return L_infos_parties