""" 
Routes concernant la partie online
"""
from dotenv import load_dotenv
from flask import *
from jeu_local import *
from jeu_online import *

from flask_socketio import SocketIO, join_room, leave_room, emit
from historique import *
import hashlib as hs
from gestion import *
load_dotenv()
utilisateur_ready = {}
utilisateur_connecte = {}
user_sessions = {}


def create_online_routes(socketio):
    online_bp = Blueprint("online", __name__)
    mode = {1: "En ligne", 0: "Hors ligne"}

    @online_bp.route("/maj_tab")
    def maj_tab():
        """Met à jour le tableau dans la session"""
        bdd = get_db()
        board = reconstituer_plateau(bdd, session["id_partie"])
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]
        return jsonify(True)

    @online_bp.route("/waiting/<string:id_partie>")
    def waiting(id_partie):
        """'Waiting room, permet au joueurs d'attendre avant le lancement d'une partie"""
        session["id_partie"] = id_partie
        bdd = get_db()

        is_createur = False
        createur = createur_partie(bdd, id_partie)
        if createur == session["id_joueur"]:
            is_createur = True

        couleurs_prises = couleurs_prises_partie(bdd, session["id_partie"])
        couleurs_dispo = [x for x in [1, 2, 3, 4] if x not in couleurs_prises]
        session["couleurs_dispo"] = couleurs_dispo
        if session["id_partie"] in utilisateur_ready:
            nombre_joueurs_ready = len(
                [i for i in utilisateur_ready[session["id_partie"]]]
            )
            l_joueurs_ready = list(utilisateur_ready[id_partie].values())
        else:
            nombre_joueurs_ready = 0
            l_joueurs_ready = []
        joueurs = {}
        l_joueurs = pseudo_joueurs_partie(bdd, id_partie)
        for e in l_joueurs:
            if e in l_joueurs_ready:
                joueurs[e] = "Prêt"
            else:
                joueurs[e] = "Pas prêt"
        return render_template(
            "waiting.html",
            pseudo=session["pseudo"],
            id_partie=session["id_partie"],
            is_createur=is_createur,
            nombre_joueurs_ready=nombre_joueurs_ready,
            joueurs=joueurs,
            adresse=os.getenv('IP'),
            port=os.getenv('PORT'),
        )

    @socketio.on("ready")
    def ready():
        """Enegistre qu'un joueur est pret"""
        online_ready(socketio, utilisateur_ready, session["id_joueur"])

    @online_bp.route("/rejoindre_partie/<string:id_partie>", defaults={"couleur": None})
    @online_bp.route("/rejoindre_partie/<string:id_partie>/<int:couleur>")
    def rejoindre_partie(id_partie, couleur):
        """'Quand un joueur rejoint une partie. Le renvoie vers le choix d'une couleur ou la waiting room"""
        try:
            session["mode"]
        except:
            session["mode"] = 1
        bdd = get_db()
        if not ("id_joueur" in session):
            return redirect("/connexion")
        couleurs_prises = couleurs_prises_partie(bdd, id_partie)
        couleurs_dispo = [x for x in [1, 2, 3, 4] if x not in couleurs_prises]
        session["couleurs_dispo"] = couleurs_dispo
        if verifier_existence_joueur_partie(bdd, id_partie, session["id_joueur"]):
            session["couleur"] = couleur_joueur(bdd, id_partie, session["id_joueur"])
            return redirect("/waiting/" + id_partie)
        if not (couleur):
            session["id_partie"] = id_partie
            return render_template(
                "choix_couleur.html",
                id_partie=id_partie,
                couleurs_dispo=couleurs_dispo,
                mode=mode[session["mode"]],
                pseudo=session["pseudo"],
            )
        if not (verifier_existence_partie(bdd, id_partie)):
            return "Erreur : La partie n'existe pas"
        else:
            if not (session["id_joueur"]):
                return "Erreur : vous n'êtes pas connecté"
            else:
                session["id_partie"] = id_partie
                ajouter_joueur_partie(
                    bdd, session["id_joueur"], id_partie, couleur, session["pseudo"]
                )
                initialisation_pieces_joueur(
                    bdd, session["id_partie"], session["id_joueur"]
                )
                session["couleur"] = couleur

                couleurs_prises = couleurs_prises_partie(bdd, session["id_partie"])
                couleurs_dispo = [x for x in [1, 2, 3, 4] if x not in couleurs_prises]
                session["couleurs_dispo"] = couleurs_dispo

                if session["id_partie"] in utilisateur_ready:
                    nombre_joueurs_ready = len(
                        [i for i in utilisateur_ready[session["id_partie"]]]
                    )
                    l_joueurs_ready = list(utilisateur_ready[id_partie].values())
                else:
                    nombre_joueurs_ready = 0
                    l_joueurs_ready = []
                joueurs = {}
                l_joueurs = pseudo_joueurs_partie(bdd, id_partie)
                for e in l_joueurs:
                    if e in l_joueurs_ready:
                        joueurs[e] = "Prêt"
                    else:
                        joueurs[e] = "Pas prêt"

                socketio.emit(
                    "ready_out",
                    data={
                        "nombre_joueurs_ready": nombre_joueurs_ready,
                        "joueurs": joueurs,
                    },
                    room=id_partie,
                )
                socketio.emit(
                    "maj_couleur",
                    data={"couleurs_dispo": couleurs_dispo},
                    room=id_partie,
                )
                return redirect("/waiting/" + id_partie)

    @online_bp.route("/launch_online_game")
    def launch_online_game():
        """Lance la partie"""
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

    @online_bp.route("/get_pseudo_actuel")
    def get_pseudo_actuel():
        bdd = get_db()
        num = recuperer_tour_actuel(bdd, session["id_partie"])
        return jsonify(
            pseudo_joueur(bdd, id_joueur_from_couleur(bdd, session["id_partie"], num))
        )

    @online_bp.route("/partie_online", methods=["POST", "GET"])
    def partie_online():
        """Cette route permet de jouer à une partie"""
        bdd = get_db()
        board = reconstituer_plateau(bdd, session["id_partie"])
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]

        return render_template(
            "online.html",
            game_id=session["id_partie"],
            tab=board,
            online=True,
            pseudo=session["pseudo"],
        )

    @online_bp.route("/placer-online", methods=["POST", "GET"])
    def placer_online():
        """Essaye de placer la pièce sur le plateau"""
        piece = request.get_json()
        exploit = piece["piece"][0]
        orientation = piece["piece"][2]
        symetrie = piece["piece"][3]
        type_piece = exploit[1 : len(exploit)]
        id_piece = int(type_piece)
        case_coord = piece["piece"][1]
        case_coord = case_coord[1 : len(case_coord) - 1]
        case_coord = case_coord.split(", ")
        case_coord = [int(x) for x in case_coord]
        x, y = case_coord[0], case_coord[1]

        return placer_local(id_piece, x, y, orientation, symetrie)

    @socketio.on("unready")
    def unready():
        """indique d'un joueur n'est pas pret"""
        bdd = get_db()

        id_joueur = session["id_joueur"]
        id_partie = session["id_partie"]
        sid = request.sid

        if id_partie and sid in utilisateur_ready.get(id_partie, {}):
            session["pseudo"] = utilisateur_ready[id_partie].pop(sid, None)
            nombre_joueurs_ready = len([i for i in utilisateur_ready[id_partie]])

            l_joueurs_ready = list(utilisateur_ready[id_partie].values())
            joueurs = {}
            l_joueurs = pseudo_joueurs_partie(bdd, id_partie)
            for e in l_joueurs:
                if e in l_joueurs_ready:
                    joueurs[e] = "Prêt"
                else:
                    joueurs[e] = "Pas prêt"
            socketio.emit(
                "ready_out",
                data={"nombre_joueurs_ready": nombre_joueurs_ready, "joueurs": joueurs},
                room=id_partie,
            )

    @socketio.on("register")
    def handle_register():
        """Enregistre un joueur dans la room de sa partie"""
        user_sessions[session["id_joueur"]] = request.sid
        join_room(session["id_partie"])

    @socketio.on("disconnect")
    def handle_disconnect():
        """Retire un joueur de sa room et indique qu'il n'est plus pret"""
        bdd = get_db()
        sid = request.sid
        id_partie = session["id_partie"]

        if id_partie and sid in utilisateur_ready.get(id_partie, {}):
            session["id_joueur"] = utilisateur_ready[id_partie].pop(sid, None)

            nombre_joueurs_ready = len([i for i in utilisateur_ready[id_partie]])

            l_joueurs_ready = list(utilisateur_ready[id_partie].values())
            joueurs = {}
            l_joueurs = pseudo_joueurs_partie(bdd, id_partie)
            for e in l_joueurs:
                if e in l_joueurs_ready:
                    joueurs[e] = "e"
                else:
                    joueurs[e] = "r"
            socketio.emit(
                "ready_out",
                data={"nombre_joueurs_ready": nombre_joueurs_ready, "joueurs": joueurs},
                room=id_partie,
            )
        # Nettoyer la session de l'utilisateur
        user_sessions.pop(sid, None)

    @socketio.on("place")
    def place(data):
        """Quand un joueur place une piece"""
        bdd = get_db()
        id_partie = session["id_partie"]
        board = reconstituer_plateau(bdd, id_partie)
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]
        num = recuperer_tour_actuel(bdd, id_partie)
        L_ia = recuperer_liste_couleurs_ia(bdd, id_partie)
        if num in L_ia:
            jouer_coup_ia_online()
            num = recuperer_tour_actuel(bdd, id_partie)
            L_ia = recuperer_liste_couleurs_ia(bdd, id_partie)
            if num in L_ia:
                jouer_coup_ia_online()
                num = recuperer_tour_actuel(bdd, id_partie)
                L_ia = recuperer_liste_couleurs_ia(bdd, id_partie)
                if num in L_ia:
                    jouer_coup_ia_online()

        board = reconstituer_plateau(bdd, id_partie)
        session["board"] = board
        session["board_avant"] = [cell.copy() for cell in board]
        pj1, pj2, pj3, pj4 = recuperer_piece_local()
        data = {
            "pseudo": pseudo_joueur(bdd, id_joueur_from_couleur(bdd, id_partie, num)),
            "tab": board,
            "pieces": {
                "pj1": pj1,
                "pj2": pj2,
                "pj3": pj3,
                "pj4": pj4,
            },
        }
        socketio.emit("change_tour", data, room=id_partie)

    @socketio.on("stop_jouer_joueur_online")
    def MaJTour_bdd():
        """Appelle la base de donnée pour indiquer qu'un joueur ne joue plus"""
        bdd = get_db()

        tour = recuperer_tour_actuel(bdd, session["id_partie"])
        if tour == session["couleur"]:
            joueur_arrete_jouer(bdd, session["id_partie"], session["id_joueur"])
            if joue_encore(bdd, session["id_partie"], (tour % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour) % 4) + 1)
            elif joue_encore(bdd, session["id_partie"], ((tour + 1) % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour + 1) % 4) + 1)
            elif joue_encore(bdd, session["id_partie"], ((tour + 2) % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour + 2) % 4) + 1)
            elif joue_encore(bdd, session["id_partie"], ((tour + 3) % 4) + 1):
                update_tour(bdd, session["id_partie"], ((tour + 3) % 4) + 1)
            else:
                fin_partie_bdd(bdd, session["id_partie"])
                socketio.emit("fin_partie", room=session["id_partie"])
            socketio.emit(
                "stop_jouer_joueur_online_out",
                data={"couleur": session["couleur"]},
                room=session["id_partie"],
            )

    @socketio.on("launch_game")
    def launch_game():
        """Redirige le client vers le lancement du jeu"""
        bdd = get_db()
        if session["id_partie"] in utilisateur_ready:
            if len(list(utilisateur_ready[session["id_partie"]].values())) == 4:
                createur = createur_partie(bdd, session["id_partie"])
                if createur == session["id_joueur"]:
                    L_ia = recuperer_liste_couleurs_ia(bdd, session["id_partie"])
                    if 1 in L_ia:
                        board = reconstituer_plateau(bdd, session["id_partie"])
                        session["board"] = board
                        session["board_avant"] = [cell.copy() for cell in board]
                        jouer_coup_ia_online()
                        num = recuperer_tour_actuel(bdd, session["id_partie"])
                        L_ia = recuperer_liste_couleurs_ia(bdd, session["id_partie"])
                        if num in L_ia:
                            jouer_coup_ia_online()
                            num = recuperer_tour_actuel(bdd, session["id_partie"])
                            L_ia = recuperer_liste_couleurs_ia(
                                bdd, session["id_partie"]
                            )
                            if num in L_ia:
                                jouer_coup_ia_online()
                    socketio.emit("launch_game", room=session["id_partie"])

    return online_bp
