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


def couleurs_prises_partie(bdd, id_partie:str)->list[int]:
    """Renvoie une liste des couleurs prises par les joueurs dans la partie.
    1 = rouge; 2 = vert; 3 = jaune; 4 = bleu"""
    c = bdd.cursor()
    c.execute("select couleur from Joueurs_Partie where id_partie = (?);", (id_partie,))
    L_couleurs = []
    for tpl in c.fetchall():
        L_couleurs.append(tpl[0])
    return L_couleurs

def verifier_existence_partie(bdd, id_partie:str)->bool:
    """Vérifie si une partie existe dans la base de données.
    Renvoie un booléen"""
    c = bdd.cursor()
    c.execute("select id_partie from Parties;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            return True
    return False

def pieces_posees_joueur(bdd, id_partie:str, id_joueur:str)->list[str]:
    """Renvoie les identifiants des pièces posées par un joueur dans une partie"""
    c = bdd.cursor()
    c.execute("select id_piece from Pieces where id_partie=(?) and id_joueur=(?) and place=1;", (id_partie, id_joueur))
    L_pieces = []
    for tpl in c.fetchall():
        L_pieces.append(tpl[0])
    return L_pieces


def reconstituer_plateau(bdd, id_partie:str)->list[list[int]]:
    """Reconstitue le plateau de jeu à partir de la base de données"""
    plateau = [[0 for _ in range(20)] for _ in range(20)]
    c = bdd.cursor()
    # récupérer la couleur de chaque joueur
    c.execute("select id_joueur, couleur from Joueurs_Partie where id_partie=(?);", (id_partie,))
    D_couleurs = {}
    for tpl in c.fetchall():
        D_couleurs[tpl[0]] = tpl[1]
    # récupérer les cases du plateau où sont les pièces
    c.execute("select x, y, id_joueur from Plateau where id_partie=(?);", (id_partie,))
    for tpl in c.fetchall():
        x, y, joueur = tpl
        plateau[y][x] = D_couleurs[joueur]
    return plateau