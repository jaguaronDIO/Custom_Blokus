''' 
Routes concernant la partie online
'''
from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room, emit
from historique import *
import hashlib as hs
from gestion import *
utilisateur_ready={}
utilisateur_connecte={}
user_sessions={}
def create_online_routes(socketio):
    online_bp = Blueprint('online', __name__)
    mode={1:"En ligne", 0: "Hors ligne"}

    @online_bp.route("/maj_tab")
    def maj_tab():
        bdd = get_db()
        board = reconstituer_plateau(bdd, session["id_partie"])
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]
        return jsonify(True)


    @online_bp.route("/waiting/<string:id_partie>")
    def waiting(id_partie):
        session["id_partie"]=id_partie
        bdd = get_db()

        is_createur = False
        createur = createur_partie(bdd, id_partie)
        if createur == session["id_joueur"]:
            is_createur = True

        couleurs_prises=couleurs_prises_partie(bdd, session["id_partie"])
        couleurs_dispo=[x for x in [1,2,3,4] if x not in couleurs_prises]
        session["couleurs_dispo"] = couleurs_dispo
        return render_template("waiting.html", pseudo=session["pseudo"], id_partie=session["id_partie"][:5], id_partie_l = session["id_partie"], is_createur=is_createur)

    @socketio.on("ready")
    def ready():
        bdd=get_db()
        id_joueur = session["id_joueur"]
        partie = session["id_partie"]
        sid = request.sid 
        if partie not in utilisateur_ready:
            utilisateur_ready[partie] = {}

        utilisateur_ready[partie][sid] = session["pseudo"]
        user_sessions[sid] = partie

        join_room(partie)

        nombre_joueur_ready=len([i for i in utilisateur_ready[partie]])
        pseudos = pseudo_joueurs_partie(bdd, partie)
        socketio.emit("ready_out", data={"id_partie":partie, "nombre_joueur_ready": nombre_joueur_ready, "joueurs_partie":pseudos, "joueurs_partie_ready": list(utilisateur_ready[partie].values())}, room=partie)

    @socketio.on("unready")
    def unready():
        bdd=get_db()

        id_joueur = session["id_joueur"]
        partie = session["id_partie"]
        sid = request.sid 

        if partie and sid in utilisateur_ready.get(partie, {}):
            session["pseudo"] = utilisateur_ready[partie].pop(sid, None)
            nombre_joueur_ready=len([i for i in utilisateur_ready[partie]])
            pseudos = pseudo_joueurs_partie(bdd, partie)

            socketio.emit("ready_out", data={"id_partie":partie, "nombre_joueur_ready": nombre_joueur_ready, "joueurs_partie":pseudos, "joueurs_partie_ready": list(utilisateur_ready[partie].values())}, room=partie)


    @socketio.on('register')
    def handle_register():
        user_sessions[session["id_joueur"]] = request.sid
        join_room(session["id_partie"])
        print(user_sessions, utilisateur_connecte, utilisateur_ready)


        
    @socketio.on('disconnect')
    def handle_disconnect():
        bdd=get_db()
        sid = request.sid 
        partie = session["id_partie"]

        if partie and sid in utilisateur_connecte.get(partie, {}):
            session["id_joueur"] = utilisateur_connecte[partie].pop(sid, None)

            nombre_joueur_ready=len([i for i in utilisateur_connecte[partie]])

            pseudos = pseudo_joueurs_partie(bdd, partie)
            socketio.emit("ready_out", data={"id_partie":partie, "nombre_joueur_ready": nombre_joueur_ready, "joueurs_partie":pseudos, "joueurs_partie_ready": list(utilisateur_ready[partie].values())}, room=partie)

        # Nettoyer la session de l'utilisateur
        user_sessions.pop(sid, None)

    @online_bp.route('/rejoindre_partie/<string:id_partie>', defaults={'couleur': None})
    @online_bp.route('/rejoindre_partie/<string:id_partie>/<int:couleur>')
    def rejoindre_partie(id_partie, couleur):
        bdd = get_db()
        if not("id_joueur" in session):
            return redirect("/connexion")
        couleurs_prises=couleurs_prises_partie(bdd, id_partie)
        couleurs_dispo=[x for x in [1,2,3,4] if x not in couleurs_prises]
        session["couleurs_dispo"] = couleurs_dispo
        if verifier_existence_joueur_partie(bdd, id_partie, session["id_joueur"]):
            return redirect("/waiting/"+id_partie)
        if not(couleur):
            session["id_partie"] = id_partie
            return render_template("choix_couleur.html", id_partie=id_partie, couleurs_dispo=couleurs_dispo, mode=mode[session["mode"]], pseudo=session["pseudo"])
        if not(verifier_existence_partie(bdd, id_partie)):
            return "Erreur : La partie n'existe pas"
        else:
            if not(session["id_joueur"]):
                return "Erreur : vous n'êtes pas connecté"
            else:
                session["id_partie"]=id_partie
                ajouter_joueur_partie(bdd, session["id_joueur"], id_partie, couleur, session["pseudo"])
                initialisation_pieces_joueur(bdd, session["id_partie"], session["id_joueur"])   
                session["couleur"]=couleur

                couleurs_prises=couleurs_prises_partie(bdd, session["id_partie"])
                couleurs_dispo=[x for x in [1,2,3,4] if x not in couleurs_prises]
                session["couleurs_dispo"] = couleurs_dispo




                socketio.emit('maj_couleur', data={"couleurs_dispo" : couleurs_dispo, "id_partie":session["id_partie"]})
                return redirect("/waiting/"+id_partie)

    @online_bp.route("/launch_online_game")
    def launch_online_game():
        bdd = get_db()
        id_joueur = session["id_joueur"]
        game_ids = liste_parties_j(bdd, id_joueur, 1)
        return render_template("launch_online_game.html", game_ids=game_ids)

    @online_bp.route("/get_online_player")
    def get_online_player():
        return jsonify(session["couleur"])

    @online_bp.route("/get_id_partie")
    def get_id_partie():
        return jsonify(session["id_partie"])


    @online_bp.route("/partie_online", methods=["POST", "GET"])
    def partie_online():
        '''Cette route permet de jouer à une partie'''
        bdd = get_db()
        board = reconstituer_plateau(bdd, session["id_partie"])
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]

        return render_template("online.html", game_id=session["id_partie"], tab=board, online=True, pseudo=session["pseudo"])

    @online_bp.route("/couleur_jouent", methods=["GET"])
    def couleur_jouent():
        '''Cette route renvoie les couleurs d'une partie qui jouent encore'''
        bdd = get_db()
        L_couleurs=c_jouent_encore(bdd, session["id_partie"])
        return jsonify(L_couleurs)
    
    @socketio.on('place')
    def place(data):
        bdd = get_db()
        board = reconstituer_plateau(bdd, session["id_partie"])
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]
        pj1, pj2, pj3, pj4 = get_piece_local()
        data={
            "id_partie": session["id_partie"],
            "tab":board,
            "pieces":{
                "pj1":pj1,
                "pj2":pj2,
                "pj3":pj3,
                "pj4":pj4,
        }}
        socketio.emit('change_tour', data)

    @socketio.on("stop_jouer_joueur_online")
    def MaJTour_bdd():
        """Appelle la base de donnée pour indiquer qu'un joueur ne joue plus"""
        bdd = get_db()

        tour = tour_actuel(bdd, session["id_partie"])
        if tour == session["couleur"]:
            joueur_arrete_jouer(bdd, session["id_partie"], session["id_joueur"])
            if joue_encore(bdd, session["id_partie"],(tour % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour) % 4) + 1)
            elif joue_encore(bdd, session["id_partie"],((tour + 1) % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour + 1) % 4) + 1)
            elif joue_encore(bdd, session["id_partie"],((tour + 2) % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour + 2) % 4) + 1)
            elif joue_encore(bdd, session["id_partie"],((tour + 3) % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour + 3) % 4) + 1)
            else:
                fin_partie(bdd, session["id_partie"])
                socketio.emit("fin_partie", data=session["id_partie"])
            socketio.emit("stop_jouer_joueur_online_out", data={"id_partie": session["id_partie"], "couleur": session["couleur"]})



    @socketio.on('launch_game')
    def launch_game():
        print(len(list(utilisateur_ready[session["id_partie"]].values())))
        if session["id_partie"] in utilisateur_ready:
            if len(list(utilisateur_ready[session["id_partie"]].values())) == 4:
                socketio.emit("launch_game", data=session["id_partie"])

    return online_bp


