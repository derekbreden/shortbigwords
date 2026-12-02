(() => {
  'use strict';

  // 19 stops in Spread Mode (exact match to Short_Big_Words_Reader_Spreads.pdf)
  const SPREADS = [
    {
      src: 'assets/book-1/spreads/s00.webp',
      thumb: 'assets/book-1/thumbs/t00.webp',
      short: 'Cover',
      label: 'Front Cover',
      panoramic: false,
      caption: 'Front Cover — Short Big Words: It’s Getting Dark, by Derek Bredensteiner. Pip and Kit stand in twilight grass beneath a single glowing firefly.'
    },
    {
      src: 'assets/book-1/spreads/s01.webp',
      thumb: 'assets/book-1/thumbs/t01.webp',
      short: 'Half-Title',
      label: 'Half-Title · Page 1',
      panoramic: false,
      caption: 'Page 1 — Short Big Words: It’s Getting Dark, with Pip and Kit’s play ball resting in the grass.'
    },
    {
      src: 'assets/book-1/spreads/s02.webp',
      thumb: 'assets/book-1/thumbs/t02.webp',
      short: '1 · Title',
      label: 'Spread 1 · Pages 2–3',
      panoramic: true,
      caption: 'Spread 1 — Dedication: “For Elliott — who asks good questions.” Title page showing Pip and Kit playing catch.'
    },
    {
      src: 'assets/book-1/spreads/s03.webp',
      thumb: 'assets/book-1/thumbs/t03.webp',
      short: '2 · Catch!',
      label: 'Spread 2 · Pages 4–5',
      panoramic: true,
      caption: 'Spread 2 — Pip calls “Catch!” (“Some things we say out loud.”) Kit pictures a high bouncing ball inside a dashed thought cloud (“Some things stay inside our heads.”).'
    },
    {
      src: 'assets/book-1/spreads/s04.webp',
      thumb: 'assets/book-1/thumbs/t04.webp',
      short: '3 · Dark',
      label: 'Spread 3 · Pages 6–7',
      panoramic: true,
      caption: 'Spread 3 — Pip thinks of the setting sun and says “It’s getting dark.” Kit glances sideways while picturing a house inside a terracotta thought cloud.'
    },
    {
      src: 'assets/book-1/spreads/s05.webp',
      thumb: 'assets/book-1/thumbs/t05.webp',
      short: '4 · Wait.',
      label: 'Spread 4 · Pages 8–9',
      panoramic: true,
      caption: 'Spread 4 — Kit begins walking away with the ball, then stops and turns back: “Wait. Why did you say that?”'
    },
    {
      src: 'assets/book-1/spreads/s06.webp',
      thumb: 'assets/book-1/thumbs/t06.webp',
      short: '5 · Clarify',
      label: 'Spread 5 · Pages 10–11',
      panoramic: true,
      caption: 'Spread 5 — Pip: “Why do you ask?” Kit: “To clarify.” Pip: “Why clarify?” Kit: “I don’t assume to know.”'
    },
    {
      src: 'assets/book-1/spreads/s07.webp',
      thumb: 'assets/book-1/thumbs/t07.webp',
      short: '6 · Intend?',
      label: 'Spread 6 · Pages 12–13',
      panoramic: true,
      caption: 'Spread 6 — Pip: “What don’t you know?” Kit: “What you intend.” Pip: “What do I intend?” Kit: “That’s what I’m asking!”'
    },
    {
      src: 'assets/book-1/spreads/s08.webp',
      thumb: 'assets/book-1/thumbs/t08.webp',
      short: '7 · Inside?',
      label: 'Spread 7 · Pages 14–15',
      panoramic: true,
      caption: 'Spread 7 — Kit points up to the house thought cloud: “Help me clarify. Did you intend to imply it’s time to go inside?”'
    },
    {
      src: 'assets/book-1/spreads/s09.webp',
      thumb: 'assets/book-1/thumbs/t09.webp',
      short: '8 · POP!',
      label: 'Spread 8 · Pages 16–17',
      panoramic: true,
      caption: 'Spread 8 — Pip: “No! We don’t have to go in yet.” Kit’s house cloud pops! Kit: “Phew! ...Wait.”'
    },
    {
      src: 'assets/book-1/spreads/s10.webp',
      thumb: 'assets/book-1/thumbs/t10.webp',
      short: '9 · Light?',
      label: 'Spread 9 · Pages 18–19',
      panoramic: true,
      caption: 'Spread 9 — Kit looks at the ball in the dim grass while picturing a flashlight: “Did you intend to imply we need a flashlight?”'
    },
    {
      src: 'assets/book-1/spreads/s11.webp',
      thumb: 'assets/book-1/thumbs/t11.webp',
      short: '10 · At all?',
      label: 'Spread 10 · Pages 20–21',
      panoramic: true,
      caption: 'Spread 10 — Pip scoops up the ball: “No! I can still see it fine.” POP! Kit looks up closely: “Wait... did you intend to imply anything at all?”'
    },
    {
      src: 'assets/book-1/spreads/s12.webp',
      thumb: 'assets/book-1/thumbs/t12.webp',
      short: '11 · Look!',
      label: 'Spread 11 · Pages 22–23',
      panoramic: true,
      caption: 'Spread 11 — Pip laughs with only the sunset inside the thought cloud: “No! I didn’t intend to imply. I just said what I saw. Oh—look!” A first firefly glows in the grass.'
    },
    {
      src: 'assets/book-1/spreads/s13.webp',
      thumb: 'assets/book-1/thumbs/t13.webp',
      short: '12 · Fireflies',
      label: 'Spread 12 · Pages 24–25',
      panoramic: true,
      caption: 'Spread 12 — Golden fireflies fill the night sky! Pip: “Fireflies! Good thing you didn’t go inside.” Kit: “Good thing I didn’t assume.”'
    },
    {
      src: 'assets/book-1/spreads/s14.webp',
      thumb: 'assets/book-1/thumbs/t14.webp',
      short: '13 · Seed',
      label: 'Spread 13 · Pages 26–27',
      panoramic: true,
      caption: 'Spread 13 — Sitting together among the fireflies. Pip: “Why do you ask?” Kit: “I ask to clarify because I don’t assume to know if you intend to imply.”'
    },
    {
      src: 'assets/book-1/spreads/s15.webp',
      thumb: 'assets/book-1/thumbs/t15.webp',
      short: '14 · Chilly',
      label: 'Spread 14 · Pages 28–29',
      panoramic: true,
      caption: 'Spread 14 — A cool breeze drifts past. Pip shivers while picturing the warm house: “Brrr... it’s getting chilly.” Kit glances back with a knowing smile.'
    },
    {
      src: 'assets/book-1/spreads/s16.webp',
      thumb: 'assets/book-1/thumbs/t16.webp',
      short: '15 · Home',
      label: 'Spread 15 · Pages 30–31',
      panoramic: true,
      caption: 'Spread 15 — Kit: “Just to clarify— Did you intend to imply it’s time to go inside?” Pip: “This time? Yes!” Kit: “Now I know.” Both thought clouds merge into one warm house as they walk home hand in hand.'
    },
    {
      src: 'assets/book-1/spreads/s17.webp',
      thumb: 'assets/book-1/thumbs/t17.webp',
      short: 'Colophon',
      label: 'Colophon · Page 32',
      panoramic: false,
      caption: 'Page 32 — Quiet colophon with one tiny glowing firefly above “Short Big Words · Book 1”.'
    },
    {
      src: 'assets/book-1/spreads/s18.webp',
      thumb: 'assets/book-1/thumbs/t18.webp',
      short: 'Back',
      label: 'Back Cover',
      panoramic: false,
      caption: 'Back Cover — imply · intend · assume · clarify · know. “I ask to clarify because I don’t assume to know if you intend to imply.”'
    }
  ];

  // 34 trimmed 8.5"x8.5" square stops in Single-Page Mode (Cover + pp. 1–32 + Back)
  const SINGLE_PAGES = Array.from({ length: 34 }, (_, idx) => {
    const spreadIdx = pageToSpread(idx);
    let label = `Page ${idx} of 32`;
    if (idx === 0) label = 'Front Cover';
    else if (idx === 1) label = 'Page 1 · Half-Title';
    else if (idx === 32) label = 'Page 32 · Colophon';
    else if (idx === 33) label = 'Back Cover';
    return {
      src: `assets/book-1/pages/p${String(idx).padStart(2, '0')}.webp`,
      label,
      panoramic: false,
      caption: `${label} — ${SPREADS[spreadIdx].caption}`
    };
  });

  function spreadToPage(sIdx) {
    if (sIdx <= 1) return sIdx;
    if (sIdx >= 17) return sIdx + 15; // 17 -> 32, 18 -> 33
    return (sIdx - 1) * 2;            // 2 -> 2, 6 -> 10, 16 -> 30
  }

  function pageToSpread(pIdx) {
    if (pIdx <= 1) return pIdx;
    if (pIdx >= 32) return pIdx - 15; // 32 -> 17, 33 -> 18
    return Math.floor(pIdx / 2) + 1;  // 2/3 -> 2, 10/11 -> 6, 30/31 -> 16
  }

  // DOM elements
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

  // Default to Single-Page on compact mobile screens for crisp legibility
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
        if (state.mode === 'spread') {
          goTo(sIdx);
        } else {
          goTo(spreadToPage(sIdx));
        }
      });
      thumbStrip.appendChild(btn);
    });
  }

  function syncActiveThumb() {
    const activeSpread = state.mode === 'spread' ? state.index : pageToSpread(state.index);
    const buttons = thumbStrip.querySelectorAll('.thumb-item');
    buttons.forEach((btn, i) => {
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

    // Preload immediate neighbors for zero-latency page turns
    if (list[state.index + 1]) preloadSrc(list[state.index + 1].src);
    if (list[state.index + 2]) preloadSrc(list[state.index + 2].src);
    if (list[state.index - 1]) preloadSrc(list[state.index - 1].src);

    syncActiveThumb();
    updateHash();
  }

  function goTo(idx) {
    state.index = idx;
    render();
  }

  function step(delta) {
    goTo(state.index + delta);
  }

  function setMode(nextMode) {
    if (state.mode === nextMode) return;
    if (nextMode === 'single') {
      state.index = spreadToPage(state.index);
    } else {
      state.index = pageToSpread(state.index);
    }
    state.mode = nextMode;
    render();
  }

  function jumpToSpread(spreadIdx) {
    if (state.mode === 'spread') {
      goTo(spreadIdx);
    } else {
      goTo(spreadToPage(spreadIdx));
    }
    document.getElementById('read').scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(() => stage.focus({ preventScroll: true }), 350);
  }

  // Fullscreen with clean theater fallback (handles iOS Safari smoothly)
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
    if (state.fullscreen) {
      applyFullscreenClass(false);
      return;
    }
    if (shell.requestFullscreen) {
      try {
        await shell.requestFullscreen();
        applyFullscreenClass(true);
        return;
      } catch (_) {
        // Fallback to fixed theater fullscreen
      }
    }
    applyFullscreenClass(true);
  }

  document.addEventListener('fullscreenchange', () => {
    const nativeFs = document.fullscreenElement === shell;
    if (!nativeFs && state.fullscreen) {
      applyFullscreenClass(false);
    }
  });

  // Event bindings
  btnPrev.addEventListener('click', () => step(-1));
  btnNext.addEventListener('click', () => step(1));
  btnPrevBar.addEventListener('click', () => step(-1));
  btnNextBar.addEventListener('click', () => step(1));
  zonePrev.addEventListener('click', () => step(-1));
  zoneNext.addEventListener('click', () => step(1));

  scrubber.addEventListener('input', (e) => {
    goTo(Number(e.target.value));
  });

  btnModeSpread.addEventListener('click', () => setMode('spread'));
  btnModeSingle.addEventListener('click', () => setMode('single'));

  btnThumbs.addEventListener('click', () => {
    const opening = thumbDrawer.hidden;
    thumbDrawer.hidden = !opening;
    btnThumbs.setAttribute('aria-expanded', String(opening));
    if (opening) syncActiveThumb();
  });

  btnFullscreen.addEventListener('click', toggleFullscreen);

  // Touch swipe navigation on book stage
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

  // Keyboard shortcuts when reader is focused, fullscreen, or prominently in view
  document.addEventListener('keydown', (e) => {
    const tag = document.activeElement && document.activeElement.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

    if (e.key === 'Escape' && state.fullscreen) {
      e.preventDefault();
      toggleFullscreen();
      return;
    }

    const rect = stage.getBoundingClientRect();
    const readerVisible = rect.top < window.innerHeight * 0.78 && rect.bottom > window.innerHeight * 0.22;
    const readerFocused = shell.contains(document.activeElement);
    if (!state.fullscreen && !readerVisible && !readerFocused) return;

    if (e.key === 'ArrowRight' || (e.key === ' ' && readerFocused)) {
      e.preventDefault();
      step(1);
    } else if (e.key === 'ArrowLeft') {
      e.preventDefault();
      step(-1);
    } else if (e.key === 'Home' && readerFocused) {
      e.preventDefault();
      goTo(0);
    } else if (e.key === 'End' && readerFocused) {
      e.preventDefault();
      goTo(items().length - 1);
    } else if ((e.key === 'f' || e.key === 'F') && !e.metaKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      toggleFullscreen();
    }
  });

  // Hero & Series "Open book" buttons + Five-Word "Jump to Spread" buttons
  document.querySelectorAll('[data-open-book]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.preventDefault();
      const targetSpread = Number(el.dataset.openBook || '0');
      jumpToSpread(targetSpread);
    });
  });

  document.querySelectorAll('[data-jump-spread]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      jumpToSpread(Number(el.dataset.jumpSpread));
    });
  });

  // Interactive Five-Word Circuit sync between sentence pills & cards
  const pills = document.querySelectorAll('.word-pill');
  const cards = document.querySelectorAll('.word-card');

  function activateWord(word) {
    pills.forEach((p) => p.classList.toggle('is-active', p.dataset.word === word));
    cards.forEach((c) => c.classList.toggle('is-active', c.dataset.wordCard === word));
  }

  pills.forEach((pill) => {
    pill.addEventListener('click', () => activateWord(pill.dataset.word));
  });

  cards.forEach((card) => {
    card.addEventListener('click', () => activateWord(card.dataset.wordCard));
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        activateWord(card.dataset.wordCard);
      }
    });
  });

  // Support deep links like #read/spread-7 or #read/page-12
  function applyInitialHash() {
    const hash = window.location.hash;
    const mSpread = hash.match(/^#read\/spread-(\d+)$/);
    const mPage = hash.match(/^#read\/page-(\d+)$/);
    if (mSpread) {
      state.mode = 'spread';
      state.index = Number(mSpread[1]);
    } else if (mPage) {
      state.mode = 'single';
      state.index = Number(mPage[1]);
    }
  }

  buildThumbs();
  applyInitialHash();
  render();
})();
