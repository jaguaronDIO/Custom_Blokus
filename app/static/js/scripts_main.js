//déclaration des variables
let is_keep = [false, -1]; // stocke la pièce sélectionnée vaut [false, -1] quand aucune pièce sélectionnée
let orientationPiece = 0; // stocke l'orientation des pièces
let element; // stocke la case ou se trouve la souris lors d'une preview
let tour_joueur = 1; // tour du joueur de 1 à 4
let symétrie = 0; // état de la symétrie 0 à 1
let bool_animation = true; // état de l'animation de rotation du plateau
let etat_preview = true; // état de la preview des images des pièces
let joueurs_fin = []; // stocke les joueurs ayant fini de jouer
let IA_active = false; // état de l'IA : true si active, false sinon (vrai joueur)

//chargement de la page
document.addEventListener('DOMContentLoaded', function() {
  load();
});

//controles
document.addEventListener("keypress", clavier); // lorsqu'une touche est pressée appelle clavier
document.addEventListener("click", deselect); // lorsqu'on clique appelle deselect
document.addEventListener("wheel", rotate); // lorqu'on fait rouler la molette appelle rotate
document.addEventListener("mousemove", updatePiecePreview); // lorsqu'on bouge la souris appelle updatePiecePreview
document.addEventListener("auxclick", function(event) {  // lorsqu'on clique avec le bouton du milieu appelle sym
  if (event.button === 1) {
    sym();
  }
});


function load(){
  //recupere l'etat de la partie et met a jour la page 
  $.ajax({
    url: "/couleur_jouent_plus",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      joueurs_fin = response;
    },
  });
  $.ajax({
    url: "/tour",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      IA_active = response[0];
      tour_joueur = response[1];
      rotate_board_initial();
      chargement_joueurs();
    },
  });
  $.ajax({
    url: "/recuperer_piece",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      pj1 = response[0];
      pj2 = response[1];
      pj3 = response[2];
      pj4 = response[3];
      updatePieces(pj1, pj2, pj3, pj4);
    },
  });
  MaJTourJoueurPseudo();
  back();
}


function rotate() {
  // fait tourner une pièce de 90°
  if (orientationPiece == 3) {
    orientationPiece = 0;
  } else {
    orientationPiece = orientationPiece + 1;
  }
  preview(element);
}

function sym() {
  if (symétrie == 1) {
    symétrie = 0;
  } else {
    symétrie = symétrie + 1;
  }
  preview(element);
}

function clavier(x) {
  // s'occupe de ce qu'il se passe lorsqu'une touche est pressée
  let key = x.key;
  if (key == "r" || key == "R") {
    rotate();
  } else if (key == "s" || key == "S") {
    sym();
  }
}

function rotate_board_initial() {
  // fait tourner le plateau et plateau_css au chargement
  if (bool_animation === false) {
    return;
  }
  if (tour_joueur == 1) {
    plateau_css.style.transform = "rotate(0deg)";
  } else if (tour_joueur == 2) {
    plateau_css.style.transform = "rotate(90deg)";
  } else if (tour_joueur == 3) {
    plateau_css.style.transform = "rotate(180deg)";
  } else {
    plateau_css.style.transform = "rotate(270deg)";
  }
}

function rotate_board() {
  // fait tourner le plateau et plateau_css (bords du plateau)
  if (bool_animation === false) {
    return;
  }
  else {
    let RotationPlateau = parseInt(plateau_css.style.transform.replace('rotate(', '').replace('deg)', '')) || 0;  // récupère la valeur actuelle de la rotation (et prend 0 en cas d'échec)
    let NouvelleRotation = RotationPlateau + 90;
    plateau_css.style.transform = `rotate(${NouvelleRotation}deg)`;
  }
}

function mode_animation() {
  // change l'état de l'animation
  if (bool_animation) {
    bool_animation = false;
    plateau_css.style.transition = 'none';  // enlève la transition pour éviter que le plateau fasse mal aux yeux
    bouton_rotation.style.backgroundColor = "#d13434";
    plateau_css.style.transform = "rotate(0deg)";
  } else {
    plateau_css.style.transition = 'transform 0.75s ease-in-out';
    bool_animation = true;
    bouton_rotation.style.backgroundColor = "#4CAF50";
    // remet le plateau à la rotation actuelle
    let RotationPlateau = (tour_joueur-1) * 90;
    plateau_css.style.transform = `rotate(${RotationPlateau}deg)`;
  }
}

