let is_keep = [false, -1];
let orientation = 0;
let element;

function rotate(x) {
  let key = x.key;
  if (key == "r" || key == "R") {
    if (orientation == 3) {
      orientation = 0;
    } else {
      orientation = orientation + 1;
    }
    preview(element);
  }
}

function deselect(x) {
  if (
    x.target.className != "img-responsive" &&
    x.target.className != "pièce-joueur"
  ) {
    is_keep = [false, -1];
  }
}

document.addEventListener("keypress", rotate);
document.addEventListener("click", deselect);

function keep(x) {
  x.focus();
  is_keep = [true, x.id];
}

function placer(x) {
  if (is_keep[0]) {
    piece = [is_keep[1], x.id, orientation];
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
  if (is_keep[0]) {
    element = x;
    piece = [is_keep[1], x.id, orientation];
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
  for (let i = 0; i < 20; i++) {
    for (let j = 0; j < 20; j++) {
      let cell = document.getElementById(
        "(".concat(i.toString(), ", ", j.toString(), ")")
      );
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
