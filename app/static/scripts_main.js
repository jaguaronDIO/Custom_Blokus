let origin_h;
let origin_w;
let is_keep;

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

function placer(x) {
  console.log(is_keep);
}

function preview(x) {
  piece = [is_keep[1], x.id];
  $.ajax({
    url: "/update",
    type: "POST",
    contentType: "application/json;charset=UTF-8",
    data: JSON.stringify({ piece }),
    success: function (response) {
      updateBoard(response.tab);
    },
  });
}

function updateBoard(tab) {
  for (let i = 0; i < 20; i++) {
    for (let j = 0; j < 20; j++) {
      let cell = document.getElementById(
        "(".concat(i.toString(), ", ", j.toString(), ")")
      );
      console.log(cell);
      if (cell) {
        if (tab[i][j] === 0) {
          cell.className = "grid-item-empty";
        } else if (tab[i][j] === 1) {
          cell.className = "grid-item-red";
        } else if (tab[i][j] === 2) {
          cell.className = "grid-item-green";
        } else if (tab[i][j] === 3) {
          cell.className = "grid-item-yellow";
        } else if (tab[i][j] === 4) {
          cell.className = "grid-item-blue";
        }
      }
    }
  }
}
