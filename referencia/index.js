/* Recuperar el valor guardado al cargar la página*/
window.addEventListener('load', function() {
    const savedValue = localStorage.getItem('savedInput');
    if (savedValue) {
    document.getElementById('output').textContent = `Valor guardado: ${savedValue}`;
    }
});

/* validar que la cantidades sean mayor o igual a 0 */
function validarcantidad(input) {
    if(parseFloat(input.value) < 0) {
        input.value = 0;
    }
};

function mostrarSeccion(id) {
    document.querySelectorAll('.section').forEach(sec => {
        sec.classList.remove('active');
    });
    document.getElementById(id).classList.add('active');
}

function toggleSidebar() {
    const sidebar = document.getElementById('sidebar') || document.querySelector('.sidebar');
    if (!sidebar) return;
    sidebar.classList.toggle('collapsed');
}
