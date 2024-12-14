def affichage(bdd):
    """
    affichage du contenu de la base de données pour le debuggage
    """
    L_joueurs = []
    c = bdd.cursor() # on crée un curseur
    c.execute("select * from Joueurs;") # on exécute la requête 

    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_joueurs.append((tpl[0], tpl[1], tpl[2], tpl[3])) # on ajoute le tuple à la liste
    
    L_parties = []
    c.execute("select * from Parties;") # on exécute la requête
    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_parties.append((tpl[0], tpl[1], tpl[2], tpl[3], tpl[4], tpl[5])) # on ajoute le tuple à la liste
    
    L_joueurs_partie = []
    c.execute("select * from Joueurs_Partie;") # on exécute la requête
    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_joueurs_partie.append((tpl[0], tpl[1], tpl[2])) # on ajoute le tuple à la liste

    L_plateau = []
    c.execute("select * from Plateau;") # on exécute la requête
    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_plateau.append((tpl[0], tpl[1], tpl[2], tpl[3], tpl[4])) # on ajoute le tuple à la liste
    
    L_pieces = []
    c.execute("select * from Pieces;") # on exécute la requête
    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_pieces.append((tpl[0], tpl[1], tpl[2], tpl[3], tpl[4], tpl[5])) # on ajoute le tuple à la liste
    
    L_historique = []
    c.execute("select * from Historique;") # on exécute la requête
    for tpl in c.fetchall(): # on parcours les tuples résultat 1 par 1
        L_historique.append((tpl[0], tpl[1], tpl[2], tpl[3])) # on ajoute le tuple à la liste
    
    
    
    return "Joueurs : " + str (L_joueurs) + "\n" + "Parties : " + str(L_parties) + "\n" + "Joueurs_Partie : " + str(L_joueurs_partie) + "\n" + "Plateau : " + str(L_plateau) + "\n" + "Pieces : " + str(L_pieces) + "\n" + "Historique : " + str(L_historique)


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

def verifier_existence_joueur_partie(bdd, id_partie:str, id_joueur:str)->bool:
    """Vérifie si un joueur existe dans partie donnée.
    Renvoie un booléen"""
    c = bdd.cursor()
    c.execute("select id_partie, id_joueur from Joueurs_Partie;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            if tpl[1] == id_joueur:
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


def etat_plateau_jusque(bdd, id_partie:str, n:int)->list[list[int]]:
    """Renvoie l'état du plateau jusqu'à l'indice d'un coup joué"""
    plateau = [[0 for _ in range(20)] for _ in range(20)]
    c = bdd.cursor()
    # récupérer la couleur de chaque joueur
    c.execute("select id_joueur, couleur from Joueurs_Partie where id_partie=(?);", (id_partie,))
    D_couleurs = {}
    for tpl in c.fetchall():
        D_couleurs[tpl[0]] = tpl[1]
    # récupérer les cases du plateau où sont les pièces
    c.execute("select x, y, P.id_joueur from Plateau as P inner join Historique as H on P.id_partie = H.id_partie and P.id_piece = H.id_piece and P.id_joueur = H.id_joueur where P.id_partie=(?) and indice<=(?);", (id_partie,n))
    for tpl in c.fetchall():
        x, y, joueur = tpl
        plateau[y][x] = D_couleurs[joueur]
    return plateau

def pieces_restantes_joueur(bdd, id_partie:str, id_joueur:str)->list[str]:
    """Renvoie les identifiants des pièces restantes pour un joueur dans une partie"""
    c = bdd.cursor()
    L_pieces_restantes = []
    L_pieces_posees = pieces_posees_joueur(bdd, id_partie, id_joueur)
    for i in range(1, 22):
        if i not in L_pieces_posees:
            L_pieces_restantes.append(i)
    return L_pieces_restantes

def indice_dernier_coup(bdd, id_partie:str)->int:
    """Renvoie l'indice de l'historique du dernier coup joué"""
    # mise à jour de l'historique
    c = bdd.cursor()
    c.execute("select max(indice) from Historique where id_partie=(?);", (id_partie,))
    indice = c.fetchall()[0][0]
    if indice == None:
        indice = 0
    return indice

def couleur_joueur(bdd, id_partie:str, id_joueur:str)->int:
    """Renvoie la couleur d'un joueur dans une partie"""
    c = bdd.cursor()
    c.execute("select couleur from Joueurs_Partie where id_partie=(?) and id_joueur=(?);", (id_partie, id_joueur))
    couleur = c.fetchall()[0][0]
    couleur = int(couleur)
    return couleur

def tour_actuel(bdd, id_partie:str) -> int:
    '''Renvoie le numero de la couleur du joueur qui doit jouer'''
    c = bdd.cursor()
    c.execute("select tour_joueur from Parties where id_partie=(?);", (id_partie,))
    num = c.fetchall()[0][0]
    return num


def id_joueur_from_couleur(bdd, id_partie:str, couleur:int)->set:
    """Renvoie l'ID d'un joueur dans une partie en fonction de sa couleur"""
    c = bdd.cursor()
    c.execute("select id_joueur from Joueurs_Partie where id_partie=(?) and couleur=(?);", (id_partie, couleur))
    id_joueur = c.fetchall()[0][0]
    return id_joueur


def joueurs_partie(bdd, id_partie:str)->list[str]:
    """Renvoie les joueurs d'une partie"""
    c = bdd.cursor()
    c.execute("select id_joueur from Joueurs_Partie where id_partie=(?);", (id_partie,))
    id_joueurs = c.fetchall()
    return [i[0] for i in id_joueurs] #on traite les ID pour les renvoyer dans une liste 


def liste_parties_j(bdd, id_joueur, online)-> list[str]:
    """Renvoie tous les IDs de chaque partie locale/online où un joueur est présent"""
    c = bdd.cursor()
    c.execute("SELECT P.id_partie FROM Parties AS P INNER JOIN Joueurs_Partie AS J ON J.id_partie = P.id_partie WHERE id_joueur=(?) AND online=(?) ORDER BY date DESC; ", (id_joueur, online))
    game_id = c.fetchall()
    print(game_id, id_joueur, online)
    return [i[0] for i in game_id]

def pseudo_joueur(bdd, id_joueur):
    """Renvoie le pseudo du joueur"""
    c = bdd.cursor()
    c.execute("SELECT pseudo FROM Joueurs WHERE id_joueur = (?)", (id_joueur,))
    try:
        pseudo = c.fetchall()[0][0]
    except:
        pseudo = "Joueur inconnu"
    return pseudo


def recuperer_mdp(bdd, id_joueur):
    """Renvoie le mot de passe du joueur"""
    c = bdd.cursor()
    c.execute("SELECT mot_de_passe FROM Connexion WHERE id_joueur = (?)", (id_joueur,))
    try:
        mdp = c.fetchall()[0][0]
    except:
        return False
    return mdp
