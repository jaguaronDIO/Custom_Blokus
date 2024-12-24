from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room
from historique import *
import hashlib as hs
from gestion import *

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sjcHTça5l(11!ù)/fd4BG"'
app.secret_key = "sjcHTça5l(11!ù)/fd4BG"
socketio = SocketIO(app)

# ----------------------------------------------------------
# TEST A ENLEVER
@app.route("/test")
def test():
    bdd = get_db()
    ajout_joueur_bdd(bdd, "test", "JSuisUnTest", bot=0)
    ajout_joueur_bdd(bdd, "test-2", "JSuisUnTest-2", bot=0)
    ajout_joueur_bdd(bdd, "test-3", "JSuisUnTest-3", bot=0)
    ajout_joueur_bdd(bdd, "test-4", "JSuisUnTest-4", bot=0)
    session["id_joueur"] = "test"
    session["pseudo"] = "JSuisUnTest"
    return "connecté avec joueur test"

@app.route("/choix_pseudo/<int:pseudo>")
def choix_pseudo(pseudo):
    if pseudo == 1:
        session["id_joueur"] = "qwerty"
        session["pseudo"] = "7lox"
    elif pseudo == 2:
        session["id_joueur"]="azert"
        session["pseudo"] = "7low"
    elif pseudo == 3:
        session["id_joueur"]="azert3"
        session["pseudo"] = "7low3"
    elif pseudo == 4:
        session["id_joueur"]="azert4"
        session["pseudo"] = "7low4"
    return redirect("/")

# ----------------------------------------------------------
# Données globales
users_in_page = {}
user_sessions = {}
mode={1:"En ligne", 0: "Hors ligne"}
# ----------------------------------------------------------
# Fonctions principales (jeu local)

@app.route("/")
def main():
    """cette route permet de lancer la page d'accueil si l'utilisateur est connecté, sinon la page de connexion"""
    try:
        session["id_joueur"]
        session["pseudo"]
        return render_template("choix_mode.html", pseudo=session["pseudo"])
    except:
        #return "mettre la page de connexion"
        return render_template("choix_mode.html")
    


@app.route("/preview", methods=["POST", "GET"])
def preview():
    """Construit le tableau de preview et dit si il y a la place d'afficher la pièce

    Returns:
        JSON(tab) : tableau de preview
        JSON(bool) : True si il y a la place d'afficher la pièce False sinon
    """
    return preview_local()


@app.route("/placer", methods=["POST", "GET"])
def placer():
    """Construit le tableau de placement et dit si les règles sont respectées

    Returns:
        JSON(tab) : tableau de placement
        JSON(bool) : True si règles respectées false sinon
    """
    return placer_local()


@app.route("/back", methods=["POST", "GET"])
def back():
    """Retourne à l'état du jeu d'avant la preview

    Returns:
        JSON(tab): tableau d'avant la preview
    """
    session["board"] = [cell.copy() for cell in session["board_avant"]]
    return jsonify(tab=session["board"])

@app.route("/tour")
def tour():
    """cette route permet de recuperer le numero du tour de la partie en cours"""
    db = get_db()
    num = tour_actuel(db, session["id_partie"])
    return jsonify(num)


@app.route("/get_piece")
def get_piece():
    """cette route permet de recuperer les pièces restantes de chaque joueurs de la partie en cours"""
    pj1, pj2, pj3, pj4 = get_piece_local()
    return jsonify(pj1, pj2, pj3, pj4)

@app.route('/inscription', methods=['POST','GET'])
def signin():
    bdd=get_db()
    if request.method == 'GET':
        return render_template("signin.html")
    else:
        pseudo=request.form["Pseudo"]
        id = request.form["Email"]
        mdp = request.form["Mot de passe"]
        couleur_favorite=["Couleur favorite"]
        m=hs.new("sha256")
        m.update(b"mdp")
        mdp=m.hexdigest()
        id_compte=uuid.uuid4().hex
        ajout_joueur_bdd(bdd,id_compte,pseudo)
        ajout_connexion_bdd(bdd,id_compte,mdp,couleur_favorite,pseudo)
        return redirect("/new_game")

