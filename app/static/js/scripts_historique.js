function precedent() {
  // renvoie le plateau a l'état précédent
  $.ajax({
  url: "/precedent",
  type: "POST",
  contentType: "application/json;charset=UTF-8",
  success: function (response) {
      updateBoard(response.tab);
      updateBar(response.indice);
      if (!response.reussite) {
      alert("Pas de coup précédent.");
      }
  },
  })
}

function suivant() {
// renvoie le plateau a l'état suivant
$.ajax({
url: "/suivant",
type: "POST",
contentType: "application/json;charset=UTF-8",
success: function (response) {
  updateBoard(response.tab);
  updateBar(response.indice);
  if (!response.reussite) {
  alert("Pas de coup suivant.");
  }
},
})
}


function defilement_historique(value) {
  // renvoie le plateau a l'état de la barre de défilement
  $.ajax({
      url: "/defilement_historique",
      type: "POST",
      contentType: "application/json;charset=UTF-8",
      data: JSON.stringify({ value }),
      success: function (response) {
          updateBoard(response.tab);
          updateBar(response.indice);
          if (!response.reussite) {
          alert("Erreur.");
          }
      },
      })
}

function updateBar(indice) {
  // met à jour la barre de défilement
  document.getElementById("slider").value = indice;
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