function MaJTour_bdd() {
  $.ajax({
    url: "/MaJTour_bdd",
    type: "POST",
    data: JSON.stringify({ tour_joueur }),
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
    },
  });
}

function verification_joueur_ou_ia(){
  $.ajax({
    url: "/tour",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      IA_active = response[0];
      tour_joueur = response[1];
    },
  }).done(function() {  // bien attendre la fin de la requête pour recharger le jeu
    chargement_joueurs();
  });
}


function changement_joueurs() {
  // passe au joueur suivant et place les pièces au bon endroit

  if (tour_joueur == 4) {  // reprise au 1er joueur
    tour_joueur = 1;
  } else {
    tour_joueur = tour_joueur + 1;
  }

  rotate_board();

  if (joueurs_fin.length === 4) {  // si la liste contient les 4 joueurs, fin de partie
    return;
  }

  if (joueurs_fin.includes(tour_joueur)) {  // si le joueur a fini de jouer on saute son tour
    changement_joueurs();
  }
  else {
    MaJTour_bdd();
    verification_joueur_ou_ia();
  }
}

function chargement_joueurs() {
  // place les pièces au bon endroit et on met à jour les infos
  if (tour_joueur == 1) {  // au rouge de jouer
    jv.className = "joueur-suivant";
    if (IA_active) {
      jr.className = "IA_active";
    }
    else {
      jr.className = "joueur-actif";
    }
    jj.className = "joueur-attente-1";
    jb.className = "joueur-attente-2";

  } else if (tour_joueur == 2) {  // au vert de jouer
    jj.className = "joueur-suivant";
    if (IA_active) {
      jv.className = "IA_active";
    }
    else {
      jv.className = "joueur-actif";
    }
    jb.className = "joueur-attente-1";
    jr.className = "joueur-attente-2";

  } else if (tour_joueur == 3) {  // au jaune de jouer
    jb.className = "joueur-suivant";
    if (IA_active) {
      jj.className = "IA_active";
    }
    else {
      jj.className = "joueur-actif";
    }
    jr.className = "joueur-attente-1";
    jv.className = "joueur-attente-2";

  } else {  // au bleu de jouer
    jr.className = "joueur-suivant";
    if (IA_active) {
      jb.className = "IA_active";
    }
    else {
      jb.className = "joueur-actif";
    }
    jv.className = "joueur-attente-1";
    jj.className = "joueur-attente-2";
  }  

  // indique les joueurs ayant fini de jouer
  if (joueurs_fin.includes(1)) {
    finjr.style.display = "block";
  }
  if (joueurs_fin.includes(2)) {
    finjv.style.display = "block";
  }
  if (joueurs_fin.includes(3)) {
    finjj.style.display = "block";
  }
  if (joueurs_fin.includes(4)) {
    finjb.style.display = "block";
  }

  MaJTourJoueurPseudo();
  if (IA_active) {
    jouer_coup_ia();
  }
}


function jouer_coup_ia() {
  // fait jouer l'IA
  $.ajax({
    url: "/jouer_coup_ia",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      if (response.passer_tour == true) {
        finir_tour();
        return;
      }
      if (!response.bool) {
        alert("L'IA a rencontré un problème.");
      }
      updateBoard(response.tab);
      updatePieces(response.pj1, response.pj2, response.pj3, response.pj4);
      setTimeout(changement_joueurs, 1000);  // délai pour éviter les bugs lorsque le calul du coup est trop rapide
    },
  });
}

function deselect(x) {
  // déselectionne la pièce selectionnée si on clique ailleurs que sur une pièce
  if (
    x.target.className != "img-responsive" &&
    x.target.className != "pièce-joueur" &&
    x.button != 1
  ) {
    is_keep = [false, -1];
  }
}

