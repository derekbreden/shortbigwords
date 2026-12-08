(() => {
  'use strict';

  // 19 stops in Spread Mode (exact match to Short_Big_Words_Book_2_Reader_Spreads.pdf)
  const SPREADS = [
    {
      src: 'assets/book-2/spreads/s00.webp',
      thumb: 'assets/book-2/thumbs/t00.webp',
      short: 'Cover',
      label: 'Front Cover',
      panoramic: false,
      caption: 'Front Cover — Short Big Words: From Here, by Derek Bredensteiner. A cream cottage in gentle rain with a dry L-shaped covered porch, a warm cedar privacy fence, and a charcoal cat sitting dry on flagstones.'
    },
    {
      src: 'assets/book-2/spreads/s01.webp',
      thumb: 'assets/book-2/thumbs/t01.webp',
      short: 'Half-Title',
      label: 'Half-Title · Page 1',
      panoramic: false,
      caption: 'Page 1 — Short Big Words: From Here, with the dry charcoal cat watching one splashing raindrop.'
    },
    {
      src: 'assets/book-2/spreads/s02.webp',
      thumb: 'assets/book-2/thumbs/t02.webp',
      short: '1 · Title',
      label: 'Spread 1 · Pages 2–3',
      panoramic: true,
      caption: 'Spread 1 — Dedication: “For Great Grandpa Gary — who enjoys the rain.” Title page showing Pip and Kit playing a flat tile game indoors with the dry charcoal cat visible through the window.'
    },
    {
      src: 'assets/book-2/spreads/s03.webp',
      thumb: 'assets/book-2/thumbs/t03.webp',
      short: '2 · Table',
      label: 'Spread 2 · Pages 4–5',
      panoramic: true,
      caption: 'Spread 2 — One shared wooden table. Pip stands above looking at a blue cup: “From here, I see a cup.” Kit sits underneath looking at a ball: “From here, I see a ball.” Same table. Two views.'
    },
    {
      src: 'assets/book-2/spreads/s04.webp',
      thumb: 'assets/book-2/thumbs/t04.webp',
      short: '3 · Wet/Dry',
      label: 'Spread 3 · Pages 6–7',
      panoramic: true,
      caption: 'Spread 3 — Two enclosed rooms connected by an open archway. Pip points out the left window at rain: “Look! It’s wet out.” Kit points out the right window at the dry covered porch and cat: “No. It’s dry.”'
    },
    {
      src: 'assets/book-2/spreads/s05.webp',
      thumb: 'assets/book-2/thumbs/t05.webp',
      short: '4 · Again!',
      label: 'Spread 4 · Pages 8–9',
      panoramic: true,
      caption: 'Spread 4 — Close-ups at each window. Pip pictures a rain cloud: “Dry? Look again!” Kit pictures the dry cat (who is licking a paw outside): “Still dry! Not one drop!”'
    },
    {
      src: 'assets/book-2/spreads/s06.webp',
      thumb: 'assets/book-2/thumbs/t06.webp',
      short: '5 · Argue',
      label: 'Spread 5 · Pages 10–11',
      panoramic: true,
      caption: 'Spread 5 — Pip: “You’re making it up! I see wet grass!” Kit: “I’m not! I see dry stone!”'
    },
    {
      src: 'assets/book-2/spreads/s07.webp',
      thumb: 'assets/book-2/thumbs/t07.webp',
      short: '6 · Trade!',
      label: 'Spread 6 · Pages 12–13',
      panoramic: true,
      caption: 'Spread 6 — Closer at the open central archway. Pip: “Come look here!” Kit: “No—come look here! Wait—let’s trade!”'
    },
    {
      src: 'assets/book-2/spreads/s08.webp',
      thumb: 'assets/book-2/thumbs/t08.webp',
      short: '7 · Whoosh!',
      label: 'Spread 7 · Pages 14–15',
      panoramic: true,
      caption: 'Spread 7 — Pip and Kit sprint across the open archway to trade rooms (“Tap-tap-tap! Whoosh!”), startling the charcoal cat outside into a spiky arched-back hop.'
    },
    {
      src: 'assets/book-2/spreads/s09.webp',
      thumb: 'assets/book-2/thumbs/t09.webp',
      short: '8 · Wait—',
      label: 'Spread 8 · Pages 16–17',
      panoramic: true,
      caption: 'Spread 8 — Swapped rooms! Kit stares at the rain: “Wait—it’s soaking wet!” Pip stares at the dry porch and crouched cat: “Wait—it’s totally dry!”'
    },
    {
      src: 'assets/book-2/spreads/s10.webp',
      thumb: 'assets/book-2/thumbs/t10.webp',
      short: '9 · Both?!',
      label: 'Spread 9 · Pages 18–19',
      panoramic: true,
      caption: 'Spread 9 — Kit: “It IS wet!” Pip: “It IS dry! How can it be both?!” Outside, the cat stares completely deadpan.'
    },
    {
      src: 'assets/book-2/spreads/s11.webp',
      thumb: 'assets/book-2/thumbs/t11.webp',
      short: '10 · Door',
      label: 'Spread 10 · Pages 20–21',
      panoramic: true,
      caption: 'Spread 10 — Inside facing the solid tan front door (dry porch window on the left, rainy room visible through the archway on the right). Pip: “Come on—let’s go look!” Kit reaches for the knob: “Let’s see the whole yard!”'
    },
    {
      src: 'assets/book-2/spreads/s12.webp',
      thumb: 'assets/book-2/thumbs/t12.webp',
      short: '11 · Whole',
      label: 'Spread 11 · Pages 22–23',
      panoramic: true,
      caption: 'Spread 11 — Outside on the dry covered front porch! A merged thought cloud holds both rain and dry cat side-by-side. Pip: “Same yard. Same rain.” Kit: “Two views—one whole yard!”'
    },
    {
      src: 'assets/book-2/spreads/s13.webp',
      thumb: 'assets/book-2/thumbs/t13.webp',
      short: '12 · Edge',
      label: 'Spread 12 · Pages 24–25',
      panoramic: true,
      caption: 'Spread 12 — Pip stands dry beside the porch post reaching into the falling drip line: “Wet there.” Kit points down at the dry flagstones: “Dry here. Right next to each other!”'
    },
    {
      src: 'assets/book-2/spreads/s14.webp',
      thumb: 'assets/book-2/thumbs/t14.webp',
      short: '13 · Seed',
      label: 'Spread 13 · Pages 26–27',
      panoramic: true,
      caption: 'Spread 13 — Rain tapers as golden light breaks through; the cat curls up asleep. Sitting together on the dry porch, Kit says: “Same place—one view from here isn’t the whole, so I move to see more.” Pip smiles: “Good thing we moved.”'
    },
    {
      src: 'assets/book-2/spreads/s15.webp',
      thumb: 'assets/book-2/thumbs/t15.webp',
      short: '14 · Roof!',
      label: 'Spread 14 · Pages 28–29',
      panoramic: true,
      caption: 'Spread 14 — Rain stopped! Out on the sunlit lawn, Pip points up at a striped hot-air balloon: “Oh—look! A balloon!” Still under the porch roof, Kit cranes straight up at the overhang: “Where?! I just see the roof!”'
    },
    {
      src: 'assets/book-2/spreads/s16.webp',
      thumb: 'assets/book-2/thumbs/t16.webp',
      short: '15 · Sky',
      label: 'Spread 15 · Pages 30–31',
      panoramic: true,
      caption: 'Spread 15 — Out together in the wide golden meadow as the balloon drifts higher. Pip: “New view?” Kit: “Oh! From here, I see it too!” Same sky. Better view.'
    },
    {
      src: 'assets/book-2/spreads/s17.webp',
      thumb: 'assets/book-2/thumbs/t17.webp',
      short: 'Colophon',
      label: 'Colophon · Page 32',
      panoramic: false,
      caption: 'Page 32 — Quiet colophon with a tiny striped hot-air balloon and charcoal cat above “Short Big Words · Book 2”.'
    },
    {
      src: 'assets/book-2/spreads/s18.webp',
      thumb: 'assets/book-2/thumbs/t18.webp',
      short: 'Back',
      label: 'Back Cover',
      panoramic: false,
      caption: 'Back Cover — here · see · view · same · whole. “Same place—one view from here isn’t the whole, so I move to see more.”'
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
      src: `assets/book-2/pages/p${String(idx).padStart(2, '0')}.webp`,
      label,
      panoramic: false,
      caption: `${label} — ${SPREADS[spreadIdx].caption}`
    };
  });

  function spreadToPage(sIdx) {
    if (sIdx <= 1) return sIdx;
    if (sIdx >= 17) return sIdx + 15;
    return (sIdx - 1) * 2;
  }

  function pageToSpread(pIdx) {
    if (pIdx <= 1) return pIdx;
    if (pIdx >= 32) return pIdx - 15;
    return Math.floor(pIdx / 2) + 1;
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
        if (state.mode === 'spread') goTo(sIdx);
        else goTo(spreadToPage(sIdx));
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
    if (state.fullscreen) {
      applyFullscreenClass(false);
      return;
    }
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
    const nativeFs = document.fullscreenElement === shell;
    if (!nativeFs && state.fullscreen) applyFullscreenClass(false);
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

  document.querySelectorAll('[data-open-book]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.preventDefault();
      jumpToSpread(Number(el.dataset.openBook || '0'));
    });
  });

  document.querySelectorAll('[data-jump-spread]').forEach((el) => {
    el.addEventListener('click', (e) => {
      e.stopPropagation();
      jumpToSpread(Number(el.dataset.jumpSpread));
    });
  });

  const pills = document.querySelectorAll('.word-pill');
  const cards = document.querySelectorAll('.word-card');

  function activateWord(word) {
    pills.forEach((p) => p.classList.toggle('is-active', p.dataset.word === word));
    cards.forEach((c) => c.classList.toggle('is-active', c.dataset.wordCard === word));
  }

  pills.forEach((pill) => pill.addEventListener('click', () => activateWord(pill.dataset.word)));
  cards.forEach((card) => {
    card.addEventListener('click', () => activateWord(card.dataset.wordCard));
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        activateWord(card.dataset.wordCard);
      }
    });
  });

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
