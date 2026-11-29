// MedNavi サイト共通（2026-11-27 版）：ヘッダー、スマホのメニュー、ファーストビューのスライドショー、スクロールで表示
(() => {
  const body = document.body;
  addEventListener('load', () => body.classList.add('loaded'));
  setTimeout(() => body.classList.add('loaded'), 800);

  const head = document.getElementById('head');
  const onScroll = () => head && head.classList.toggle('solid', scrollY > 10);
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const btn = document.getElementById('menu');
  if (btn) {
    const setMenu = open => {
      body.classList.toggle('menu-open', open);
      btn.setAttribute('aria-expanded', open);
      btn.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
    };
    btn.addEventListener('click', () => setMenu(!body.classList.contains('menu-open')));
    document.querySelectorAll('#nav a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  }

  // スライドショー（1枚7秒、ゆっくり引きながら重ねて切り替え）
  const items = [...document.querySelectorAll('.reel .item')];
  const dots = [...document.querySelectorAll('.kv-dots span')];
  if (items.length > 1) {
    let i = 0;
    setInterval(() => {
      const prev = items[i];
      i = (i + 1) % items.length;
      items.forEach(el => el.classList.remove('prev'));
      prev.classList.remove('current');
      prev.classList.add('prev');
      const cur = items[i];
      cur.classList.remove('current');
      void cur.offsetWidth;
      cur.classList.add('current');
      dots.forEach((d, k) => d.classList.toggle('on', k === i));
    }, 7000);
  }

  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); }
  }), { threshold: 0.1 });
  document.querySelectorAll('.rv').forEach(el => io.observe(el));
})();
