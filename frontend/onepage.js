/* Raksha: single-page behaviour. Loaded last. Turns the tab bar into smooth-scroll navigation,
   keeps every section live at once, numbers the section labels, reveals blocks on scroll. */
(() => {
  document.documentElement.classList.add('js');
  const NAMES = [['report', '01 · Report'], ['public', '02 · Public view'], ['center', '03 · Control room'], ['assistant', '04 · Assistant'], ['sitrep', '05 · Situation report']];
  const tabs = $$('.tab');
  let bypass = false;

  // every section stays "active" so app.js and public.js keep their live updates running
  const activateAll = () => tabs.forEach(t => t.classList.add('active'));
  activateAll();

  // numbered section labels
  NAMES.forEach(([id, label]) => { const e = $(`#tab-${id} .eyebrow`); if (e) e.textContent = label; });

  // navigation = smooth scroll (capture phase, so the old tab-switching handlers never run)
  const go = name => { const t = $('#tab-' + name); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
  document.addEventListener('click', e => {
    if (bypass) return;
    const nav = e.target.closest('#tabs button');
    if (nav) { e.stopImmediatePropagation(); e.preventDefault(); setMenu(false); return go(nav.dataset.tab); }
    const g = e.target.closest('[data-go]');
    if (g) { e.preventDefault(); go(g.dataset.go); }
    if (e.target.closest('.brand')) go('home');
  }, true);

  // hamburger menu (phones)
  const top = $('.top'), burger = $('#burger');
  const setMenu = open => { top.classList.toggle('open', open); burger.setAttribute('aria-expanded', open); burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); };
  burger.addEventListener('click', e => { e.stopPropagation(); setMenu(!top.classList.contains('open')); });
  document.addEventListener('click', e => { if (!e.target.closest('.tabs') && !e.target.closest('#burger')) setMenu(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
  window.addEventListener('resize', () => { if (innerWidth > 1000) setMenu(false); });

  // start the two maps that used to start on tab click
  bypass = true;
  const b = document.createElement('button'); b.dataset.tab = 'public'; b.hidden = true;
  $('#tabs').appendChild(b); b.click(); b.remove();
  bypass = false;
  activateAll();
  try { initMap(); loadCenter(); } catch (e) { /* map library offline */ }
  const fixMaps = () => { if (state.map) state.map.invalidateSize(); };
  setTimeout(fixMaps, 400); window.addEventListener('resize', fixMaps);
  window.scrollTo(0, 0);

  // highlight the section being read
  const links = $$('#tabs button');
  const spy = new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) { const id = en.target.id.replace('tab-', ''); links.forEach(l => l.classList.toggle('active', l.dataset.tab === id));
      const a = links.find(l => l.dataset.tab === id), n = $('#tabs');
      if (a && n.scrollWidth > n.clientWidth) n.scrollTo({ left: a.offsetLeft - n.clientWidth / 2 + a.offsetWidth / 2, behavior: 'smooth' }); }
  }), { rootMargin: '-35% 0px -60% 0px' });
  [$('#tab-home'), ...tabs].forEach(s => s && spy.observe(s));

  // reveal on scroll
  const els = $$('.hm-strip, .hm-h, .hm-grid3 > *, .hm-grid4 > *, .hm-cta2, .tab > *:not(.rp)');
  els.forEach((el, i) => { el.classList.add('reveal'); if (el.parentElement.className.startsWith('hm-grid')) el.style.setProperty('--i', [...el.parentElement.children].indexOf(el)); });
  const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { threshold: .08 });
  els.forEach(el => io.observe(el));
})();