from flask import *
import hashlib as hs
from bdd_connect import *
import uuid
from recuperation_bdd import *
from ajout_bdd import *


def connexion_jeu(pseudo, mdp):
    """Connecte si possible un joueur et le redirige vers la page d'accueil"""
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


def inscription_jeu(pseudo, mdp, couleur_favorite):
    """Inscrit si possible un joueur dans la base de données"""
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
