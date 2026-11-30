document.querySelectorAll('[data-copy]').forEach(function (button) {
  button.addEventListener('click', function () {
    var status = document.getElementById('copy-status');
    var text = document.getElementById(button.dataset.copy).textContent;
    var done = function () { status.textContent = 'Copiado.'; };
    var failed = function () { status.textContent = 'Não foi possível copiar. Selecione o texto manualmente.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, failed); } else { failed(); }
  });
});
