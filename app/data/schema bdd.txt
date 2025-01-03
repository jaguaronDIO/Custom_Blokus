CREATE TABLE IF NOT EXISTS "Joueurs" (
    "id_joueur" TEXT PRIMARY KEY NOT NULL,
    "pseudo" TEXT NOT NULL,
    "niveau" INTEGER,
    "bot" INTEGER NOT NULL,
    CONSTRAINT "bool_bot" CHECK (bot IN (0,1))
);

CREATE TABLE IF NOT EXISTS "Historique" (
    "id_partie" TEXT NOT NULL,
    "id_piece" INTEGER NOT NULL,
    "id_joueur" TEXT NOT NULL,
    "indice" INTEGER NOT NULL,
    PRIMARY KEY("id_piece", "id_joueur", "id_partie"),
    CONSTRAINT "nb_piece" CHECK (id_piece BETWEEN 1 AND 21),
    CONSTRAINT "indice_positif" CHECK (indice >= 0),
    FOREIGN KEY (id_joueur) REFERENCES Joueurs(id_joueur),
    FOREIGN KEY (id_partie) REFERENCES Parties(id_partie)
);

CREATE TABLE IF NOT EXISTS "Joueurs_Partie" (
    "id_partie" TEXT NOT NULL,
    "id_joueur" TEXT NOT NULL,
    "couleur" INTEGER NOT NULL,
    "playing" INTEGER NOT NULL,
    "pseudo_local" TEXT NOT NULL,
    CONSTRAINT "informations_joueur_pk" PRIMARY KEY("id_partie", "id_joueur"),
    CONSTRAINT "nb_couleur" CHECK (couleur BETWEEN 1 AND 4),
    CONSTRAINT "bool_playing" CHECK (playing IN (0,1)),
    FOREIGN KEY (id_joueur) REFERENCES Joueurs(id_joueur),
    FOREIGN KEY (id_partie) REFERENCES Parties(id_partie)
);

CREATE TABLE IF NOT EXISTS "Parties" (
    "id_partie" TEXT NOT NULL,
    "partie_finie" INTEGER NOT NULL,
    "tour_joueur" INTEGER NOT NULL,
    "date" DATE NOT NULL,
    "difficulte" INTEGER NOT NULL DEFAULT 0,
    "online" INTEGER NOT NULL DEFAULT 0,
    "createur" TEXT NOT NULL,
    CONSTRAINT "parties_pk" PRIMARY KEY("id_partie"),
    CONSTRAINT "bool_partie" CHECK (partie_finie IN (0,1)),
    CONSTRAINT "type_difficulte" CHECK (difficulte IN (0,1,2,3)),
    CONSTRAINT "bool_online" CHECK (online IN (0,1)),
    CONSTRAINT "nb_joueur" CHECK (tour_joueur BETWEEN 1 AND 4)
);

CREATE TABLE IF NOT EXISTS "Pieces" (
    "id_partie" TEXT NOT NULL,
    "id_piece" INTEGER NOT NULL,
    "id_joueur" TEXT NOT NULL,
    "orientation" INTEGER,
    "symetrie" INTEGER,
    "place" INTEGER NOT NULL,
    PRIMARY KEY("id_piece", "id_joueur", "id_partie"),
    CONSTRAINT "nb_pieces" CHECK (id_piece BETWEEN 1 AND 21),
    CONSTRAINT "orientation_possible" CHECK (orientation IN (0,1,2,3)),
    CONSTRAINT "symetrie_possible" CHECK (symetrie IN (0,1)),
    CONSTRAINT "bool_place" CHECK (place IN (0,1)),
    FOREIGN KEY (id_joueur) REFERENCES Joueurs(id_joueur),
    FOREIGN KEY (id_partie) REFERENCES Parties(id_partie)
);

CREATE TABLE IF NOT EXISTS "Plateau" (
    "id_partie" TEXT NOT NULL,
    "x" INTEGER NOT NULL,
    "y" INTEGER NOT NULL,
    "id_piece" INTEGER NOT NULL,
    "id_joueur" TEXT NOT NULL,
    PRIMARY KEY("id_partie", "x", "y"),
    CONSTRAINT "lenght_x" CHECK (x BETWEEN 0 AND 19),
    CONSTRAINT "lenght_y" CHECK (y BETWEEN 0 AND 19),
    CONSTRAINT "nb_pieces" CHECK (id_piece BETWEEN 1 AND 21),
    FOREIGN KEY (id_partie) REFERENCES Parties(id_partie),
    FOREIGN KEY (id_joueur) REFERENCES Joueurs(id_joueur),
    FOREIGN KEY (id_piece) REFERENCES Pieces(id_piece)
);

CREATE TABLE IF NOT EXISTS "Connexion" (
    "id_joueur" TEXT NOT NULL,
    "mot_de_passe" TEXT NOT NULL,
    "date_inscription" DATE NOT NULL,
    "couleur_favorite" INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT "id_joueur_pk" PRIMARY KEY("id_joueur"),
    FOREIGN KEY (id_joueur) REFERENCES Joueurs(id_joueur),
    CONSTRAINT "couleur_favorite" CHECK (couleur_favorite IN (1,2,3,4))
);
