from flask import *
from jeu_local import *
from jeu_online import *
from gestion import *
from connexion_inscription import *


interface_bp = Blueprint('interface', __name__)
mode = {0: "Hors ligne", 1:"En ligne"}


@interface_bp.route("/affichage_parties")
def affichage_parties():
    """cette route permet d'afficher les parties d'un joueur"""
    try:
        session["mode"]  #  erreur si l'utilisateur n'a pas choisi de mode
    except:
        return render_template("accueil.html", pseudo=session["pseudo"], niveau=session["niveau"])
    L_infos_parties = traiter_donnees_liste_parties(session["mode"])
    return render_template("affichage_parties.html", L_infos_parties=L_infos_parties , pseudo=session["pseudo"], mode=session["mode"], modeD=mode[session["mode"]])

@interface_bp.route("/lancer_partie/<string:id_partie>")
def lancer_partie(id_partie):
    """Cette route permet de lancer une partie pour la premiere fois ou de relancer une partie deja en cours"""
    session["id_partie"] = id_partie
    lancer_partie_local(id_partie)
    board = session["board"]
    session["board_avant"] = [cell.copy() for cell in board]
    return render_template("main.html", game_id=id_partie, tab=board, pseudo=session["pseudo"])  

@interface_bp.route("/nouvelle_partie")
def nouvelle_partie():
    """cette route permet à l'utilisateur d'afficher la page pour créer une nouvelle partie"""
    if session["mode"] == 0:
        return render_template("nouvelle_partie_local.html", pseudo=session["pseudo"])
    else:
        return render_template("nouvelle_partie_online.html", pseudo=session["pseudo"])

@interface_bp.route("/creer_partie", methods=["POST"])
def creer_partie():
    """On initialise une nouvelle partie et on l'inscrit dans la bdd"""
    # Récupérer les données du formulaire
    rouge_ia = request.form.get('rouge_ia')
    vert_ia = request.form.get('vert_ia')
    jaune_ia = request.form.get('jaune_ia')
    bleu_ia = request.form.get('bleu_ia')
    difficulte = request.form.get('difficulte')

    if session["mode"] == 0:  # Mode local
        rouge_pseudo = request.form.get('rouge_pseudo')
        vert_pseudo = request.form.get('vert_pseudo')
        jaune_pseudo = request.form.get('jaune_pseudo')
        bleu_pseudo = request.form.get('bleu_pseudo')

        id_partie, rouge_pseudo, vert_pseudo, jaune_pseudo, bleu_pseudo, difficulte = creer_partie_local(rouge_ia, rouge_pseudo, vert_ia, vert_pseudo, jaune_ia, jaune_pseudo, bleu_ia, bleu_pseudo, difficulte)
        difficulte = str(difficulte)
        return redirect("/info_partie?id_partie=" + id_partie + "&rouge_pseudo=" + rouge_pseudo + "&vert_pseudo=" + vert_pseudo + "&jaune_pseudo=" + jaune_pseudo + "&bleu_pseudo=" + bleu_pseudo + "&difficulte=" + difficulte)

    else:  # Mode online
        couleur_hote = request.form.get('couleur_hote')
        if couleur_hote == "0" or len([i for i in [rouge_ia, vert_ia, jaune_ia, bleu_ia]if i == "on"])>=3:
            return redirect("/nouvelle_partie") #on vérifie qu'il y a moins de 3 IA et que le joueur a choisit une couleur

        id_partie, couleur_hote, difficulte = creer_partie_online(rouge_ia, vert_ia, jaune_ia, bleu_ia, couleur_hote, difficulte)
        session["couleur"] = couleur_hote
        session["id_partie"] = id_partie
        difficulte = str(difficulte)
        return redirect("/waiting/" + id_partie)

@interface_bp.route("/info_partie")
def info_partie():
    """Cette route permet de recuperer les infos d'une partie"""
    id_partie = request.args.get("id_partie", type=str)
    rouge_pseudo = request.args.get("rouge_pseudo", type=str)
    vert_pseudo = request.args.get("vert_pseudo", type=str)
    jaune_pseudo = request.args.get("jaune_pseudo", type=str)
    bleu_pseudo = request.args.get("bleu_pseudo", type=str)
    difficulte = request.args.get("difficulte", type=str)
    Dd = {"0": "Touriste", "1": "Facile", "2": "Moyen", "3": "Difficile"}
    difficulte = Dd[difficulte]
    return render_template("info_partie.html", id_partie=id_partie, rouge_pseudo=rouge_pseudo, vert_pseudo=vert_pseudo, jaune_pseudo=jaune_pseudo, bleu_pseudo=bleu_pseudo, difficulte=difficulte)

@interface_bp.route('/choix_mode', defaults={'choix': None})
@interface_bp.route('/choix_mode/<string:choix>')
def choix_mode(choix):
    """Propose à l'utilisateur de choisir le mode de jeu entre local et online
    """
    if choix == "local":
        session["mode"] = 0
        return redirect("/affichage_parties")

    elif choix == "online":
        session["mode"] = 1
        return redirect("/affichage_parties")
    else:
        return render_template("accueil.html", pseudo=session["pseudo"], niveau=session["niveau"])

@interface_bp.route("/supprimer_partie/<string:id_partie>")
def supprimer_partie(id_partie):
    """Cette route permet de supprimer une partie"""
    bdd = get_db()
    supprimer_partie_bdd(bdd, id_partie)
    return redirect("/affichage_parties")

@interface_bp.route("/tutoriel")
def tutoriel():
    """Cette route permet d'afficher le tutoriel"""
    try:
        session["pseudo"]
        session["niveau"]
    except:
        return render_template("tutoriel.html", niveau="/", pseudo="Non connecté")
    return render_template("tutoriel.html", niveau=session["niveau"], pseudo=session["pseudo"])

@interface_bp.route("/parametres_compte")
def parametres_compte():
    """Cette route permet d'afficher les paramètres du compte"""
    return render_template("parametres_compte.html", pseudo=session["pseudo"], niveau=session["niveau"])