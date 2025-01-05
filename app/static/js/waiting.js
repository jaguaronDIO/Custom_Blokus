const socket = io();
const nb_joueurs = document.getElementById('nb_joueurs');


window.addEventListener('beforeunload', () => {
    socket.emit('disconnect');
});
document.addEventListener('DOMContentLoaded', function() {
    socket.emit('register');
});

$.ajax({
    url: "/get_id_partie",
    type: "GET",
    contentType: "application/json;charset=UTF-8",
    success: function (response) {
        id_partie = response
    },
});

socket.on('ready_out', (data) => {
    maj_joueurs(data["joueurs"])
    nb_joueurs.innerHTML = 'Nombre de personnes :'+data["nombre_joueurs_ready"]+"/4"; 
    
});

socket.on('launch_game', (data) => {
    location.href = "/partie_online";
});

function maj_joueurs(joueurs){
    const userList = document.getElementById('user-list');
        userList.innerHTML = ''; // Vider la liste existante
        for (const [key, value] of Object.entries(joueurs)) {

            const li = document.createElement('li');
            li.textContent = key+"-"+value;
            userList.appendChild(li);
        }
}


function launch_game(){
    socket.emit("launch_game");
}

function ready(){
    socket.emit("ready")
    document.getElementById("ready").style.display="none";
    document.getElementById("unready").style.display="block";
}

function unready(){
    socket.emit("unready")
    document.getElementById("unready").style.display="none";
    document.getElementById("ready").style.display="block";
}
