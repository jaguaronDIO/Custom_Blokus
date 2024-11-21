let origin_h;
let origin_w;

function refresh() {
  // refresh la page
  window.location.reload(1);
}

function drag(ev) {
  ev.dataTransfer.setData("text", ev.target.id);
}

function drop(ev) {
  ev.preventDefault();
  var data = ev.dataTransfer.getData("text");
  ev.target.appendChild(document.getElementById(data));
}

function allowDrop(ev) {
  ev.preventDefault();
}

function carre(x) {
  x.className = "pièce-encadre";
}

function normal(x) {
  x.className = "pièce-joueur";
}
