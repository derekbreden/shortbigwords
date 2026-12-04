(() => {
  'use strict';

  // 23 stops in Spread Mode (exact match to Short_Big_Words_How_It_Was_Made_Reader_Spreads.pdf)
  const SPREADS = [
    { src: 'assets/making-of/spreads/s00.webp', thumb: 'assets/making-of/thumbs/t00.webp', short: 'Cover',      label: 'Front Cover',             panoramic: false, caption: 'Front Cover — Short Big Words: How It Was Made, a visual tour inside Book 1.' },
    { src: 'assets/making-of/spreads/s01.webp', thumb: 'assets/making-of/thumbs/t01.webp', short: 'Half-Title', label: 'Half-Title · Page 1',     panoramic: false, caption: 'Page 1 — How It Was Made: A Sausage Factory Tour.' },
    { src: 'assets/making-of/spreads/s02.webp', thumb: 'assets/making-of/thumbs/t02.webp', short: '1 · Map',    label: 'Spread 1 · Pages 2–3',    panoramic: true,  caption: 'Spread 1 — Before we open the hood & six-stop map of the factory.' },
    { src: 'assets/making-of/spreads/s03.webp', thumb: 'assets/making-of/thumbs/t03.webp', short: '2 · Stack',  label: 'Spread 2 · Pages 4–5',    panoramic: true,  caption: 'Spread 2 — Translators all the way down: tracing one sentence across seven layers.' },
    { src: 'assets/making-of/spreads/s04.webp', thumb: 'assets/making-of/thumbs/t04.webp', short: '3 · Clocks', label: 'Spread 3 · Pages 6–7',    panoramic: true,  caption: 'Spread 3 — Two very different clocks (22 months vs. 2 hours) & ten workbenches inside one small book.' },
    { src: 'assets/making-of/spreads/s05.webp', thumb: 'assets/making-of/thumbs/t05.webp', short: '4 · Room',   label: 'Spread 4 · Pages 8–9',    panoramic: true,  caption: 'Spread 4 — Inside the writer’s room: 13 specialist sub-chats & the 5-story bake-off.' },
    { src: 'assets/making-of/spreads/s06.webp', thumb: 'assets/making-of/thumbs/t06.webp', short: '5 · Logic',  label: 'Spread 5 · Pages 10–11',  panoramic: true,  caption: 'Spread 5 — Why blank-slate critics catch blind spots & three subtle logic bugs shot down.' },
    { src: 'assets/making-of/spreads/s07.webp', thumb: 'assets/making-of/thumbs/t07.webp', short: '6 · Stage',  label: 'Spread 6 · Pages 12–13',  panoramic: true,  caption: 'Spread 6 — Staging choreography & age-3 developmental tweaks.' },
    { src: 'assets/making-of/spreads/s08.webp', thumb: 'assets/making-of/thumbs/t08.webp', short: '7 · Art',    label: 'Spread 7 · Pages 14–15',  panoramic: true,  caption: 'Spread 7 — Model-sheet & eyebrow-drift outtakes, plus the raster art vs. vector code wall.' },
    { src: 'assets/making-of/spreads/s09.webp', thumb: 'assets/making-of/thumbs/t09.webp', short: '8 · Icons',  label: 'Spread 8 · Pages 16–17',  panoramic: true,  caption: 'Spread 8 — Outside-in flood fill: cutting out four tiny icons with Pillow.' },
    { src: 'assets/making-of/spreads/s10.webp', thumb: 'assets/making-of/thumbs/t10.webp', short: '9 · Giants', label: 'Spread 9 · Pages 18–19',  panoramic: true,  caption: 'Spread 9 — 3,851 lines standing on millions of lines of free open-source engines.' },
    { src: 'assets/making-of/spreads/s11.webp', thumb: 'assets/making-of/thumbs/t11.webp', short: '10 · PDFs',  label: 'Spread 10 · Pages 20–21', panoramic: true,  caption: 'Spread 10 — Four other worlds rendered live by WeasyPrint right on the page.' },
    { src: 'assets/making-of/spreads/s12.webp', thumb: 'assets/making-of/thumbs/t12.webp', short: '11 · Type',  label: 'Spread 11 · Pages 22–23', panoramic: true,  caption: 'Spread 11 — Pillow & Poppler galleries, 4-line SVG curve math, and the single-story a microscope.' },
    { src: 'assets/making-of/spreads/s13.webp', thumb: 'assets/making-of/thumbs/t13.webp', short: '12 · Bleed', label: 'Spread 12 · Pages 24–25', panoramic: true,  caption: 'Spread 12 — Full-spread twilight blueprint: one master canvas, two pairs of CSS scissors, three PDFs.' },
    { src: 'assets/making-of/spreads/s14.webp', thumb: 'assets/making-of/thumbs/t14.webp', short: '13 · Eyes',  label: 'Spread 13 · Pages 26–27', panoramic: true,  caption: 'Spread 13 — Giving the builder eyes & the real case of the vanished SVG thought cloud.' },
    { src: 'assets/making-of/spreads/s15.webp', thumb: 'assets/making-of/thumbs/t15.webp', short: '14 · Human', label: 'Spread 14 · Pages 28–29', panoramic: true,  caption: 'Spread 14 — Three subtle catches only the author spotted, with before/after staircase proofs.' },
    { src: 'assets/making-of/spreads/s16.webp', thumb: 'assets/making-of/thumbs/t16.webp', short: '15 · Sweep', label: 'Spread 15 · Pages 30–31', panoramic: true,  caption: 'Spread 15 — Turning one reading-order catch into a 10-spread full-book sweep.' },
    { src: 'assets/making-of/spreads/s17.webp', thumb: 'assets/making-of/thumbs/t17.webp', short: '16 · Web',   label: 'Spread 16 · Pages 32–33', panoramic: true,  caption: 'Spread 16 — From print PDFs to shortbigwords.com in 31 minutes with plain JavaScript.' },
    { src: 'assets/making-of/spreads/s18.webp', thumb: 'assets/making-of/thumbs/t18.webp', short: '17 · Craft', label: 'Spread 17 · Pages 34–35', panoramic: true,  caption: 'Spread 17 — Making invisible mechanics testable (baseball & books) & the human vs. model ledger.' },
    { src: 'assets/making-of/spreads/s19.webp', thumb: 'assets/making-of/thumbs/t19.webp', short: '18 · Map',   label: 'Spread 18 · Pages 36–37', panoramic: true,  caption: 'Spread 18 — What “understanding it” actually means & five habits that made this work.' },
    { src: 'assets/making-of/spreads/s20.webp', thumb: 'assets/making-of/thumbs/t20.webp', short: '19 · Meta',  label: 'Spread 19 · Pages 38–39', panoramic: true,  caption: 'Spread 19 — Meta-colophon: built by the same machine, plus the open workshop repository map.' },
    { src: 'assets/making-of/spreads/s21.webp', thumb: 'assets/making-of/thumbs/t21.webp', short: 'Colophon',   label: 'Colophon · Page 40',      panoramic: false, caption: 'Page 40 — Quiet companion colophon.' },
    { src: 'assets/making-of/spreads/s22.webp', thumb: 'assets/making-of/thumbs/t22.webp', short: 'Back',       label: 'Back Cover',              panoramic: false, caption: 'Back Cover — 22 months of thinking, 13 subagents, 3,851 lines of code, 100% open to inspect.' }
  ];

  // 42 trimmed 8.5"x8.5" square stops in Single-Page Mode (Cover + pp. 1–40 + Back)
  const SINGLE_PAGES = Array.from({ length: 42 }, (_, idx) => {
    const spreadIdx = pageToSpread(idx);
    let label = `Page ${idx} of 40`;
    if (idx === 0) label = 'Front Cover';
    else if (idx === 1) label = 'Page 1 · Half-Title';
    else if (idx === 40) label = 'Page 40 · Colophon';
    else if (idx === 41) label = 'Back Cover';
    return {
      src: `assets/making-of/pages/p${String(idx).padStart(2, '0')}.webp`,
      label,
      panoramic: false,
      caption: `${label} — ${SPREADS[spreadIdx].caption}`
    };
  });

  function spreadToPage(sIdx) {
    if (sIdx <= 1) return sIdx;
    if (sIdx >= 21) return sIdx + 19; // 21 -> 40, 22 -> 41
    return (sIdx - 1) * 2;            // 2 -> 2, 13 -> 24, 20 -> 38
  }

  function pageToSpread(pIdx) {
    if (pIdx <= 1) return pIdx;
    if (pIdx >= 40) return pIdx - 19; // 40 -> 21, 41 -> 22
    return Math.floor(pIdx / 2) + 1;  // 2/3 -> 2, 24/25 -> 13
  }

  const shell = document.getElementById('readerShell');
  const stage = document.getElementById('readerStage');
  const bookFrame = document.getElementById('bookFrame');
  const bookImage = document.getElementById('bookImage');
  const bookCaption = document.getElementById('bookCaption');
  const labelEl = document.getElementById('readerLabel');
  const counterEl = document.getElementById('readerCounter');
  const scrubber = document.getElementById('readerScrubber');
  const btnPrev = document.getElementById('btnPrev');
  const btnNext = document.getElementById('btnNext');
  const btnPrevBar = document.getElementById('btnPrevBar');
  const btnNextBar = document.getElementById('btnNextBar');
  const zonePrev = document.getElementById('zonePrev');
  const zoneNext = document.getElementById('zoneNext');
  const btnModeSpread = document.getElementById('btnModeSpread');
  const btnModeSingle = document.getElementById('btnModeSingle');
  const btnThumbs = document.getElementById('btnThumbs');
  const thumbDrawer = document.getElementById('thumbDrawer');
  const thumbStrip = document.getElementById('thumbStrip');
  const btnFullscreen = document.getElementById('btnFullscreen');

  const state = {
    mode: window.matchMedia('(max-width: 780px)').matches ? 'single' : 'spread',
    index: 0,
    fullscreen: false
  };

  const preloaded = new Set();
  function preloadSrc(src) {
    if (!src || preloaded.has(src)) return;
    preloaded.add(src);
    const img = new Image();
    img.src = src;
  }

  function items() {
    return state.mode === 'spread' ? SPREADS : SINGLE_PAGES;
  }

  function buildThumbs() {
    thumbStrip.innerHTML = '';
    SPREADS.forEach((sp, sIdx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'thumb-item';
      btn.setAttribute('role', 'listitem');
      btn.dataset.spreadIndex = String(sIdx);
      btn.innerHTML = `<img src="${sp.thumb}" alt="" loading="lazy"><span>${sp.short}</span>`;
      btn.addEventListener('click', () => {
        goTo(state.mode === 'spread' ? sIdx : spreadToPage(sIdx));
      });
      thumbStrip.appendChild(btn);
    });
  }

  function syncActiveThumb() {
    const activeSpread = state.mode === 'spread' ? state.index : pageToSpread(state.index);
    thumbStrip.querySelectorAll('.thumb-item').forEach((btn, i) => {
      const active = i === activeSpread;
      btn.classList.toggle('is-active', active);
      if (active && !thumbDrawer.hidden) {
        btn.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
      }
    });
  }

  function updateHash() {
    const activeSpread = state.mode === 'spread' ? state.index : pageToSpread(state.index);
    if (window.location.hash.startsWith('#read')) {
      const targetHash = state.mode === 'spread'
        ? `#read/spread-${activeSpread}`
        : `#read/page-${state.index}`;
      if (window.location.hash !== targetHash) {
        history.replaceState(null, '', targetHash);
      }
    }
  }

  function render() {
    const list = items();
    const maxIdx = list.length - 1;
    state.index = Math.max(0, Math.min(maxIdx, state.index));
    const current = list[state.index];

    bookFrame.classList.toggle('is-spread', Boolean(current.panoramic));
    bookFrame.classList.toggle('is-square', !current.panoramic);
    bookFrame.classList.add('is-loading');

    const nextSrc = current.src;
    bookImage.onload = () => bookFrame.classList.remove('is-loading');
    bookImage.onerror = () => bookFrame.classList.remove('is-loading');
    if (bookImage.getAttribute('src') !== nextSrc) {
      bookImage.src = nextSrc;
    } else {
      bookFrame.classList.remove('is-loading');
    }
    bookImage.alt = current.caption;
    bookCaption.textContent = current.caption;

    labelEl.textContent = current.label;
    counterEl.textContent = `${state.index + 1} / ${list.length}`;

    scrubber.max = String(maxIdx);
    scrubber.value = String(state.index);
    scrubber.setAttribute('aria-valuetext', current.label);

    const atStart = state.index === 0;
    const atEnd = state.index === maxIdx;
    btnPrev.disabled = atStart;
    btnPrevBar.disabled = atStart;
    btnNext.disabled = atEnd;
    btnNextBar.disabled = atEnd;

    btnModeSpread.classList.toggle('is-active', state.mode === 'spread');
    btnModeSpread.setAttribute('aria-pressed', String(state.mode === 'spread'));
    btnModeSingle.classList.toggle('is-active', state.mode === 'single');
    btnModeSingle.setAttribute('aria-pressed', String(state.mode === 'single'));

    if (list[state.index + 1]) preloadSrc(list[state.index + 1].src);
    if (list[state.index + 2]) preloadSrc(list[state.index + 2].src);
    if (list[state.index - 1]) preloadSrc(list[state.index - 1].src);

    syncActiveThumb();
    updateHash();
  }

  function goTo(idx) { state.index = idx; render(); }
  function step(delta) { goTo(state.index + delta); }

  function setMode(nextMode) {
    if (state.mode === nextMode) return;
    state.index = nextMode === 'single' ? spreadToPage(state.index) : pageToSpread(state.index);
    state.mode = nextMode;
    render();
  }

  function jumpToSpread(spreadIdx) {
    goTo(state.mode === 'spread' ? spreadIdx : spreadToPage(spreadIdx));
    document.getElementById('read').scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(() => stage.focus({ preventScroll: true }), 350);
  }

  function applyFullscreenClass(active) {
    state.fullscreen = active;
    shell.classList.toggle('is-fullscreen', active);
    document.body.style.overflow = active ? 'hidden' : '';
    btnFullscreen.setAttribute('aria-pressed', String(active));
  }

  async function toggleFullscreen() {
    if (document.fullscreenElement === shell) {
      await document.exitFullscreen().catch(() => {});
      applyFullscreenClass(false);
      return;
    }
    if (state.fullscreen) { applyFullscreenClass(false); return; }
    if (shell.requestFullscreen) {
      try {
        await shell.requestFullscreen();
        applyFullscreenClass(true);
        return;
      } catch (_) {}
    }
    applyFullscreenClass(true);
  }

  document.addEventListener('fullscreenchange', () => {
    if (document.fullscreenElement !== shell && state.fullscreen) {
      applyFullscreenClass(false);
    }
  });

  btnPrev.addEventListener('click', () => step(-1));
  btnNext.addEventListener('click', () => step(1));
  btnPrevBar.addEventListener('click', () => step(-1));
  btnNextBar.addEventListener('click', () => step(1));
  zonePrev.addEventListener('click', () => step(-1));
  zoneNext.addEventListener('click', () => step(1));
  scrubber.addEventListener('input', (e) => goTo(Number(e.target.value)));
  btnModeSpread.addEventListener('click', () => setMode('spread'));
  btnModeSingle.addEventListener('click', () => setMode('single'));
  btnThumbs.addEventListener('click', () => {
    const opening = thumbDrawer.hidden;
    thumbDrawer.hidden = !opening;
    btnThumbs.setAttribute('aria-expanded', String(opening));
    if (opening) syncActiveThumb();
  });
  btnFullscreen.addEventListener('click', toggleFullscreen);

  let touchStartX = null;
  let touchStartY = null;
  stage.addEventListener('touchstart', (e) => {
    if (e.touches.length !== 1) return;
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
  }, { passive: true });
  stage.addEventListener('touchend', (e) => {
    if (touchStartX === null || e.changedTouches.length !== 1) return;
    const dx = e.changedTouches[0].clientX - touchStartX;
    const dy = e.changedTouches[0].clientY - touchStartY;
    touchStartX = null;
    touchStartY = null;
    if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.2) {
      step(dx < 0 ? 1 : -1);
    }
  }, { passive: true });

  document.addEventListener('keydown', (e) => {
    const tag = document.activeElement && document.activeElement.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (e.key === 'Escape' && state.fullscreen) {
      e.preventDefault(); toggleFullscreen(); return;
    }
    const rect = stage.getBoundingClientRect();
    const visible = rect.top < window.innerHeight * 0.78 && rect.bottom > window.innerHeight * 0.22;
    const focused = shell.contains(document.activeElement);
    if (!state.fullscreen && !visible && !focused) return;
    if (e.key === 'ArrowRight' || (e.key === ' ' && focused)) {
      e.preventDefault(); step(1);
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault(); step(-1);
    } else if (e.key === 'Home' && focused) {
      e.preventDefault(); goTo(0);
    } else if (e.key === 'End' && focused) {
      e.preventDefault(); goTo(items().length - 1);
    } else if ((e.key === 'f' || e.key === 'F') && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault(); toggleFullscreen();
    }
  });

  document.querySelectorAll('[data-open-book]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.preventDefault();
      jumpToSpread(Number(el.dataset.openBook || '0'));
    });
  });

  function applyInitialHash() {
    const hash = window.location.hash;
    const mSpread = hash.match(/^#read\/spread-(\d+)$/);
    const mPage = hash.match(/^#read\/page-(\d+)$/);
    if (mSpread) { state.mode = 'spread'; state.index = Number(mSpread[1]); }
    else if (mPage) { state.mode = 'single'; state.index = Number(mPage[1]); }
  }

  buildThumbs();
  applyInitialHash();
  render();
})();
