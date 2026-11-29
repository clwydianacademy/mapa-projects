/**
 * design.js — behaviour for the shared components (plan of 29 Nov 2026, section 4).
 *
 * Everything on a page works without this file: the menus are <details>, the price switch is
 * two radio buttons, every course is listed, the before/after shows both pictures. This adds:
 * the header turning solid, menus that close on Esc and on a click outside, the phone's Book
 * bar, course filtering with its count announced, the before/after slider, and a pause button
 * for a hero film if one is ever put there. No library, nothing loaded from anywhere else.
 */
(() => {
  const root = document.body;
  root.classList.add('js');
  const one = (sel, from = document) => from.querySelector(sel);
  const all = (sel, from = document) => [...from.querySelectorAll(sel)];
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)');

  // ---- 1. the header: transparent over the hero, solid once the hero's top has gone ----
  const header = one('.site-header--over-hero');
  const hero = one('.hero');
  if (header && hero) {
    // Solid as soon as the page has moved: measured from the scroll position, not from where the
    // hero happens to sit (a preview strip or a notice above the header must not change the answer).
    let queued = false;
    const settle = () => { queued = false; header.classList.toggle('is-solid', window.scrollY > 24); };
    window.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(settle); } }, { passive: true });
    settle();
  } else if (header) header.classList.add('is-solid');

  // ---- 2. menus: one open at a time; Esc closes and gives focus back; a click outside closes ----
  const menus = all('.site-header details');
  const solidWhileOpen = () => { if (header) header.classList.toggle('has-open', menus.some((d) => d.open)); };   // an open menu is always on a solid header
  for (const d of menus) {
    d.addEventListener('toggle', () => {
      if (d.open) for (const other of menus) if (other !== d && !other.contains(d) && !d.contains(other)) other.open = false;
      solidWhileOpen();
    });
  }
  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    const open = menus.filter((d) => d.open);
    if (!open.length) return;
    const inner = open.filter((d) => d.contains(document.activeElement)).pop() || open[open.length - 1];
    inner.open = false;
    one('summary', inner).focus();
    event.preventDefault();
  });
  document.addEventListener('click', (event) => { for (const d of menus) if (d.open && !d.contains(event.target)) d.open = false; });

  // ---- 3. a hero film, if there is one: a pause button, and no film at all under reduced motion ----
  for (const video of all('.hero-media video')) {
    const button = one('.hero-pause', video.closest('.hero'));
    if (!button) continue;
    if (calm.matches) { video.removeAttribute('autoplay'); video.pause(); continue; }
    button.hidden = false;
    const label = () => { button.textContent = video.paused ? button.dataset.play : button.dataset.pause; button.setAttribute('aria-pressed', String(video.paused)); };
    button.addEventListener('click', () => { if (video.paused) video.play(); else video.pause(); label(); });
    label();
  }

  // ---- 4. the phone's Book bar: up once the hero has left the screen ----
  const bar = one('.book-bar');
  if (bar && 'IntersectionObserver' in window) {
    const watch = hero || one('main > :first-child');
    if (watch) new IntersectionObserver(([e]) => bar.classList.toggle('is-on', !e.isIntersecting && e.boundingClientRect.bottom < 1)).observe(watch);
  }

  // ---- 7. course filters: chips narrow the list; the count is said politely; the state is in the address ----
  for (const set of all('[data-filter-set]')) {
    const cards = all('[data-course]', one(set.dataset.filterSet));
    const count = one('.count', set);
    const none = one(set.dataset.noResults);
    const boxes = all('input[type=checkbox]', set);
    const chosen = () => { const g = {}; for (const input of boxes) if (input.checked) (g[input.name] = g[input.name] || []).push(input.value); return g; };
    const apply = () => {
      const g = chosen();
      let shown = 0;
      for (const card of cards) {
        const ok = Object.entries(g).every(([name, values]) => values.some((v) => (card.dataset[name] || '').split(' ').includes(v)));
        card.hidden = !ok;
        if (ok) shown += 1;
      }
      count.textContent = (shown === 1 ? count.dataset.one : count.dataset.many).replace('{n}', shown).replace('{total}', cards.length);
      if (none) none.hidden = shown !== 0;
      return g;
    };
    const fromAddress = () => { const q = new URLSearchParams(location.search); for (const input of boxes) input.checked = q.getAll(input.name).includes(input.value); };
    const toAddress = (g) => {
      const q = new URLSearchParams();
      for (const [name, values] of Object.entries(g)) for (const v of values) q.append(name, v);
      const text = q.toString();
      history.replaceState(null, '', location.pathname + (text ? '?' + text : '') + location.hash);
    };
    set.addEventListener('change', () => toAddress(apply()));
    const clear = one('.clear', set);
    if (clear) clear.addEventListener('click', () => { for (const input of boxes) input.checked = false; toAddress(apply()); });
    window.addEventListener('popstate', () => { fromAddress(); apply(); });
    fromAddress();
    apply();
  }

  // ---- 8. before / after: the range moves the divide; the two buttons jump to either picture ----
  // (the learner-work gallery has its own before/after, marked data-ba and run by showcase.js: not ours)
  for (const ba of all('.ba:not([data-ba])')) {
    const range = one('input[type=range]', ba);
    if (!range || !range.dataset.valuetext) continue;
    const set = (v) => { range.value = v; ba.style.setProperty('--pos', range.value + '%'); range.setAttribute('aria-valuetext', range.dataset.valuetext.replace('{n}', range.value)); };
    range.addEventListener('input', () => set(range.value));
    for (const button of all('button[data-ba]', ba)) button.addEventListener('click', () => set(button.dataset.ba));
    set(range.value);
  }
})();
