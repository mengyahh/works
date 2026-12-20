/* The phone menu button, and closing the "服務" list on a click elsewhere or Escape. The list itself is a native <details>. */
(function () {
  var btn = document.querySelector('.menu-btn');
  var menu = document.getElementById('menu');
  var box = document.querySelector('.has-sub details');

  function setMenu(open) {
    menu.classList.toggle('open', open);
    btn.setAttribute('aria-expanded', String(open));
    btn.setAttribute('aria-label', open ? '關閉選單' : '開啟選單');
    if (!open) box.open = false;
  }
  btn.addEventListener('click', function () { setMenu(!menu.classList.contains('open')); });
  document.addEventListener('click', function (ev) {
    if (box.open && !box.contains(ev.target) && !btn.contains(ev.target)) box.open = false;
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    if (box.open) { box.open = false; box.querySelector('summary').focus(); }
    else if (menu.classList.contains('open')) { setMenu(false); btn.focus(); }
  });
})();
