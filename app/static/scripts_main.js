let origin_h;
let origin_w;
let is_keep = [boolean, string];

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

function keep(x) {
  x.focus();
  is_keep = [true, x.id];
}
