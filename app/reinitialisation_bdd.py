import os
import sqlite3
import uuid

def creer_bdd():
    # Obtenir le chemin absolu du répertoire actuel
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, 'data', 'bdd.db')
    schema_path = os.path.join(base_dir, 'data', 'schema bdd.txt')

    # Supprimer le fichier bdd.db s'il existe
    if os.path.exists(db_path):
        os.remove(db_path)
        print("bdd.db supprimé")

    # Créer un nouveau fichier bdd.db
    conn = sqlite3.connect(db_path)
    print("bdd.db créée")

    # Lire le schéma de la base de données à partir du fichier schema_bdd.txt
    with open(schema_path, 'r') as schema_file:
        schema = schema_file.read()

    # Créer les tables selon le schéma
    conn.executescript(schema)
    print("Tables créées selon le schéma")

    # Créer les 4 joueurs IA
    for p in ["Rougeotte", "Vertex", "Jaunette", "Bleuette"]:
        id_joueur = uuid.uuid4().hex
        conn.execute("insert into Joueurs (id_joueur, pseudo, niveau, bot) values (?, ?, ?, ?);", (id_joueur, p, 0, 1))
        conn.commit()
    
    # Fermer la connexion
    conn.close()

if __name__ == "__main__":
    # Appeler la fonction pour créer la base de données
    creer_bdd()