function keep(x) {
  // selectionne une pièce et prend sa géométrie par défaut en fonction de la rotation du plateau
  if (bool_animation) {
    if (tour_joueur == 1) {
      orientationPiece = 0;
    } else if (tour_joueur == 2) {
      orientationPiece = 3;
    } else if (tour_joueur == 3) {
      orientationPiece = 2;
    } else {
      orientationPiece = 1;
    }
  }
  else {
    orientationPiece = 0;
  }
  symétrie = 0;
  x.focus();
  is_keep = [true, x.id];
}

function placer(x) {
  // place une pièce sélectionnée
  if (is_keep[0]) {
    piece = [is_keep[1], x.id, orientationPiece, symétrie];
    $.ajax({
      url: "/placer",
      type: "POST",
      contentType: "application/json;charset=UTF-8",
      data: JSON.stringify({ piece }),
      success: function (response) {
        if (response.fin_partie == true) {
          finir_tour();
          return;
        }
        updateBoard(response.tab);
        if (!response.bool) {
          alert("Vous ne pouvez pas placer cette pièce ici.");
        }
        else{
          changement_joueurs();
          updatePieces(response.pj1, response.pj2, response.pj3, response.pj4);
        }
      },
    });
  }
}

function preview(x) {
  // fait la preview d'un pièce sélectionnée
  if (is_keep[0]) {
    element = x;
    piece = [is_keep[1], x.id, orientationPiece, symétrie];
    $.ajax({
      url: "/preview",
      type: "POST",
      contentType: "application/json;charset=UTF-8",
      data: JSON.stringify({ piece }),
      success: function (response) {
        if (response.bool) {
          updateBoard(response.tab);
          etat_preview = false;
        } else {
          back();
        }
      },
    });
  }
}

function back() {
  // retourne à l'état d'avant la preview
  etat_preview = true;
  $.ajax({
    url: "/back",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      updateBoard(response.tab);
    },
  });
}

function MaJTourJoueurPseudo() {
  // met à jour le pseudo du joueur actuel
  $.ajax({
    url: "/pseudo_tour_actuel",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      const pseudo = response[0];
      const couleur = response[1];
      const joueur_actuel_nom = document.getElementById("joueur_actuel_nom");
      joueur_actuel_nom.textContent = pseudo;
      joueur_actuel_nom.className = couleur;
    },
  });
}

function updateBoard(tab) {
  // met à jour le plateau de jeu
  for (let i = 0; i < 20; i++) {
    for (let j = 0; j < 20; j++) {
      let cell = document.getElementById(
        "(".concat(i.toString(), ", ", j.toString(), ")")
      );
      if (cell) {
        if (tab[i][j] === 0) {
          cell.style.backgroundColor = "white";
        } else if (tab[i][j] === 1) {
          cell.style.backgroundColor = "red";
        } else if (tab[i][j] === 2) {
          cell.style.backgroundColor = "green";
        } else if (tab[i][j] === 3) {
          cell.style.backgroundColor = "rgb(218, 218, 79)";
        } else if (tab[i][j] === 4) {
          cell.style.backgroundColor = "blue";
        } else if (tab[i][j] === -1) {
          cell.style.backgroundColor = "black";
        }
      }
    }
  }  
}

function updatePieces(pj1, pj2, pj3, pj4) {
  // met à jour les pièces des joueurs en masquant celles déjà utilisées
  var pieceUsedJ1 = Array.from({ length: 21 }, (_, i) => i + 1);
  var pieceUsedJ2 = Array.from({ length: 21 }, (_, i) => i + 1);
  var pieceUsedJ3 = Array.from({ length: 21 }, (_, i) => i + 1);
  var pieceUsedJ4 = Array.from({ length: 21 }, (_, i) => i + 1);

  pieceUsedJ1 = pieceUsedJ1.filter(num => !pj1.includes(num));
  pieceUsedJ1.forEach(element => {
    var p = document.getElementById("r" + element);
    if (p) {
      p.classList.add("hidden");
    }
  });

  pieceUsedJ2 = pieceUsedJ2.filter(num => !pj2.includes(num));
  pieceUsedJ2.forEach(element => {
    var p = document.getElementById("v" + element);
    if (p) {
      p.classList.add("hidden");
    }
  });

  pieceUsedJ3 = pieceUsedJ3.filter(num => !pj3.includes(num));
  pieceUsedJ3.forEach(element => {
    var p = document.getElementById("j" + element);
    if (p) {
      p.classList.add("hidden");
    }
  });

  pieceUsedJ4 = pieceUsedJ4.filter(num => !pj4.includes(num));
  pieceUsedJ4.forEach(element => {
    var p = document.getElementById("b" + element);
    if (p) {
      p.classList.add("hidden");
    }
  });
}

