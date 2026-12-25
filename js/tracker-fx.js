// Build tracker: when a row scrolls into view its text and percentage decode from random symbols,
// locking in from left to right while the bar fills. Same idea as the hero on pablodevillota.com.
// Usage: trackerFx(rows). In each row, [data-fx] elements decode and .fx-bar elements fill.
// Every symbol sits in a box as wide as its final letter, so nothing on the page moves.
window.trackerFx = rows => {
  rows = [...rows];
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const GLYPH = '!·/()=?<>[]{}+*^-';
  const rnd = () => GLYPH[Math.floor(Math.random() * GLYPH.length)];

  const decode = (el, wait, hold) => {
    const text = el.textContent, words = text.split(' ');
    el.setAttribute('aria-hidden', 'true'); // only while it is scrambled
    el.textContent = '';
    const spans = [];
    words.forEach((w, k) => {
      if (k) el.append(' ');
      const box = document.createElement('span');
      box.className = 'fx-w';
      [...w].forEach(c => {
        const s = document.createElement('span');
        s.className = 'fx-c';
        s.textContent = s.dataset.c = c;
        box.append(s);
        spans.push(s);
      });
      el.append(box);
    });
    const widths = spans.map(s => s.getBoundingClientRect().width);
    spans.forEach((s, i) => { s.style.width = widths[i] + 'px'; s.textContent = ''; });
    el.classList.remove('fx-wait');
    const t0 = performance.now() + wait, step = hold ? 110 : 24, first = hold || 260;
    let shown = -1;
    const run = now => {
      const t = now - t0, frame = Math.floor(t / 48);
      if (t >= 0 && frame !== shown) {
        shown = frame;
        let left = 0;
        spans.forEach((s, i) => {
          if (t < i * 14) { left++; return; }
          const locked = t >= first + i * step;
          s.textContent = locked ? s.dataset.c : rnd();
          s.classList.toggle('on', !locked);
          if (!locked) left++;
        });
        if (!left) { el.textContent = text; el.removeAttribute('aria-hidden'); return; }
      }
      requestAnimationFrame(run);
    };
    requestAnimationFrame(run);
  };

  rows.forEach(r => {
    r.querySelectorAll('[data-fx]').forEach(e => e.classList.add('fx-wait'));
    r.querySelectorAll('.fx-bar').forEach(e => e.classList.add('fx-empty'));
  });
  const io = new IntersectionObserver(es => {
    es.filter(e => e.isIntersecting).forEach((e, k) => {
      io.unobserve(e.target);
      const wait = k * 110;
      e.target.querySelectorAll('[data-fx]').forEach(el => decode(el, wait, el.dataset.fx === 'num' ? 850 : 0));
      e.target.querySelectorAll('.fx-bar').forEach(b => { b.style.transitionDelay = wait + 'ms'; b.classList.remove('fx-empty'); });
    });
  }, { rootMargin: '0px 0px -8% 0px' });
  // measure with the real fonts, but never wait long for them
  Promise.race([document.fonts ? document.fonts.ready : null, new Promise(r => setTimeout(r, 800))])
    .then(() => rows.forEach(r => io.observe(r)));
};