@app.route('/connexion', methods=('POST','GET'))
def register():
    bdd=get_db()
    if request.method == 'POST':
        pseudo1=request.form["Pseudo"]
        mdp=request.form["Mot de passe"]
        m=hs.new("sha256")
        m.update(b"mdp")
        mdp=m.hexdigest()
        vmdp,id_compte,couleur_favorite=recuperation_information_login(bdd,pseudo1)
        if mdp==vmdp:
            ajout_connexion_bdd(bdd,id_compte,mdp,couleur_favorite,pseudo1)
            return redirect("/new_game")
    else:
        return render_template("register.html")
    
@app.route("/annuler_dernier_coup", methods=["POST", "GET"])
def annuler_dernier_coup():
    """cette route permet d'annuler le dernier coup joué"""
    return annuler_dernier_coup_local()

@app.route("/pseudo_tour_actuel", methods=["POST", "GET"])
def pseudo_tour_actuel():
    """cette route permet de renvoyer le pseudo du joueur dont c'est le tour et sa couleur"""
    bdd = get_db()
    id_partie = session["id_partie"]
    pseudo, couleur = pseudo_tour_actuel_local(bdd, id_partie)
    return jsonify([pseudo, couleur])

@app.route("/MaJTour_bdd", methods=["POST", "GET"])
def MaJTour_bdd():
    """cette route permet de mettre à jour le tour du joueur dans la base de données"""
    donnee = request.get_json()
    tour_actuel = donnee["tour_joueur"]
    bdd = get_db()
    id_partie = session["id_partie"]
    update_tour(bdd, id_partie, tour_actuel)
    return jsonify(True)

# ----------------------------------------------------------
# Partie online
@app.route("/maj_tab")
def maj_tab():
    bdd = get_db()
    board = reconstituer_plateau(bdd, session["id_partie"])
    session["board"] = board
    session["board_avant"] = [cell.copy() for cell in board]
    return jsonify(True)


@app.route("/waiting/<string:id_partie>")
def waiting(id_partie):
    session["id_partie"]=id_partie
    bdd = get_db()

    is_createur = False
    createur = createur_partie(bdd, id_partie)
    print(createur, session["id_joueur"])
    if createur == session["id_joueur"]:
        is_createur = True

    couleurs_prises=couleurs_prises_partie(bdd, session["id_partie"])
    couleurs_dispo=[x for x in [1,2,3,4] if x not in couleurs_prises]
    session["couleurs_dispo"] = couleurs_dispo
    return render_template("waiting.html", couleurs_dispo=4-len(session["couleurs_dispo"]), pseudo=session["pseudo"], id_partie=session["id_partie"][:5], id_partie_l = session["id_partie"], is_createur=is_createur)

# Associe les IDs de socket à leurs utilisateurs
@socketio.on('join_page')
def join_page(data):
    username = data.get('username')


    users_in_page[page][sid] = username
    user_sessions[sid] = page

    join_room(page)
    socketio.emit('update_users', list(users_in_page[page].values()), room=page)

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid  # Session ID de la connexion déconnectée
    page = user_sessions.get(sid)

    if page and sid in users_in_page.get(page, {}):
        username = users_in_page[page].pop(sid, None)
        if username:
            print(f'{username} a quitté la page {page}')

        socketio.emit('update_users', list(users_in_page[page].values()), room=page)

    # Nettoyer la session de l'utilisateur
    user_sessions.pop(sid, None)


@app.route("/launch_online_game")
def launch_online_game():
    bdd = get_db()
    id_joueur = session["id_joueur"]
    game_ids = liste_parties_j(bdd, id_joueur, 1)
    return render_template("launch_online_game.html", game_ids=game_ids)

@app.route("/get_online_player")
def get_online_player():
    print((session["couleur"]))
    return jsonify(session["couleur"])


@app.route("/partie_online", methods=["POST", "GET"])
def partie_online():
    """Cette route permet de jouer à une partie"""
    


    bdd = get_db()
    board = reconstituer_plateau(bdd, session["id_partie"])
    session["board"] = board
    session["board_avant"] = [cell.copy() for cell in board]

    return render_template("online.html", game_id=session["id_partie"], tab=board, online=True, pseudo=session["pseudo"])


