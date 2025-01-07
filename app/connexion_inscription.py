from flask import *
import hashlib as hs
from bdd_connect import *
import uuid
from recuperation_bdd import *
from ajout_bdd import *
from modification_bdd import *


def connexion_jeu(pseudo:str, mdp:str):
    """Connecte si possible un joueur et le redirige vers la page d'accuei
    Args:
        pseudo: pseudo du joueur
        mdp: mot de passe du joueur
    Returns:
        str: template de la page d'accueil avec les informations nécessaires
    """
    bdd = get_db()
    m = hs.new("sha256")
    m.update(mdp.encode('utf-8'))
    mdp = m.hexdigest()
    pseudo=pseudo.replace(" ", "")
    # Récupération de l'id d'un joueur en fonction de son pseudo
    id_joueur = id_joueur_from_pseudo(bdd, pseudo)
    if id_joueur == None:
        return render_template("connexion.html", erreur="Pseudo incorrect")
    vmdp = recuperer_mdp(bdd, id_joueur)
    if mdp == vmdp:
        session["id_joueur"] = id_joueur
        session["pseudo"] = pseudo
        session["niveau"] = recuperer_niveau(bdd, id_joueur)
        session["couleur_favorite"] = recuperer_couleur_favorite(bdd, id_joueur)
        return render_template("accueil.html", pseudo=pseudo, niveau=session["niveau"])
    else:
        return render_template("connexion.html", erreur="Mot de passe incorrect")


def inscription_jeu(pseudo:str, mdp:str, couleur_favorite:str):
    """Inscrit si possible un joueur dans la base de données
    
    Args:
        pseudo: pseudo du joueur
        mdp: mot de passe du joueur
        couleur_favorite: couleur favorite du joueur
    Returns:
        str: template de la page d'accueil avec les informations nécessaires OU page inscription avec message d'erreur
    """
    bdd = get_db()
    mdp_sauvegarde = mdp
    pseudo=pseudo.replace(" ", "")
    if len(pseudo) > 14:
        return render_template("inscription.html", erreur="Pseudo trop long")
    elif len(pseudo) < 3:
        return render_template("inscription.html", erreur="Pseudo trop court")
    elif len(mdp) < 6:
        return render_template("inscription.html", erreur="Mot de passe trop court")
    else:
        couleur_favorite = int(couleur_favorite)
        m = hs.new("sha256")
        m.update(mdp.encode('utf-8'))
        mdp = m.hexdigest()
        id_joueur = uuid.uuid4().hex
        reussite, message = ajout_joueur_bdd(bdd, id_joueur, pseudo, 0)
        if not reussite:
            return render_template("inscription.html", erreur=message)
        
        # on créé également 3 joueurs virtuels qui serviront pour les invités en mode local
        ajout_joueur_bdd(bdd, id_joueur + '-2', pseudo + '-2', 0)
        ajout_joueur_bdd(bdd, id_joueur + '-3', pseudo + '-3', 0)
        ajout_joueur_bdd(bdd, id_joueur + '-4', pseudo + '-4', 0)

        # ajout des paramètres de connexion
        ajout_connexion_bdd(bdd, id_joueur, mdp, couleur_favorite)
        # sinon, inscription réussie, on se connecte
        return connexion_jeu(pseudo, mdp_sauvegarde)


def changement_parametres_compte_bdd(mdp:str, ancienmdp:str, couleur_favorite:str):
    """Change les paramètres du compte si possible
    
    Args:
        mdp: nouveau mot de passe
        ancienmdp: ancien mot de passe
        couleur_favorite: nouvelle couleur favorite

    Returns:
        str: template de la page d'accueil avec les informations nécessaires OU page paramètres avec message d'erreur
    """
    couleur_favorite = int(couleur_favorite)
    if mdp == "" and ancienmdp == "":  # changement uniquement de la couleur favorite
        modifier_couleur_favorite(get_db(), session["id_joueur"], couleur_favorite)
        session["couleur_favorite"] = couleur_favorite
        return redirect("/")
    
    if len(mdp) < 6:
        return render_template("parametres_compte.html", erreur="Mot de passe trop court", pseudo=session["pseudo"], niveau=session["niveau"])
    bdd = get_db()
    m = hs.new("sha256")
    m.update(mdp.encode('utf-8'))
    mdp = m.hexdigest()
    m = hs.new("sha256")
    m.update(ancienmdp.encode('utf-8'))
    ancienmdp = m.hexdigest()
    id_joueur = session["id_joueur"]
    if recuperer_mdp(bdd, id_joueur) == ancienmdp:
        modifier_mdp(bdd, id_joueur, mdp)
        modifier_couleur_favorite(bdd, id_joueur, couleur_favorite)
        session["couleur_favorite"] = couleur_favorite
        return redirect("/")
    else:
        return render_template("parametres_compte.html", erreur="Mot de passe actuel incorrect", pseudo=session["pseudo"], niveau=session["niveau"])