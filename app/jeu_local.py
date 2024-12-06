from flask import Flask, request, render_template, redirect
from bdd_connect import get_db, init_app
from ajout_bdd import creer_partie_bdd, ajouter_joueur_partie
from recuperation_bdd import reconstituer_plateau
import uuid

app = Flask(__name__)
