
document.addEventListener("DOMContentLoaded", function () {

    const formulario = document.getElementById("formBusqueda");
    const consulta = document.getElementById("consulta");
    const contador = document.getElementById("contador");
    const modo = document.getElementById("modo");
    const similitud = document.getElementById("similitud");
    const btnBuscar = document.getElementById("btnBuscar");

    const ejemplos = document.querySelectorAll(
        "[data-consulta]"
    );


    // CONTADOR DE CARACTERES
    
    function actualizarContador() {

        contador.textContent = consulta.value.length;

    }

    consulta.addEventListener(
        "input",
        actualizarContador
    );

    actualizarContador();


    // CONTROL DEL MODO DE BUSQUEDA
    
    function actualizarModo() {

        similitud.disabled = modo.value === "exacta";

    }

    modo.addEventListener(
        "change",
        actualizarModo
    );

    actualizarModo();


    // BUSQUEDAS SUGERIDAS
    
    ejemplos.forEach(function (boton) {

        boton.addEventListener("click", function () {

            consulta.value = boton.dataset.consulta;

            actualizarContador();

            consulta.focus();

        });

    });


    // VALIDACION Y ESTADO DE CARGA

    formulario.addEventListener("submit", function (evento) {

        if (consulta.value.trim() === "") {

            evento.preventDefault();

            consulta.focus();

            alert("Escribe una palabra o frase válida.");

            return;

        }

        btnBuscar.disabled = true;

        btnBuscar.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2"
                  aria-hidden="true"></span>
            Buscando documentos...
        `;

    });


    // Restaurar el boton al regresar con el navegador.

    window.addEventListener("pageshow", function () {

        btnBuscar.disabled = false;

        btnBuscar.innerHTML = `
            <i class="bi bi-search me-2"></i>
            Buscar documentos
        `;

    });

});