@socketio.on('place')
def place(data):
    bdd = get_db()
    board = reconstituer_plateau(bdd, session["id_partie"])
    session["board"] = board
    session["board_avant"] = [cell.copy() for cell in board]
    pj1, pj2, pj3, pj4 = get_piece_local()
    data={
        "tab":board,
        "pieces":{
            "pj1":pj1,
            "pj2":pj2,
            "pj3":pj3,
            "pj4":pj4,
    }}
    socketio.emit('change_tour', data)

# ----------------------------------------------------------
# Partie historique
@app.route("/historique")
def historique():
    """cette route permet de lancer l'interface de l'historique d'une partie"""
    try:
        id_partie = session["id_partie"]
    except:
        return redirect("/affichage_parties")

    return chargement_hist_initial(id_partie)

@app.route("/historique_lien/<string:id_partie>")
def historique_lien(id_partie):
    """Cette route permet de lancer l'historique d'une partie"""
    session["id_partie"] = id_partie
    return redirect("/historique")

@app.route("/precedent", methods=["POST", "GET"])
def precedent():
    """cette route permet de récupérer le plateau à l'état précédent"""
    return historique_precedent()

@app.route("/suivant", methods=["POST", "GET"])
def suivant():
    """cette route permet de récupérer le plateau à l'état suivant"""
    return historique_suivant()

@app.route("/defilement_historique", methods=["POST", "GET"])
def defilement_historique():
    """cette route permet de récupérer le plateau à l'indice de la barre de défilement"""
    return defilement_historique_index()

# ----------------------------------------------------------
# Partie gestion
@app.route("/deconnexion")
def deconnexion():
    """cette route permet de déconnecter un utilisateur"""
    session.clear()
    return redirect("/")

@app.route("/affichage_parties")
def affichage_parties():
    """cette route permet d'afficher les parties d'un joueur"""
    L_infos_parties = traiter_donnees_liste_parties(session["mode"])
    return render_template("affichage_parties.html", L_infos_parties=L_infos_parties , pseudo=session["pseudo"], mode=session["mode"], modeD=mode[session["mode"]])

@app.route("/supprimer_partie/<string:id_partie>")
def supprimer_partie(id_partie):
    """Cette route permet de supprimer une partie"""
    bdd = get_db()
    supprimer_partie_bdd(bdd, id_partie)
    return redirect("/affichage_parties")

@app.route("/lancer_partie/<string:id_partie>")
def lancer_partie(id_partie):
    """Cette route permet de lancer une partie pour la premiere fois ou de relancer une partie deja en cours"""
    session["id_partie"] = id_partie
    lancer_partie_local(id_partie)
    board = session["board"]
    session["board_avant"] = [cell.copy() for cell in board]
    return render_template("main.html", game_id=id_partie, tab=board, pseudo=session["pseudo"])    

@app.route("/nouvelle_partie")
def nouvelle_partie():
    """cette route permet à l'utilisateur d'afficher la page pour créer une nouvelle partie"""
    if session["mode"] == 0:
        return render_template("nouvelle_partie_local.html", pseudo=session["pseudo"])
    else:
        return render_template("nouvelle_partie_online.html", pseudo=session["pseudo"])


@app.route("/creer_partie", methods=["POST"])
def creer_partie():
    """On initialise une nouvelle partie et on l'inscrit dans la bdd"""
    # Récupérer les données du formulaire
    rouge_ia = request.form.get('rouge_ia')
    vert_ia = request.form.get('vert_ia')
    jaune_ia = request.form.get('jaune_ia')
    bleu_ia = request.form.get('bleu_ia')
    difficulte = request.form.get('difficulte')


    if session["mode"] == 0:
        rouge_pseudo = request.form.get('rouge_pseudo')
        vert_pseudo = request.form.get('vert_pseudo')
        jaune_pseudo = request.form.get('jaune_pseudo')
        bleu_pseudo = request.form.get('bleu_pseudo')

        id_partie, rouge_pseudo, vert_pseudo, jaune_pseudo, bleu_pseudo, difficulte = creer_partie_local(rouge_ia, rouge_pseudo, vert_ia, vert_pseudo, jaune_ia, jaune_pseudo, bleu_ia, bleu_pseudo, difficulte)
        difficulte = str(difficulte)
        return redirect("/info_partie?id_partie=" + id_partie + "&rouge_pseudo=" + rouge_pseudo + "&vert_pseudo=" + vert_pseudo + "&jaune_pseudo=" + jaune_pseudo + "&bleu_pseudo=" + bleu_pseudo + "&difficulte=" + difficulte)

    else:
        couleur_hote = request.form.get('couleur_hote')
        id_partie, couleur_hote, difficulte = creer_partie_online(rouge_ia, vert_ia, jaune_ia, bleu_ia, couleur_hote, difficulte)
        session["couleur"]=couleur_hote
        session["id_partie"]=id_partie
        difficulte = str(difficulte)
        return redirect("/waiting/"+id_partie)

    
