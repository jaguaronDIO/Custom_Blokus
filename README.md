# Projet PPII - Semestre S5

## Table des matières
1. [Introduction](#introduction)
2. [Membres du groupe](#membres-du-groupe)
3. [Description du projet](#description-du-projet)
4. [Prérequis](#prérequis)
5. [Installation](#installation)
6. [Exécution](#exécution)

---

## Introduction

Bienvenue dans le projet **PPII - Semestre S5**. Ce projet est réalisé dans le cadre du semestre 5 pour l'unité PPII. Vous trouverez ici toutes les informations nécessaires pour comprendre, installer, et exécuter le projet.


## Membres du groupe

- **Léo Basin** - [leo.basin@telecomnancy.eu](mailto:leo.basin@telecomnancy.eu)
- **Rémi Ferrato** - [remi.ferrato@telecomnancy.eu](mailto:remi.ferrato@telecomnancy.eu)
- **Alexis Godard** - [alexis.godard@telecomnancy.eu](mailto:alexis.godard@telecomnancy.eu)
- **Nathael Panel-Roques** - [nathael.panel-roques@telecomnancy.eu](mailto:nathael.panel-roques@telecomnancy.eum)



## Description du projet

- **Sujet :** Réaliser le jeu de société Blokus sous forme d'application web.
- **Objectifs :** Implémentation de structures de base et d'algorithmes avancés et application pratique des connaissances en base de données et programmation Web.
- **Technologies utilisées :** Flask, Web Socket, Jacascript, SQLite3


## Prérequis

- **Langage(s) :** Ex. Python 3.10, Javascript
- **Frameworks :** Ex. Flask, Jquery, Jinja2
- **Dépendances :**  
  - Dépendences python : Voir le fichier `requirements.txt`. 
  - Dépendances Javascript : SocketIO

## Installation


### Étapes générales :

1. Clonez ce dépôt :
   ```bash
   git clone https://gibson.telecomnancy.univ-lorraine.fr/projets/2425/ppii-s5/grp12
   cd grp12
   ```

2. Créez un environnement python virtuel 
    ```bash
    python3 -m venv venv
    ```

3. Activez l'environnement
    ```bash
    source venv/bin/activate
    ```
    Sous windows :
    ```bash
    .\venv\Scripts\activate
    ```

4. Allez dans le dossier `app`
    ```bash
    cd app
    ```
    
5. Ajoutez les variables d'environnement dans un fichier .env   
    Exemple (app/.env):
    ```
    IP=127.0.0.1
    PORT=5000
    SECRET=VOTRE_SECRET
    HOST=0.0.0.0
    DEBUG=False
    ```

6. Revenez à la racine 
    ```bash
    cd ..
    ```

7. Installez les dépendances pythons :
    ```bash
    pip install -r requirements.txt
    ```



## Exécution

1. Pour lancer l'application :

    ```bash
    python3 app/app.py
    ```

2. Depuis un navigateur, accèder à l'adresse du serveur (indiquée dans le .env créé à l'étape 5 )

    Exemple ( http://ip:port ) :
    ```
    http://127.0.0.1:5000
    ```

## Autre

1. Pour réinitialiser la base de données, lancez le script reinitialisation_bdd.py :

    ```bash
    python3 app/reinitialisation_bdd.py
    ```


