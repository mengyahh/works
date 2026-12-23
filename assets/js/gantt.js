(function () {
  var g = document.querySelector('.gantt'), tip = document.createElement('div'), cur = null;
  tip.className = 'gt-tip'; tip.setAttribute('role', 'tooltip'); g.appendChild(tip);
  function show(row) {
    if (cur) cur.classList.remove('on');
    cur = row; row.classList.add('on');
    tip.innerHTML = row.querySelector('.gt-detail').innerHTML;
    var gr = g.getBoundingClientRect(), rr = row.getBoundingClientRect();
    var th = tip.offsetHeight, below = rr.bottom - gr.top + 6, vh = window.innerHeight;
    var top = (rr.bottom + th + 12 < vh || rr.top - th - 12 < 0) ? below : rr.top - gr.top - th - 6;
    var left = Math.min(Math.max(0, (event && event.clientX ? event.clientX - gr.left - 40 : 40)), gr.width - tip.offsetWidth);
    tip.style.top = top + 'px'; tip.style.left = left + 'px';
    tip.classList.add('show');
  }
  var timer = null;
  function hide() { if (cur) cur.classList.remove('on'); cur = null; tip.classList.remove('show'); }
  function later() { clearTimeout(timer); timer = setTimeout(hide, 160); }
  tip.addEventListener('mouseenter', function () { clearTimeout(timer); });
  tip.addEventListener('mouseleave', later);
  g.querySelectorAll('.gt-row').forEach(function (r) {
    r.addEventListener('mouseenter', function () { clearTimeout(timer); show(r); });
    r.addEventListener('mousemove', function (e) { var gr = g.getBoundingClientRect(); tip.style.left = Math.min(Math.max(0, e.clientX - gr.left - 40), gr.width - tip.offsetWidth) + 'px'; });
    r.addEventListener('mouseleave', later);
    r.addEventListener('focus', function () { show(r); });
    r.addEventListener('blur', hide);
    r.addEventListener('click', function () { cur === r && tip.classList.contains('show') && matchMedia('(hover: none)').matches ? hide() : show(r); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
})();
