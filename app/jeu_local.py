from flask import Flask, request, jsonify, render_template, redirect
from  bdd_connect import get_db, init_app
from ajout_bdd import creer_partie_bdd, ajouter_joueur_partie
import uuid

app = Flask(__name__)
