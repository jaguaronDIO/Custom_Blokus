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
      document.write(response);
    },

    // success: function (response) {
    //   console.log(response);
    // },
  });
}
