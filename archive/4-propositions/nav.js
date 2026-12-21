// menu plein écran sur mobile
(function () {
  var h = document.querySelector('.top'), b = h.querySelector('.menu-btn');
  function set(o) { h.classList.toggle('open', o); b.setAttribute('aria-expanded', String(o)); b.textContent = o ? 'Fermer' : 'Menu'; }
  b.addEventListener('click', function () { set(!h.classList.contains('open')); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
  h.querySelectorAll('nav a').forEach(function (a) { a.addEventListener('click', function () { set(false); }); });
})();

// la hauteur de la maquette du site suit son contenu
addEventListener('message', function (e) {
  if (!e.data || !e.data.mockHeight) return;
  document.querySelectorAll('iframe.mock-hero, iframe.mock-card').forEach(function (f) {
    if (f.contentWindow === e.source) f.style.height = e.data.mockHeight + 'px';
  });
});