@app.route("/info_partie")
def info_partie():
    """Cette route permet de recuperer les infos d'une partie"""
    id_partie = request.args.get("id_partie", type=str)
    rouge_pseudo = request.args.get("rouge_pseudo", type=str)
    vert_pseudo = request.args.get("vert_pseudo", type=str)
    jaune_pseudo = request.args.get("jaune_pseudo", type=str)
    bleu_pseudo = request.args.get("bleu_pseudo", type=str)
    difficulte = request.args.get("difficulte", type=str)
    Dd = {"0": "Facile", "1": "Moyen", "2": "Difficile", "3": "Expert"}
    difficulte = Dd[difficulte]
    return render_template("info_partie.html", id_partie=id_partie, rouge_pseudo=rouge_pseudo, vert_pseudo=vert_pseudo, jaune_pseudo=jaune_pseudo, bleu_pseudo=bleu_pseudo, difficulte=difficulte)

@app.route('/choix_mode', defaults={'choix': None})
@app.route('/choix_mode/<string:choix>')
def choix_mode(choix):
    """Propose à l'utilisateur de choisir le mode de jeu entre local et online
    """
    if choix == "local":
        session["mode"]=0
        return redirect("/affichage_parties")

    elif choix == "online":
        session["mode"]=1
        return redirect("/affichage_parties")
    else:
        return render_template("choix_mode.html")

@app.route('/rejoindre_partie/<string:id_partie>', defaults={'couleur': None})
@app.route('/rejoindre_partie/<string:id_partie>/<int:couleur>')
def rejoindre_partie(id_partie, couleur):
    bdd = get_db()
    couleurs_prises=couleurs_prises_partie(bdd, id_partie)
    couleurs_dispo=[x for x in [1,2,3,4] if x not in couleurs_prises]
    session["couleurs_dispo"] = couleurs_dispo
    if verifier_existence_joueur_partie(bdd, id_partie, session["id_joueur"]):
        return redirect("/waiting/"+id_partie)
    if not(couleur):
        return render_template("choix_couleur.html", id_partie=id_partie, couleurs_dispo=couleurs_dispo, mode=mode[session["mode"]], pseudo=session["pseudo"])
    if not(verifier_existence_partie(bdd, id_partie)):
        return "Erreur : La partie n'existe pas"
    else:
        if not(session["id_joueur"]):
            return "Erreur : vous n'êtes pas connecté"
        else:
            session["id_partie"]=id_partie
            ajouter_joueur_partie(bdd, session["id_joueur"], id_partie, couleur)
            initialisation_pieces_joueur(bdd, session["id_partie"], session["id_joueur"])   
            session["id_partie"]=id_partie
            session["couleur"]=couleur

            couleurs_prises=couleurs_prises_partie(bdd, session["id_partie"])
            couleurs_dispo=[x for x in [1,2,3,4] if x not in couleurs_prises]
            session["couleurs_dispo"] = couleurs_dispo

            socketio.emit('maj_couleur', data=couleurs_dispo)
            return redirect("/waiting/"+id_partie)




@app.route('/session')
def get_session():
    return jsonify({"session_data": session})


# ----------------------------------------------------------


@app.errorhandler(404) 
def not_found(e): 
  return render_template("404.html") 

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', use_reloader=True)

@app.teardown_appcontext
def fermeture(exception):
    close_connection(exception)