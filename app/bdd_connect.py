from flask import g
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(
    BASE_DIR, "data", "bdd.db"
)  # definition relative du chemin de la bdd


# ----------------------------------------------------------
# Chargement et Fermerture de la base de données
def get_db():
    """Cette fonction permet de créer une connexion à la base
    ou de récupérer la connexion existante"""
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db


def close_connection(exception):
    """Ferme la connexion proprement"""
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_bdd(app):
    app.teardown_appcontext(close_connection)
