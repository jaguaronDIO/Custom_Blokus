let origin_h; 
let origin_w;

function refresh() { // refresh la page
    window.location.reload(1);
}

function drag(ev){
    ev.dataTransfer.setData("text", ev.target.id);
}

function drop(ev){
    ev.preventDefault();
    var data = ev.dataTransfer.getData("text");
    ev.target.appendChild(document.getElementById(data));
}

function allowDrop(ev) {
    ev.preventDefault();
  }

function bigImg(x) {
    x.className = " ";
    origin_h = x.height;
    origin_w = x.width;
    h = 3*origin_h;
    w = 3*origin_w;
    x.style.height = h.toString().concat("px");
    x.style.width = w.toString().concat("px");
}
  
function normalImg(x) {
    x.className = "img-responsive";
    x.style.height = origin_h.toString().concat("px");
    x.style.width = origin_w.toString().concat("px");
}