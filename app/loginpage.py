from flask import *
import hashlib as hs
from bdd_connect import *
import uuid
from recuperation_bdd import *
from ajout_bdd import *


def signin_local():
    if request.method == "POST":
        pseudo=request.form['Pseudo']
        id = request.form['Email']
        mdp = request.form['Mot de passe']
        if len(mdp)>14:
            return render_template("signin.html")
        else:
            couleur_favorite=['Couleur favorite']
            m=hs.new("sha256")
            m.update(b"mdp")
            mdp=m.hexdigest()
            id_compte=uuid.uuid4().hex
            ajout_joueur_bdd(bdd,id_compte,pseudo,0)
            ajout_connexion_bdd(bdd,id_compte,mdp,couleur_favorite)
            return render_template("newgame.html",pseudo=pseudo,id=id,mdp=mdp,couleur_favorite=couleur_favorite)
    else:
        return render_template("signin.html")
    
def register_local():
    if request.method == 'POST':
        pseudo1=request.form['Pseudo']
        mdp=request.form['Mot de passe']
        m=hs.new("sha256")
        m.update(b"mdp")
        mdp=m.hexdigest()
        vmdp,id_joueur,couleur_favorite=recuperation_information_login(bdd,pseudo1)
        if mdp==vmdp:
            ajout_connexion_bdd(bdd,id_joueur,mdp,couleur_favorite)
            return render_template("newgame.html",pseudo1=pseudo1,mdp=mdp,id_joueur=id_joueur,couleur_favorite=couleur_favorite)
    else:
        return render_template("register.html")