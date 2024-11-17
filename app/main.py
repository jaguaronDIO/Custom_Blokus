from flask import *
from Plateau import *
from numpy import *

app = Flask(__name__)

tab = array(creer_plateau_vide())

for i in range(1, 5):
    tab[i,i] = i

pseudo = "admin"
niveau = float("inf")
partie_id = 1

@app.route('/')
def main():
    return render_template("main.html", tab=tab, pseudo=pseudo, niveau=niveau, partie_id=partie_id)