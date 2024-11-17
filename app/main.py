from flask import *
from Plateau import *
from numpy import *

app = Flask(__name__)

tab = array(creer_plateau_vide())

for i in range(1, 5):
    tab[i,i] = i

print(tab)

@app.route('/')
def main():
    return render_template("main.html", tab=tab)