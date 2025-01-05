from flask import *
from recuperation_bdd import *
from bdd_connect import *


def chargement_hist_initial(id_partie:str):
    """Prépare la page de l'historique
    
    Args:
        id_partie: identifiant de la partie

    Returns:
        str: template de la page de l'historique avec les informations nécessaires
    """
    bdd = get_db()
    pseudo = session["pseudo"]
    plateau = reconstituer_plateau(bdd, id_partie)
    session["indice"] = indice_dernier_coup(bdd, id_partie)
    indice_max = indice_dernier_coup(bdd, id_partie)
    L_joueurs_couleur = []
    L_j = joueurs_partie(bdd, id_partie)
    L_c = [couleur_joueur(bdd, id_partie, i) for i in L_j]
    L_p = [recuperer_pseudo_local(bdd, id_partie, i) for i in L_j]
    for i in range(len(L_j)):
        L_joueurs_couleur.append((L_p[i], L_c[i]))
    return render_template("historique.html", id_partie=id_partie, plateau=plateau, indice_max=indice_max, L_joueurs_couleur=L_joueurs_couleur, pseudo=pseudo)


def historique_precedent():
    """Renvoie le plateau à l'état précédent"""
    bdd = get_db()
    id_partie = session["id_partie"]
    indice = session["indice"]
    indice -= 1
    reussite = False
    if indice >= 0:
        plateau = etat_plateau_jusque(bdd, id_partie, indice)
        session["board"] = plateau
        session["indice"] = indice
        reussite = True
    return jsonify(
        tab=session["board"], reussite = reussite, indice=indice)


def historique_suivant():
    """Renvoie le plateau à l'état suivant"""
    bdd = get_db()
    id_partie = session["id_partie"]
    indice = session["indice"]
    reussite = False
    indice_max = indice_dernier_coup(bdd, id_partie)
    indice += 1
    if indice <= indice_max:
        plateau = etat_plateau_jusque(bdd, id_partie, indice)
        session["board"] = plateau
        session["indice"] = indice
        reussite = True
    return jsonify(
        tab=session["board"], reussite = reussite, indice=indice)

def defilement_historique_index():
    """Renvoie le plateau à l'indice de la barre de défilement"""
    indice = request.get_json()
    indice = int(indice["value"])
    bdd = get_db()
    id_partie = session["id_partie"]
    reussite = False
    indice_max = indice_dernier_coup(bdd, id_partie)
    
    if indice <= indice_max and indice >= 0:
        plateau = etat_plateau_jusque(bdd, id_partie, indice)
        session["board"] = plateau
        session["indice"] = indice
        reussite = True
    return jsonify(
        tab=session["board"], reussite = reussite, indice=indice)
