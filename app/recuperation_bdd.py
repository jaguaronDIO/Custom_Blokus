def affichage(bdd):
    """
    affichage du contenu de la base de données pour le debuggage
    """
    L_data = []
    c = bdd.cursor() # on crée un curseur
    c.execute("select * from Joueurs;") # on exécute la requête 

    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_data.append((tpl[0], tpl[1], tpl[2])) # on ajoute le tuple à la liste
    
    return L_data


def couleurs_prises_partie(bdd, id_partie):
    """Renvoie une liste des couleurs prises par les joueurs dans la partie.
    1 = rouge; 2 = vert; 3 = jaune; 4 = bleu"""
    c = bdd.cursor()
    c.execute("select couleur from Joueurs_Partie where id_partie = (?);", (id_partie,))
    L_couleurs = []
    for tpl in c.fetchall():
        L_couleurs.append(tpl[0])
    return L_couleurs

def verifier_existence_partie(bdd, id_partie):
    """Vérifie si une partie existe dans la base de données.
    Renvoie un booléen"""
    c = bdd.cursor()
    c.execute("select id_partie from Parties;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            return True
    return False