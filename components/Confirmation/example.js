document.getElementById('c-cancel').addEventListener('click', function () {
  var d = document.getElementById('c-inline'); d.open = false; d.querySelector('summary').focus();
});
document.getElementById('c-open').addEventListener('click', function () {
  document.getElementById('c-dialog').showModal();
});
