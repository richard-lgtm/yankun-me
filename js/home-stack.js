// Homepage illustration: picks a version (?hero=fragments, the default, or ?hero=line),
// links the headline phrases to its states, and replays the intro when it is hovered.
(() => {
  const arts = [...document.querySelectorAll('.hero-art')];
  if (!arts.length) return;
  const wanted = new URLSearchParams(location.search).get('hero') || 'fragments';
  const art = arts.find(a => a.dataset.hero === wanted) || arts[0];
  arts.forEach(a => { if (a !== art) a.remove(); });
  art.removeAttribute('hidden'); // SVG elements have no .hidden property

  const caption = art.querySelector('.caption');
  const defaultCaption = caption.textContent;
  const INTRO_MS = 3900;
  let timer;

  const finish = () => art.classList.remove('is-playing');
  const play = () => {
    art.classList.remove('is-playing');
    void art.getBoundingClientRect(); // restart the CSS animations
    art.classList.add('is-playing');
    clearTimeout(timer);
    timer = setTimeout(finish, INTRO_MS);
  };
  timer = setTimeout(finish, INTRO_MS);

  const capKey = s => 'cap' + s[0].toUpperCase() + s.slice(1);
  const setState = (state, el) => {
    finish();
    document.querySelectorAll('.trait').forEach(t => t.classList.toggle('is-active', t === el));
    if (state) art.dataset.state = state; else delete art.dataset.state;
    caption.textContent = (state && art.dataset[capKey(state)]) || defaultCaption;
  };

  document.querySelectorAll('.trait').forEach(el => {
    el.addEventListener('mouseenter', () => setState(el.dataset.state, el));
    el.addEventListener('mouseleave', () => setState(null));
  });

  art.addEventListener('mouseenter', () => {
    if (!art.dataset.state && !art.classList.contains('is-playing') &&
        !matchMedia('(prefers-reduced-motion: reduce)').matches) play();
  });
})();
