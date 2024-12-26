#from routes.routes_local import local_bp
from routes.routes_online import create_online_routes
from routes.routes_test import test_bp
from routes.routes_historique import historique_bp
from routes.routes_jeu import jeu_bp
from routes.routes_compte import compte_bp
from routes.routes_interface import interface_bp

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

# Enregistrement des Blueprints
#app.register_blueprint(local_bp)
app.register_blueprint(create_online_routes(socketio))
app.register_blueprint(test_bp)
app.register_blueprint(historique_bp)
app.register_blueprint(jeu_bp)
app.register_blueprint(interface_bp)
app.register_blueprint(compte_bp)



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


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html")


if __name__ == "__main__":
    socketio.run(app, debug=True, host='0.0.0.0', use_reloader=True)


@app.teardown_appcontext
def fermeture(exception):
    close_connection(exception)

'''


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


# ----------------------------------------------------------
# Données globales
users_in_page = {}
user_sessions = {}
mode={1:"En ligne", 0: "Hors ligne"}
# ----------------------------------------------------------
# Fonctions principales (jeu local)


    




    

# ----------------------------------------------------------
# Partie online


# ----------------------------------------------------------
# Partie historique


# ----------------------------------------------------------
# Partie gestion











# ----------------------------------------------------------


@app.errorhandler(404) 
def not_found(e): 
  return render_template("404.html") 

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', use_reloader=True)

@app.teardown_appcontext
def fermeture(exception):
    close_connection(exception)'''