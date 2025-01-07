let is_keep = [false, -1]; // stocke la pièce sélectionnée vaut [false, -1] quand aucune pièce sélectionnée
let orientationation = 0; // stocke l'orientationation des pièces
let element; // stocke la case ou se trouve la souris lors d'une preview
let tour_joueur = 1; // tour du joueur de 1 à 4
let symétrie = 0; // état de la symétrie 0 à 1
let joueurs_fin = []; // stocke les joueurs ayant fini de jouer

const socket = io();

document.addEventListener('DOMContentLoaded', function() {
  load();
  socket.emit("register");
});


window.addEventListener('load', load);
document.addEventListener("keypress", clavier); // lorsqu'une touche est pressée appelle clavier
document.addEventListener("click", deselect); // lorsqu'on clique appelle deselect
document.addEventListener("wheel", rotate); // lorqu'on fait rouler la molette appelle rotate

$.ajax({
  url: "/get_id_partie",
  type: "GET",
  contentType: "application/json;charset=UTF-8",
  success: function (response) {
    id_partie = response
  },
});


function rotate() {
  // fais tourner une pièce en faisant rouler la molette
  if (orientationation == 3) {
    orientationation = 0;
  } else {
    orientationation = orientationation + 1;
  }
  preview(element);
}

function rotate_board() {
  // fais tourner le plateau
  if (num_joueur == 1) {
    plateau.style.rotate = "0deg";
  } else if (num_joueur == 2) {
    plateau.style.rotate = "90deg";
  } else if (num_joueur == 3) {
    plateau.style.rotate = "180deg";
  } else {
    plateau.style.rotate = "270deg";
  }
}

function changement_joueurs() {
  // change de joueur qui peut jouer
  if (num_joueur == 1) {
    jv.className = "joueur-suivant";
    jr.className = "joueur-actif";
    jj.className = "joueur-attente-1";
    jb.className = "joueur-attente-2";
  } else if (num_joueur == 2) {
    jj.className = "joueur-suivant";
    jv.className = "joueur-actif";
    jb.className = "joueur-attente-1";
    jr.className = "joueur-attente-2";
  } else if (num_joueur ==3) {
    jb.className = "joueur-suivant";
    jj.className = "joueur-actif";
    jr.className = "joueur-attente-1";
    jv.className = "joueur-attente-2";
  } else {
    jr.className = "joueur-suivant";
    jb.className = "joueur-actif";
    jv.className = "joueur-attente-1";
    jj.className = "joueur-attente-2";
  }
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

function load(){
  //recupere l'etat de la partie et met a jour la page 
  $.ajax({
    url: "/get_online_player",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
      num_joueur = response
      changement_joueurs();
      rotate_board();
    },
  });

  MaJTourJoueurPseudo()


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
      if (response[1]!=num_joueur){
          document.getElementsByClassName("joueur-actif")[0].style.display = "none";
          document.getElementsByClassName("joueur-actif-disabled")[0].style.display = "grid";
      }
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
  back();
  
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
    piece = [is_keep[1], x.id, orientationation, symétrie];
    $.ajax({
      url: "/placer-online",
      type: "POST",
      contentType: "application/json;charset=UTF-8",
      data: JSON.stringify({ piece }),
      success: function (response) {
        updateBoard(response.tab);
        if (!response.bool) {
          alert("Vous ne pouvez pas placer cette pièce ici.");
        }
        else{
          if (tour_joueur == 4) {
            tour_joueur = 1;
          } else {
            tour_joueur = tour_joueur + 1;
          }

          updatePieces(response.pj1, response.pj2, response.pj3, response.pj4);
          socket.emit('place', {});

          
        }
      },
    });
  }
}

function preview(x) {
  // fais la preview d'un pièce sélectionnée
  if (is_keep[0]) {
    element = x;
    piece = [is_keep[1], x.id, orientationation, symétrie];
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
  //maj des pieces restantes pour chaque jour
  var pieceUsedJ1 = Array.from({ length: 21 }, (_, i) => i + 1);
  var pieceUsedJ2 = Array.from({ length: 21 }, (_, i) => i + 1);
  var pieceUsedJ3 = Array.from({ length: 21 }, (_, i) => i + 1);
  var pieceUsedJ4 = Array.from({ length: 21 }, (_, i) => i + 1);
  pieceUsedJ1 = pieceUsedJ1.filter(num => !pj1.includes(num));
  pieceUsedJ1.forEach(
    (element) =>  {
      p = document.getElementById("r"+element);
      if (p){
        p.remove()
      }
      if (num_joueur === 1){
        p = document.getElementById("d"+element);
        if (p){
          p.remove()
        }
      }
  });
  
  pieceUsedJ2 = pieceUsedJ2.filter(num => !pj2.includes(num));
  pieceUsedJ2.forEach(
    (element) =>  {p = document.getElementById("v"+element);
    if (p){
      p.remove()
    }
    if (num_joueur === 2){
      p = document.getElementById("d"+element);
      if (p){
        p.remove()
      }
    }
  });
  pieceUsedJ3 = pieceUsedJ3.filter(num => !pj3.includes(num));
  pieceUsedJ3.forEach(
    (element) =>  {p = document.getElementById("j"+element);
    if (p){
      p.remove()
    }
    if (num_joueur === 3){
      p = document.getElementById("d"+element);
      if (p){
        p.remove()
      }
    }
  });
  pieceUsedJ4 = pieceUsedJ4.filter(num => !pj4.includes(num));
  pieceUsedJ4.forEach(
    (element) =>  {p = document.getElementById("b"+element);
    if (p){
      p.remove()
    }
    if (num_joueur === 4){
      p = document.getElementById("d"+element);
      if (p){
        p.remove()
      }
    }
  });

}




function passer_tour(){
  $.ajax({ //maj du tableau pour les joueurs
    url: "/maj_tab",
    type: "GET"
  });
  $.ajax({ //maj du joueur courant
    url: "/tour",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) { //activation et desactivation des pieces
      if (response[1]!==num_joueur){
          document.getElementsByClassName("joueur-actif")[0].style.display = "none";
          document.getElementsByClassName("joueur-actif-disabled")[0].style.display = "grid";
      }
      if (response[1]===num_joueur){
        document.getElementsByClassName("joueur-actif")[0].style.display = "grid";
        document.getElementsByClassName("joueur-actif-disabled")[0].style.display = "none";
    }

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
socket.on('change_tour', (data) => {

  const goutteAudio = new Audio('static/sons/goutte.mp3');

      goutteAudio.currentTime = 0; 
      goutteAudio.play(); // Jouer le son
  
    updatePieces(data["pieces"]["pj1"], data["pieces"]["pj2"], data["pieces"]["pj3"], data["pieces"]["pj4"]);
    updateBoard(data["tab"])
    passer_tour()
    MaJTourJoueurPseudo()
});

socket.on('stop_jouer_joueur_online_out', (data) => {
    joueurs_fin.push(data["couleur"]);
    passer_tour()
    MaJTourJoueurPseudo()
  

});

function finir_tour() {
  socket.emit("stop_jouer_joueur_online")
  
}

socket.on("fin_partie", (data) => {
    window.location.href="fin_de_partie";
});