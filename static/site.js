// SAIF Notes — dropdown navigation, mobile menu, theme toggle. No dependencies.
(function () {
  var root = document.documentElement, KEY = 'saif-notes-theme';

  function setMode(m) {
    if (m === 'light' || m === 'dark') root.setAttribute('data-mode', m); else root.removeAttribute('data-mode');
    try { m === 'system' ? localStorage.removeItem(KEY) : localStorage.setItem(KEY, m); } catch (e) {}
    document.querySelectorAll('.mode button').forEach(function (b) { b.classList.toggle('on', b.dataset.m === m); });
  }
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  setMode(saved || 'system');
  document.querySelectorAll('.mode button').forEach(function (b) {
    b.addEventListener('click', function () { setMode(b.dataset.m); });
  });

  // dropdowns
  var dds = document.querySelectorAll('.dd');
  function closeAll(except) {
    dds.forEach(function (d) { if (d !== except) { d.classList.remove('open'); d.querySelector('.dd-b').setAttribute('aria-expanded', 'false'); } });
  }
  dds.forEach(function (d) {
    var b = d.querySelector('.dd-b');
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = !d.classList.contains('open');
      closeAll(d);
      d.classList.toggle('open', open);
      b.setAttribute('aria-expanded', String(open));
    });
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.dd-p')) closeAll(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(); });

  // "Save as PDF": the print stylesheet turns each page into a clean, light-mode PDF
  document.querySelectorAll('[data-print]').forEach(function (b) {
    b.addEventListener('click', function () { closeAll(); window.print(); });
  });

  // mobile menu
  var hdr = document.querySelector('.hdr'), burger = document.querySelector('.burger');
  if (burger) burger.addEventListener('click', function () {
    var on = hdr.classList.toggle('menu');
    burger.setAttribute('aria-expanded', String(on));
  });
})();
