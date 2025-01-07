def couleurs_prises_partie(bdd, id_partie:str)->list[int]:
    """Renvoie une liste des couleurs prises par les joueurs dans la partie.
    1 = rouge; 2 = vert; 3 = jaune; 4 = bleu
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
    
    Returns:
        list[int] : liste des couleurs prises
    """
    c = bdd.cursor()
    c.execute("select couleur from Joueurs_Partie where id_partie = (?);", (id_partie,))
    L_couleurs = []
    for tpl in c.fetchall():
        L_couleurs.append(tpl[0])

    return L_couleurs

def verifier_existence_partie(bdd, id_partie:str)->bool:
    """Vérifie si une partie existe dans la base de données.

    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        bool : True si la partie existe, False sinon
    """
    c = bdd.cursor()
    c.execute("select id_partie from Parties;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            return True
    return False

def verifier_existence_joueur_partie(bdd, id_partie:str, id_joueur:str)->bool:
    """Vérifie si un joueur existe dans partie donnée.
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        id_joueur : identifiant du joueur

    Returns:
        bool : True si le joueur existe dans la partie (= y joue), False sinon
    """
    c = bdd.cursor()
    c.execute("select id_partie, id_joueur from Joueurs_Partie;")
    for tpl in c.fetchall():
        if tpl[0] == id_partie:
            if tpl[1] == id_joueur:
                return True
    return False

def pieces_posees_joueur(bdd, id_partie:str, id_joueur:str)->list[str]:
    """Renvoie les identifiants des pièces posées par un joueur dans une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        id_joueur : identifiant du joueur

    Returns:
        list[str] : liste des identifiants des pièces posées par le joueur
    """
    c = bdd.cursor()
    c.execute("select id_piece from Pieces where id_partie=(?) and id_joueur=(?) and place=1;", (id_partie, id_joueur))
    L_pieces = []
    for tpl in c.fetchall():
        L_pieces.append(tpl[0])
    return L_pieces


def reconstituer_plateau(bdd, id_partie:str)->list[list[int]]:
    """Reconstitue le plateau de jeu à partir de la base de données
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        list[list[int]] : plateau de jeu reconstruit
    """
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
    """Renvoie l'état du plateau jusqu'à l'indice d'un coup joué
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        n : indice d'un coup

    Returns:
        list[list[int]] : plateau de jeu reconstruit jusqu'à l'indice n
    """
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
    """Renvoie les identifiants des pièces restantes pour un joueur dans une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        id_joueur : identifiant du joueur

    Returns:
        list[str] : liste des identifiants des pièces restantes pour le joueur
    """
    c = bdd.cursor()
    L_pieces_restantes = []
    L_pieces_posees = pieces_posees_joueur(bdd, id_partie, id_joueur)
    for i in range(1, 22):
        if i not in L_pieces_posees:
            L_pieces_restantes.append(i)
    return L_pieces_restantes

def indice_dernier_coup(bdd, id_partie:str)->int:
    """Renvoie l'indice de l'historique du dernier coup joué
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        int : indice du dernier coup joué (maximum de l'historique)
    """
    c = bdd.cursor()
    c.execute("select max(indice) from Historique where id_partie=(?);", (id_partie,))
    indice = c.fetchall()[0][0]
    if indice == None:
        indice = 0
    return indice

def couleur_joueur(bdd, id_partie:str, id_joueur:str)->int:
    """Renvoie la couleur d'un joueur dans une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        id_joueur : identifiant du joueur

    Returns:
        int : couleur du joueur dans cette partie
    """
    c = bdd.cursor()
    c.execute("select couleur from Joueurs_Partie where id_partie=(?) and id_joueur=(?);", (id_partie, id_joueur))
    couleur = c.fetchall()[0][0]
    couleur = int(couleur)
    return couleur

def recuperer_tour_actuel(bdd, id_partie:str) -> int:
    '''Renvoie le numero de la couleur du joueur qui doit jouer
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        
    Returns:
        int : numero de la couleur du joueur qui doit jouer
    '''
    c = bdd.cursor()
    c.execute("select tour_joueur from Parties where id_partie=(?);", (id_partie,))
    num = c.fetchall()[0][0]
    return num


def id_joueur_from_couleur(bdd, id_partie:str, couleur:int)->str:
    """Renvoie l'ID d'un joueur dans une partie en fonction de sa couleur
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        couleur : couleur du joueur

    Returns:
        id_joueur (str) : identifiant du joueur
    """
    c = bdd.cursor()
    c.execute("select id_joueur from Joueurs_Partie where id_partie=(?) and couleur=(?);", (id_partie, couleur))
    id_joueur = c.fetchall()[0][0]
    return id_joueur


def joueurs_partie(bdd, id_partie:str)->list[str]:
    """Renvoie les joueurs d'une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        
        Returns:
        list[str] : liste des identifiants des joueurs
    """
    c = bdd.cursor()
    c.execute("select id_joueur from Joueurs_Partie where id_partie=(?);", (id_partie,))
    id_joueurs = c.fetchall()
    return [i[0] for i in id_joueurs] # on traite les ID pour les renvoyer dans une liste 

def pseudo_joueurs_partie(bdd, id_partie:str)->list[str]:
    """Renvoie les pseudos des joueurs d'une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        
        Returns:
        list[str] : liste des pseudos des joueurs
    """
    c = bdd.cursor()
    c.execute("select pseudo from Joueurs natural join Joueurs_Partie where id_partie=(?);", (id_partie,))
    pseudos = c.fetchall()
    return [i[0] for i in pseudos] # on traite les pseudos pour les renvoyer dans une liste 

def liste_parties_j(bdd, id_joueur:str, online:bool)-> list[str]:
    """Renvoie tous les IDs de chaque partie locale/online où un joueur est présent
    
    Args:
        bdd : base de données SQLite
        id_joueur : identifiant du joueur
        online : 0 pour partie locale, 1 pour partie online

    Returns:
        list[str] : liste des identifiants des parties
    """
    c = bdd.cursor()
    c.execute("SELECT id_partie, difficulte, partie_finie, date FROM Parties WHERE createur=(?) AND online=(?) ORDER BY date DESC; ", (id_joueur, online))
    infos = c.fetchall()
    return infos

def pseudo_joueur(bdd, id_joueur:str)->str:
    """Renvoie le pseudo du joueur en fonction de son ID
    
    Args:
        bdd : base de données SQLite
        id_joueur : identifiant du joueur

    Returns:
        str : pseudo du joueur
    """
    c = bdd.cursor()
    c.execute("SELECT pseudo FROM Joueurs WHERE id_joueur = (?)", (id_joueur,))
    try:
        pseudo = c.fetchall()[0][0]
    except:
        pseudo = "Joueur inconnu"
    return pseudo

def id_joueur_from_pseudo(bdd, pseudo:str)->str:
    """Renvoie l'ID d'un joueur en fonction de son pseudo
    
    Args:
        bdd : base de données SQLite
        pseudo : pseudo du joueur
        
    Returns:
        str : identifiant du joueur
    """
    c = bdd.cursor()
    c.execute("SELECT id_joueur FROM Joueurs WHERE pseudo = (?)", (pseudo,))
    try:
        id_joueur = c.fetchall()[0][0]
    except:
        id_joueur = None
    return id_joueur


def recuperer_mdp(bdd, id_joueur:str)->str:
    """Renvoie le mot de passe du joueur
    Args:
        bdd : base de données SQLite
        id_joueur : identifiant du joueur
    Returns:
        str : mot de passe du joueur
    """
    c = bdd.cursor()
    c.execute("SELECT mot_de_passe FROM Connexion WHERE id_joueur = (?)", (id_joueur,))
    try:
        mdp = c.fetchall()[0][0]
    except:
        return False
    return mdp

def calculer_points_j(bdd, id_partie, id_joueur:int)->int:
    """Renvoie le nombre de points d'un joueur dans une partie.
    -1 points par cube des pièces restantes
    + 15 points si toutes les pièces ont été placées
    + 5 points si la pièce 1 a été placée en dernier
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        id_joueur : identifiant du joueur
        
    Returns:
        int : nombre de points du joueur
    """
    points = 0
    D_malus = {1 : 1, 2 : 2, 3 : 3, 4 : 3, 5 : 4, 6 : 4, 7 : 4, 8 : 4, 9 : 4, 10 : 5, 11 : 5, 12 : 5, 13 : 5, 14 : 5, 15 : 5, 16 : 5, 17 : 5, 18 : 5, 19 : 5, 20 : 5, 21 : 5}
    L_pieces_restantes = pieces_restantes_joueur(bdd, id_partie, id_joueur)
    if len(L_pieces_restantes) == 0:  # toutes les pièces ont été placées
        points += 15
        # vérifier si la pièce 1 a été placée en dernier
        c = bdd.cursor()
        c.execute("select id_piece from Historique where id_partie=(?) and id_joueur=(?) and indice=(SELECT MAX(indice) FROM Historique WHERE id_partie=(?) and id_joueur=(?));", (id_partie, id_joueur, id_partie, id_joueur))
        id_piece = c.fetchall()[0][0]
        if id_piece == 1:
            points += 5
    else:
        for piece in L_pieces_restantes:
            points -= D_malus[piece]
    return points


def createur_partie(bdd, id_partie:str)->str:
    """Renvoie le createur d'une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        str : identifiant du createur
    """
    c = bdd.cursor()
    c.execute("select createur from Parties WHERE id_partie = (?);", (id_partie,))
    a = c.fetchall()
    return a[0][0]

def joue_encore(bdd, id_partie:str, couleur:int)->int:
    """Indique si une couleur est encore en train de jouer

    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        couleur : couleur du joueur

    Returns:
        int : 1 si le joueur joue encore, 0 sinon
    """
    c = bdd.cursor()
    c.execute("select playing from Joueurs_Partie WHERE id_partie = (?) AND couleur = (?);", (id_partie, couleur))
    a = c.fetchall()
    return a[0][0]

def c_jouent_plus(bdd, id_partie:str)->list[int]:
    """Renvoie la liste des couleurs qui ne jouent plus
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        
    Returns:
        list[int] : liste des couleurs qui ne jouent plus
    """
    c = bdd.cursor()
    c.execute("select couleur from Joueurs_Partie WHERE id_partie = (?) AND playing = (?);", (id_partie, 0))
    a = c.fetchall()
    l = []
    for e in a:
        l.append(e[0])
    return l

def recuperer_niveau(bdd, id_joueur:str)->int:
    """Renvoie le niveau d'un joueur
    
    Args:
        bdd : base de données SQLite
        id_joueur : identifiant du joueur
    
    Returns:
        int : niveau du joueur
    """
    c = bdd.cursor()
    c.execute("SELECT niveau FROM Joueurs WHERE id_joueur = (?)", (id_joueur,))
    try:
        niveau = c.fetchall()[0][0]
    except:
        return False
    return niveau

def recuperer_pseudo_local(bdd, id_partie:str, id_joueur:str)->str:
    """Renvoie le pseudo d'un joueur dans une partie locale
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie
        id_joueur : identifiant du joueur

    Returns:
        str : pseudo du joueur dans cette partie locale
    """
    c = bdd.cursor()
    c.execute("SELECT pseudo_local FROM Joueurs_Partie WHERE id_partie=(?) and id_joueur=(?)", (id_partie, id_joueur))
    try:
        pseudo = c.fetchall()[0][0]
    except:
        pseudo = "Joueur inconnu"
    return pseudo

def partie_terminee_ou_pas(bdd, id_partie:str)->bool:
    """Indique si une partie est terminée ou pas
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        bool : True si la partie est terminée, False sinon
    """
    c = bdd.cursor()
    c.execute("SELECT partie_finie FROM Parties WHERE id_partie = (?)", (id_partie,))
    a = c.fetchall()
    b = a[0][0]
    if b == 1:
        return True
    else:
        return False
    
def recuperer_couleur_favorite(bdd, id_joueur:str)->int:
    """Renvoie la couleur favorite d'un joueur
    
    Args:
        bdd : base de données SQLite
        id_joueur : identifiant du joueur

    Returns:
        int : couleur favorite du joueur
    """
    c = bdd.cursor()
    c.execute("SELECT couleur_favorite FROM Connexion WHERE id_joueur=(?)", (id_joueur,))
    try:
        couleur = c.fetchall()[0][0]
    except:
        return 2  # vert par défaut car tout le monde doit aimer le vert
    return couleur

def recuperer_liste_couleurs_ia(bdd, id_partie:str)->list[int]:
    """Renvoie la liste des couleurs des IA dans une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        list[int] : liste des couleurs des IA
    """
    c = bdd.cursor()
    c.execute("SELECT couleur FROM Joueurs_Partie AS JP INNER JOIN Joueurs AS J ON J.id_joueur = JP.id_joueur WHERE id_partie=(?) AND bot= 1", (id_partie,))
    a = c.fetchall()
    l = []
    for e in a:
        l.append(e[0])
    return l

def recuperer_difficulte(bdd, id_partie:str)->int:
    """Renvoie la difficulté d'une partie
    
    Args:
        bdd : base de données SQLite
        id_partie : identifiant de la partie

    Returns:
        int : difficulté de la partie
    """
    c = bdd.cursor()
    c.execute("SELECT difficulte FROM Parties WHERE id_partie=(?)", (id_partie,))
    a = c.fetchall()
    return a[0][0]

def recuperer_pseudos_ia_partie(bdd, id_partie):
    """Renvoie la liste des pseudos des IA dans une partie"""
    c = bdd.cursor()
    c.execute("SELECT pseudo FROM Joueurs_Partie AS JP INNER JOIN Joueurs AS J ON J.id_joueur = JP.id_joueur WHERE id_partie=(?) AND bot= 1", (id_partie,))
    a = c.fetchall()
    l = []
    for e in a:
        l.append(e[0])
    return l
