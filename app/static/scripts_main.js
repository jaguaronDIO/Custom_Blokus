let is_keep = [false, -1]; // stocke la pièce sélectionnée vaut [false, -1] quand aucune pièce sélectionnée
let orientation = 0; // stocke l'orientation des pièces
let element; // stocke la case ou se trouve la souris lors d'une preview
let tour_joueur = 0; // tour du joueur de 0 à 3
let symétrie = 0; // état de la symétrie 0 à 2

document.addEventListener("keypress", clavier); // lorsqu'une touche est préssée appelle clavier
document.addEventListener("click", deselect); // lorsqu'on click appelle deselect
document.addEventListener("wheel", rotate); // lorqu'on fait rouler la molette appelle rotate

function rotate() {
  // fais tourner une pièce en faisant rouler la molette
  if (orientation == 3) {
    orientation = 0;
  } else {
    orientation = orientation + 1;
  }
  preview(element);
}

function desactive_piece(piece) {
  // fais disparaitre une pièce et la désactive (le joueur ne pourra plus la jouer)
  piece.style.visibility = "hidden";
}

function sym() {
  if (symétrie == 2) {
    symétrie = 0;
  } else {
    symétrie = symétrie + 1;
  }
  preview(element);
}

function clavier(x) {
  // s'occupe de tout ce qui touche au clavier
  let key = x.key;
  if (key == "n" || key == "N") {
    if (tour_joueur == 3) {
      tour_joueur = 0;
    } else {
      tour_joueur = tour_joueur + 1;
    }
    rotate_board();
    changement_joueurs();
  } else if (key == "r" || key == "R") {
    rotate();
  } else if (key == "s" || key == "S") {
    sym();
  }
}

function rotate_board() {
  // fais tourner le plateau
  if (tour_joueur == 0) {
    plateau.style.rotate = "0deg";
  } else if (tour_joueur == 1) {
    plateau.style.rotate = "90deg";
  } else if (tour_joueur == 2) {
    plateau.style.rotate = "180deg";
  } else {
    plateau.style.rotate = "270deg";
  }
}

function changement_joueurs() {
  // change de joueur qui peut jouer
  if (tour_joueur == 0) {
    jv.className = "joueur-suivant";
    jr.className = "joueur-actif";
    jj.className = "joueur-attente-1";
    jb.className = "joueur-attente-2";
  } else if (tour_joueur == 1) {
    jb.className = "joueur-suivant";
    jv.className = "joueur-actif";
    jr.className = "joueur-attente-1";
    jj.className = "joueur-attente-2";
  } else if (tour_joueur == 2) {
    jj.className = "joueur-suivant";
    jb.className = "joueur-actif";
    jv.className = "joueur-attente-1";
    jr.className = "joueur-attente-2";
  } else {
    jr.className = "joueur-suivant";
    jj.className = "joueur-actif";
    jb.className = "joueur-attente-1";
    jv.className = "joueur-attente-2";
  }
}

function deselect(x) {
  // déselectionne la pièce selectionnée si on click ailleur que sur une pièce
  if (
    x.target.className != "img-responsive" &&
    x.target.className != "pièce-joueur"
  ) {
    is_keep = [false, -1];
  }
}

function keep(x) {
  // selectionne une pièce
  x.focus();
  is_keep = [true, x.id];
}

function placer(x) {
  // place une pièce sélectionnée
  if (is_keep[0]) {
    piece = [is_keep[1], x.id, orientation, symétrie];
    $.ajax({
      url: "/placer",
      type: "POST",
      contentType: "application/json;charset=UTF-8",
      data: JSON.stringify({ piece }),
      success: function (response) {
        updateBoard(response.tab);
        if (!response.bool) {
          alert("Vous ne pouvez pas placer cette pièce ici.");
        }
      },
    });
  }
}

function preview(x) {
  // fais la preview d'un pièce sélectionnée
  if (is_keep[0]) {
    element = x;
    piece = [is_keep[1], x.id, orientation, symétrie];
    $.ajax({
      url: "/preview",
      type: "POST",
      contentType: "application/json;charset=UTF-8",
      data: JSON.stringify({ piece }),
      success: function (response) {
        if (response.bool) {
          updateBoard(response.tab);
        } else {
          back();
        }
      },
    });
  }
}

function back() {
  // retourne à l'état d'avant la preview
  $.ajax({
    url: "/back",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      updateBoard(response.tab);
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
          cell.style.backgroundColor = "yellow";
        } else if (tab[i][j] === 4) {
          cell.style.backgroundColor = "blue";
        } else if (tab[i][j] === -1) {
          cell.style.backgroundColor = "black";
        }
      }
    }
  }
}