function restorePieces(pj1, pj2, pj3, pj4) {
  // remet les pièces des joueurs non utilisées
  const prefixes = ["r", "v", "j", "b"];
  [pj1, pj2, pj3, pj4].forEach((pieces, index) => {
    pieces.forEach(element => {
      const p = document.getElementById(prefixes[index] + element);
      if (p) {
        p.classList.remove("hidden");
      }
    });
  });
}

function annuler_dernier_coup() {
  // annule le dernier coup
  if (IA_active) {
    alert("Une IA est en train de réfléchir, ne gâchez pas ses plans.");
    return;
  }
  $.ajax({
    url: "/annuler_dernier_coup",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      updateBoard(response.tab);
      restorePieces(response.pj1, response.pj2, response.pj3, response.pj4);
      if (response.reussite == false) {
        alert(response.message);
      }
    },
  }).done(function() {  // bien attendre la fin de la requête pour recharger le jeu
    load();
  });
}

function updatePiecePreview(event) {
  // affiche la pièce sélectionnée en preview
  const piecePreview = document.getElementById("piece-preview");
  if (is_keep[0] && etat_preview) {
    const pieceId = is_keep[1];
    const pieceElement = document.getElementById(pieceId);
    if (pieceElement) {
      const imgSrc = pieceElement.querySelector("img").src;
      piecePreview.src = imgSrc;
      // récupère l'orientation du plateau
      let RotationPlateau = parseInt(plateau_css.style.transform.replace('rotate(', '').replace('deg)', '')) || 0;
      RotationPlateau = RotationPlateau % 360;

      // applique la rotation et la symétrie à l'image
      let transformString = '';
      if (symétrie === 1 && (RotationPlateau === 0 || RotationPlateau === 180)) {
        transformString += " scaleX(-1)";
      }
      if (symétrie === 1 && (RotationPlateau === 90 || RotationPlateau === 270)) {
        transformString += " scaleY(-1)";
      }
      transformString += `rotate(${(orientationPiece) * 90 + RotationPlateau}deg)`;
      

      piecePreview.style.transform = transformString;
      
      // position de l'image par rapport à la souris, dépend de l'orientation du plateau
      if (RotationPlateau == 0) {
        piecePreview.style.left = (event.pageX - 0) + "px";
        piecePreview.style.top = (event.pageY - 30) + "px";
        
      }
      else if (RotationPlateau == 90) {
        piecePreview.style.left = (event.pageX - 80) + "px";
        piecePreview.style.top = (event.pageY - 30) + "px";
      }
      else if (RotationPlateau == 180) {
        piecePreview.style.left = (event.pageX - 90) + "px";
        piecePreview.style.top = (event.pageY - 90) + "px";
      }
      else {
        piecePreview.style.left = (event.pageX - 10) + "px";
        piecePreview.style.top = (event.pageY - 70) + "px";
      }
      piecePreview.classList.remove("hidden");
    }
  } else {
    piecePreview.classList.add("hidden");
  }
}

function finir_tour() {
  // Passe au joueur suivant et l'ajoute dans la liste des joueurs dont les prochains tours seront sautés
  joueurs_fin.push(tour_joueur);
  $.ajax({
    url: "/stop_jeu",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    data: JSON.stringify({ tour_joueur }),
    success: function (response) {
      if (response.fin_partie == true) {
        redirection_fin_de_partie();
        return;
      }
    },
  });
  setTimeout(changement_joueurs, 100);  // délai pour éviter les bugs lorsque le calul du coup est trop rapide
}

function finir_tour_humain() {
  // Verifie si une ia est en train de jouer
  if (IA_active) {
    alert("Vous ne pouvez pas décider à la place de l'IA :)");
    return;
  }
  finir_tour();
}

function redirection_fin_de_partie() {
  // Fin de la partie
  window.location.replace('/fin_de_partie');;
}