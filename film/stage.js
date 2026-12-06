/**
 * Deterministic 30 fps Living-Stills Cinema Engine for
 * "Short Big Words: It's Getting Dark".
 *
 * Exposes window.renderFrame(frame, options) -> telemetry state.
 * Supports ?play and ?t=<sec> in a normal browser for live scrubbing.
 */

const W = 1920;
const H = 1080;
const PANO_W = 1656;          // 17.25" @ 96 DPI
const PANO_H = 924.28;        // 9.6279" @ 96 DPI (preserving 9.12% top sky headroom!)
const Y_OFF_IN = 0.8779;      // print y_in -> 16:9 pano y_in
const DPI = 96;

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const lerp = (a, b, t) => a + (b - a) * t;
const invLerp = (a, b, v) => clamp((v - a) / (b - a || 1e-6), 0, 1);
const smoother = (p) => { p = clamp(p, 0, 1); return p * p * p * (10 + p * (-15 + 6 * p)); };
const outCubic = (p) => { p = clamp(p, 0, 1); return 1 - Math.pow(1 - p, 3); };
const outBack = (p, s = 1.25) => { p = clamp(p, 0, 1); const u = p - 1; return 1 + (s + 1) * u * u * u + s * u * u; };

function inX(xIn) { return xIn * DPI; }
function inY(yIn) { return (yIn + Y_OFF_IN) * DPI; }
function ptPx(pt) { return pt * (DPI / 72); }

function applyCamera(camEl, cxPct, cyPct, scale) {
  const s = Math.max(1.0, scale);
  const half = 50.0 / s;
  const cx = clamp(cxPct, half, 100.0 - half);
  const cy = clamp(cyPct, half, 100.0 - half);
  const tx = (50.0 - cx * s) * (W / 100.0);
  const ty = (50.0 - cy * s) * (H / 100.0);
  // Use 2D translate (not translate3d) so offline Chromium re-rasterizes vector text razor-sharp!
  camEl.style.transform = `translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px) scale(${s.toFixed(5)})`;
  return { cx, cy, scale: s };
}

function escapeHtml(s) {
  return s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
}

function styleText(text) {
  return escapeHtml(text).replace(/\*([^*]+)\*/g, '<em>$1</em>');
}

let tailClipCounter = 0;

function tailSvgHtml(tail, fillCol, borderCol) {
  // Border is 3.06px. SVGs are positioned 1px inside padding box so border spans [1.0 .. 4.06],
  // centerline = 2.53. Clipping ONLY the stroked V-path strictly outside the inner padding edge
  // (y >= 1.0 / x >= 1.0 / x <= 22.0) guarantees ZERO stroke horns inside the white bubble!
  const cid = `tc_${++tailClipCounter}`;
  if (tail === 'down-left') {
    return `<svg class="b-tail b-tail-dl" width="28" height="22" viewBox="0 0 28 22"><defs><clipPath id="${cid}"><rect x="-2" y="1.0" width="32" height="24"/></clipPath></defs><path d="M 7,0 L 3,19.5 L 23,0 Z" fill="${fillCol}"/><path d="M 7,2.53 L 3,19.5 L 23,2.53" fill="none" stroke="${borderCol}" stroke-width="3.06" stroke-linejoin="round" stroke-linecap="round" clip-path="url(#${cid})"/></svg>`;
  }
  if (tail === 'down-right') {
    return `<svg class="b-tail b-tail-dr" width="28" height="22" viewBox="0 0 28 22"><defs><clipPath id="${cid}"><rect x="-2" y="1.0" width="32" height="24"/></clipPath></defs><path d="M 5,0 L 25,19.5 L 21,0 Z" fill="${fillCol}"/><path d="M 5,2.53 L 25,19.5 L 21,2.53" fill="none" stroke="${borderCol}" stroke-width="3.06" stroke-linejoin="round" stroke-linecap="round" clip-path="url(#${cid})"/></svg>`;
  }
  if (tail === 'down-center') {
    return `<svg class="b-tail b-tail-dc" width="28" height="22" viewBox="0 0 28 22"><defs><clipPath id="${cid}"><rect x="-2" y="1.0" width="32" height="24"/></clipPath></defs><path d="M 5,0 L 14,19.5 L 23,0 Z" fill="${fillCol}"/><path d="M 5,2.53 L 14,19.5 L 23,2.53" fill="none" stroke="${borderCol}" stroke-width="3.06" stroke-linejoin="round" stroke-linecap="round" clip-path="url(#${cid})"/></svg>`;
  }
  if (tail === 'right') {
    return `<svg class="b-tail b-tail-r" width="23" height="24" viewBox="0 0 23 24"><defs><clipPath id="${cid}"><rect x="1.0" y="-2" width="25" height="28"/></clipPath></defs><path d="M 0,5 L 20.5,12 L 0,19 Z" fill="${fillCol}"/><path d="M 2.53,5 L 20.5,12 L 2.53,19" fill="none" stroke="${borderCol}" stroke-width="3.06" stroke-linejoin="round" stroke-linecap="round" clip-path="url(#${cid})"/></svg>`;
  }
  if (tail === 'left') {
    return `<svg class="b-tail b-tail-l" width="23" height="24" viewBox="0 0 23 24"><defs><clipPath id="${cid}"><rect x="-3" y="-2" width="25" height="28"/></clipPath></defs><path d="M 23,5 L 2.5,12 L 23,19 Z" fill="${fillCol}"/><path d="M 20.47,5 L 2.5,12 L 20.47,19" fill="none" stroke="${borderCol}" stroke-width="3.06" stroke-linejoin="round" stroke-linecap="round" clip-path="url(#${cid})"/></svg>`;
  }
  return '';
}

function tailOrigin(tail) {
  if (tail === 'down-left') return '18% 100%';
  if (tail === 'down-right') return '82% 100%';
  if (tail === 'down-center') return '50% 100%';
  if (tail === 'right') return '100% 50%';
  if (tail === 'left') return '0% 50%';
  return '50% 50%';
}

function makeBubbleHtml({ id, text, htmlBody, speaker, xPx, yPx, maxWPx, tail = 'down-left', fontPx, night = false, align = 'left' }) {
  const borderCol = speaker === 'pip' ? '#2F5D8C' : '#B85233';
  const fillCol = night ? '#FAF6EE' : '#FDFBF7';
  const cls = `bubble bubble-${speaker}` + (night ? ' bubble-night' : '');
  const body = htmlBody ?? styleText(text);
  return `<div id="${id}" class="${cls}" data-track="overlay" style="left:${xPx.toFixed(1)}px; top:${yPx.toFixed(1)}px; max-width:${maxWPx.toFixed(1)}px; background:${fillCol}; border-color:${borderCol}; font-size:${fontPx.toFixed(1)}px; text-align:${align}; transform-origin:${tailOrigin(tail)}; opacity:0;">
    <div class="b-text">${body}</div>
    ${tailSvgHtml(tail, fillCol, borderCol)}
  </div>`;
}

function panoBubble(opts) {
  return makeBubbleHtml({
    ...opts,
    xPx: inX(opts.x),
    yPx: inY(opts.y),
    maxWPx: inX(opts.maxW ?? 4.2),
    fontPx: ptPx(opts.pt ?? 20.5),
  });
}

function coreWordSlot(word) {
  return `<span class="core-slot" data-core="${word}"><span class="core-spacer">${word}</span><span class="core-reg">${word}</span><span class="core-bold">${word}</span><svg class="core-underline" viewBox="0 0 100 6" preserveAspectRatio="none"><path d="M 2,3.5 Q 50,1.5 98,3.5" fill="none" stroke="#D9A438" stroke-width="2.4" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg></span>`;
}

function makeCloudHtml({ id, speaker, xPx, yPx, wPx, hPx, innerHtml = '', questionMark = false, sideQ = false, trail = 'down-center', merged = false, night = false }) {
  let stroke, fill;
  const pipS = night ? '#8CB3D9' : '#2F5D8C';
  const kitS = night ? '#E0866B' : '#B85233';
  if (merged) {
    stroke = night ? '#7DB399' : '#4E7A65';
    fill = night ? 'rgba(244,247,239,0.96)' : 'rgba(242,245,236,0.94)';
  } else if (speaker === 'pip') {
    stroke = night ? '#6090BF' : '#2F5D8C';
    fill = night ? 'rgba(236,243,250,0.96)' : 'rgba(232,240,246,0.94)';
  } else {
    stroke = night ? '#E0866B' : '#B85233';
    fill = night ? 'rgba(250,238,233,0.96)' : 'rgba(248,234,228,0.94)';
  }

  const cloudSvg = merged
    ? `<svg class="cloud-svg" viewBox="0 0 320 205">
         <g class="mc-pip"><path d="M 88,148 C 56,150 40,126 48,100 C 42,74 66,50 98,56 C 112,34 150,32 168,52 C 190,40 218,56 220,84 C 234,96 232,124 214,138 C 206,154 180,158 160,148 C 142,158 108,158 88,148 Z" fill="rgba(232,240,246,0.60)" stroke="${pipS}" stroke-width="2.2" stroke-dasharray="7 6" stroke-linecap="round"/></g>
         <g class="mc-kit"><path d="M 152,148 C 122,150 104,126 112,100 C 106,74 130,50 162,56 C 176,34 214,32 232,52 C 254,40 282,56 284,84 C 296,96 294,124 276,138 C 268,154 242,158 222,148 C 204,158 172,158 152,148 Z" fill="rgba(248,234,228,0.60)" stroke="${kitS}" stroke-width="2.2" stroke-dasharray="7 6" stroke-linecap="round"/></g>
         <g class="mc-sage"><path d="M 88,154 C 52,156 30,130 38,100 C 32,70 58,42 94,48 C 110,20 156,16 178,38 C 204,18 248,26 258,56 C 288,60 296,94 278,120 C 286,144 260,162 232,154 C 210,168 176,168 158,156 C 138,168 106,166 88,154 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.8" stroke-dasharray="8 5" stroke-linecap="round" stroke-linejoin="round"/></g>
       </svg>`
    : `<svg class="cloud-svg" viewBox="0 0 280 195">
         <path class="cloud-body-path" d="M 68,150 C 34,152 16,126 26,96 C 18,64 46,38 82,46 C 98,18 144,14 166,38 C 194,20 236,34 242,66 C 266,76 266,114 244,132 C 242,154 212,162 188,152 C 166,166 130,166 112,154 C 96,162 78,158 68,150 Z" fill="${fill}" stroke="${stroke}" stroke-width="2.8" stroke-dasharray="8 5.5" stroke-linecap="round" stroke-linejoin="round"/>
       </svg>`;

  let trailSvg = '';
  if (trail === 'down-left') {
    trailSvg = `<svg class="cloud-trail" style="left:16%; top:93%;" width="56" height="58" viewBox="0 0 56 58">
      <circle class="tdot tdot-3" cx="40" cy="10" r="8" fill="${fill}" stroke="${stroke}" stroke-width="2.2" stroke-dasharray="4 3"/>
      <circle class="tdot tdot-2" cx="24" cy="29" r="5.5" fill="${fill}" stroke="${stroke}" stroke-width="2"/>
      <circle class="tdot tdot-1" cx="12" cy="46" r="3.5" fill="${fill}" stroke="${stroke}" stroke-width="1.8"/>
    </svg>`;
  } else if (trail === 'down-right') {
    trailSvg = `<svg class="cloud-trail" style="right:16%; top:93%;" width="56" height="58" viewBox="0 0 56 58">
      <circle class="tdot tdot-3" cx="16" cy="10" r="8" fill="${fill}" stroke="${stroke}" stroke-width="2.2" stroke-dasharray="4 3"/>
      <circle class="tdot tdot-2" cx="32" cy="29" r="5.5" fill="${fill}" stroke="${stroke}" stroke-width="2"/>
      <circle class="tdot tdot-1" cx="44" cy="46" r="3.5" fill="${fill}" stroke="${stroke}" stroke-width="1.8"/>
    </svg>`;
  } else if (trail === 'down-center') {
    trailSvg = `<svg class="cloud-trail" style="left:50%; margin-left:-20px; top:93%;" width="40" height="54" viewBox="0 0 40 54">
      <circle class="tdot tdot-3" cx="20" cy="10" r="8" fill="${fill}" stroke="${stroke}" stroke-width="2.2" stroke-dasharray="4 3"/>
      <circle class="tdot tdot-2" cx="20" cy="29" r="5.5" fill="${fill}" stroke="${stroke}" stroke-width="2"/>
      <circle class="tdot tdot-1" cx="20" cy="44" r="3.5" fill="${fill}" stroke="${stroke}" stroke-width="1.8"/>
    </svg>`;
  } else if (trail === 'twin') {
    trailSvg = `<svg class="cloud-trail" style="left:50%; margin-left:-54px; top:92%;" width="108" height="52" viewBox="0 0 108 52">
      <circle class="tdot tdot-2" cx="32" cy="10" r="7" fill="rgba(232,240,246,0.95)" stroke="${pipS}" stroke-width="2.2"/>
      <circle class="tdot tdot-1" cx="22" cy="29" r="4.5" fill="rgba(232,240,246,0.95)" stroke="${pipS}" stroke-width="2"/>
      <circle class="tdot tdot-2" cx="76" cy="10" r="7" fill="rgba(248,234,228,0.95)" stroke="${kitS}" stroke-width="2.2"/>
      <circle class="tdot tdot-1" cx="86" cy="29" r="4.5" fill="rgba(248,234,228,0.95)" stroke="${kitS}" stroke-width="2"/>
    </svg>`;
  }

  const inner = innerHtml || (questionMark ? `<div class="cloud-q" style="color:${stroke};">?</div>` : '');
  const sideQHtml = sideQ ? `<div class="cloud-side-q" style="color:${stroke};">?</div>` : '';
  return `<div id="${id}" class="thought-cloud" data-track="overlay" style="left:${xPx.toFixed(1)}px; top:${yPx.toFixed(1)}px; width:${wPx.toFixed(1)}px; height:${hPx.toFixed(1)}px;">
    <div class="cloud-main" style="position:absolute; inset:0; transform-origin:50% 65%;">
      ${cloudSvg}
      <div class="cloud-inner">${inner}</div>
      ${sideQHtml}
    </div>
    ${trailSvg}
  </div>`;
}

function panoCloud(opts) {
  return makeCloudHtml({
    ...opts,
    xPx: inX(opts.x),
    yPx: inY(opts.y),
    wPx: inX(opts.w ?? 2.75),
    hPx: inX(opts.h ?? 2.0),
  });
}

function iconHouseHtml(scalePct = 66) {
  // Exact 250/273 aspect box (height-driven, not distorted by landscape width) so chimney pivot locks exact!
  // Warm golden glow sits ABOVE h-body so the door & window actually glow gently!
  return `<div class="icon-stack house-anim" style="height:${scalePct}%; aspect-ratio:250/273;">
    <img class="h-body" src="/film/out/layers/icon_house_body.png"/>
    <img class="h-glow" src="/film/out/layers/icon_house_glow.png" style="opacity:0.30;"/>
    <img class="h-smoke" src="/film/out/layers/icon_house_smoke.png" style="transform-origin:68% 24%;"/>
  </div>`;
}

function iconSunsetHtml(scalePct = 72) {
  // Cropped 625x245 layers have horizon ink bar at y=240. Static non-translating .s-clip masks
  // sky & sinking sun strictly ABOVE y=240 (bottom 2.1% clipped!) while .s-hor sits unclipped on top!
  return `<div class="icon-stack sunset-anim" style="width:${scalePct}%; aspect-ratio:625/245;">
    <div class="s-clip" style="position:absolute; inset:0; clip-path:inset(0 0 2.1% 0);">
      <img class="s-sky" src="/film/out/layers/icon_sunset_sky.png"/>
      <img class="s-sun" src="/film/out/layers/icon_sunset_sun.png"/>
    </div>
    <img class="s-hor" src="/film/out/layers/icon_sunset_horizon.png"/>
  </div>`;
}

function iconFlashlightHtml(scalePct = 70) {
  return `<div class="icon-stack flash-anim" style="width:${scalePct}%; aspect-ratio:571/404; transform-origin:24% 28%;">
    <img class="f-beam" src="/film/out/layers/icon_flashlight_beam.png"/>
    <img class="f-body" src="/film/out/layers/icon_flashlight_body.png"/>
  </div>`;
}

function iconBallHtml(scalePct = 70) {
  let dashes = '';
  for (let i = 0; i < 13; i++) {
    const idx = String(i).padStart(2, '0');
    dashes += `<img class="b-dash" data-d="${i}" src="/film/out/layers/icon_ball_dash_${idx}.png" style="opacity:0;"/>`;
  }
  return `<div class="icon-stack ball-anim" style="width:${scalePct}%; aspect-ratio:390/324;">
    ${dashes}
    <img class="b-moon" src="/film/out/layers/icon_ball_moon.png" style="transform-origin:74% 14%;"/>
    <img class="b-ball" src="/film/out/layers/icon_ball_only.png" style="transform-origin:25% 92%;"/>
  </div>`;
}

function popBurstHtml(id, xPx, yPx, sizePx) {
  return `<div id="${id}" class="pop-burst" style="left:${xPx.toFixed(1)}px; top:${yPx.toFixed(1)}px; width:${sizePx.toFixed(1)}px; height:${sizePx.toFixed(1)}px; opacity:0;">
    <svg class="pop-svg" viewBox="0 0 200 200" width="100%" height="100%">
      <g class="pop-rays" stroke="#B85233" stroke-width="3.2" stroke-linecap="round" fill="none" style="transform-origin:100px 100px;">
        <line x1="100" y1="14" x2="100" y2="38"/><line x1="100" y1="162" x2="100" y2="186"/>
        <line x1="14" y1="100" x2="38" y2="100"/><line x1="162" y1="100" x2="186" y2="100"/>
        <line x1="38" y1="38" x2="56" y2="56"/><line x1="144" y1="144" x2="162" y2="162"/>
        <line x1="162" y1="38" x2="144" y2="56"/><line x1="56" y1="144" x2="38" y2="162"/>
        <circle cx="100" cy="100" r="54" stroke-dasharray="3 11" stroke-width="2.6" opacity="0.72"/>
      </g>
      <g class="pop-dots" fill="#B85233" opacity="0.65" style="transform-origin:100px 100px;">
        <circle cx="64" cy="26" r="3.5"/><circle cx="144" cy="28" r="3"/>
        <circle cx="174" cy="70" r="3.5"/><circle cx="28" cy="132" r="3"/>
        <circle cx="136" cy="174" r="3.5"/><circle cx="58" cy="168" r="2.8"/>
      </g>
    </svg>
    <div class="pop-word">POP!</div>
  </div>`;
}

function fireflyMarkSvg(sizePx = 86, gradId = 'ffGrad') {
  return `<svg width="${sizePx}" height="${sizePx}" viewBox="0 0 64 64">
    <defs>
      <radialGradient id="${gradId}" cx="50%" cy="56%" r="48%">
        <stop offset="0%" stop-color="#FFF5C4" stop-opacity="0.92"/>
        <stop offset="28%" stop-color="#F6D063" stop-opacity="0.62"/>
        <stop offset="64%" stop-color="#F2C14E" stop-opacity="0.22"/>
        <stop offset="100%" stop-color="#F2C14E" stop-opacity="0"/>
      </radialGradient>
    </defs>
    <circle class="ffm-halo" cx="32" cy="36" r="30" fill="url(#${gradId})" opacity="0.88"/>
    <circle cx="32" cy="36" r="4.6" fill="#F6D063"/>
    <ellipse cx="32" cy="32" rx="3.2" ry="5.2" fill="none" stroke="#232220" stroke-width="1.6"/>
    <path d="M 30,29 C 22,22 20,30 29,33" fill="#FAF6EE" stroke="#232220" stroke-width="1.4"/>
    <path d="M 34,29 C 42,22 44,30 35,33" fill="#FAF6EE" stroke="#232220" stroke-width="1.4"/>
  </svg>`;
}

// =========================================================================
// ANIMATION HELPERS (Pure deterministic functions of time `t`)
// =========================================================================
function pVis(phraseObj) {
  return phraseObj.vis_start ?? phraseObj.start;
}

function animBubble(el, t, tStart, tDimAt = null, settledOpacity = 0.87) {
  if (!el) return;
  const p = invLerp(tStart - 0.05, tStart + 0.24, t);
  if (p <= 0) {
    el.style.opacity = '0';
    el.style.transform = 'scale(0.86) translateY(4px)';
    return;
  }
  const sc = lerp(0.86, 1.0, outBack(p, 1.15));
  const ty = lerp(5, 0, outCubic(p));
  // Smooth 0.30s dim transition when a newer bubble takes focus (ZERO 1-frame brightness snap!)
  const dimP = (tDimAt !== null && tDimAt !== undefined) ? smoother(invLerp(tDimAt, tDimAt + 0.30, t)) : 0.0;
  const baseOp = lerp(1.0, settledOpacity, dimP);
  el.style.opacity = (outCubic(p) * baseOp).toFixed(4);
  el.style.transform = `scale(${sc.toFixed(4)}) translateY(${ty.toFixed(2)}px)`;
}

function animCloud(el, t, tStart, { bobAmp = 2.8, bobFreq = 1.6, fadeOutAt = null, fadeOutDur = 0.45, alwaysOn = false } = {}) {
  if (!el) return;
  const main = el.querySelector('.cloud-main');
  const d1 = el.querySelectorAll('.tdot-1');
  const d2 = el.querySelectorAll('.tdot-2');
  const d3 = el.querySelectorAll('.tdot-3');

  let pMain, p1, p2, p3;
  if (alwaysOn) {
    pMain = p1 = p2 = p3 = 1.0;
  } else {
    p1 = outCubic(invLerp(tStart, tStart + 0.16, t));
    p2 = outCubic(invLerp(tStart + 0.09, tStart + 0.26, t));
    p3 = outCubic(invLerp(tStart + 0.18, tStart + 0.36, t));
    pMain = invLerp(tStart + 0.22, tStart + 0.56, t);
  }
  let fadeMult = 1.0;
  if (fadeOutAt !== null) {
    fadeMult = 1.0 - smoother(invLerp(fadeOutAt, fadeOutAt + fadeOutDur, t));
  }

  d1.forEach(d => { d.style.opacity = (p1 * fadeMult).toFixed(4); });
  d2.forEach(d => { d.style.opacity = (p2 * fadeMult).toFixed(4); });
  d3.forEach(d => { d.style.opacity = (p3 * fadeMult).toFixed(4); });

  const bob = Math.sin(t * bobFreq) * bobAmp;
  const sc = alwaysOn ? 1.0 : lerp(0.84, 1.0, outBack(pMain, 1.15));
  const op = (alwaysOn ? 1.0 : outCubic(pMain)) * fadeMult;
  el.style.opacity = fadeMult.toFixed(4);
  main.style.opacity = op.toFixed(4);
  main.style.transform = `translateY(${bob.toFixed(2)}px) scale(${sc.toFixed(4)})`;
}

function animHouseIcon(rootEl, t) {
  if (!rootEl) return;
  const smoke = rootEl.querySelector('.h-smoke');
  const glow = rootEl.querySelector('.h-glow');
  if (smoke) {
    const cyc = (t * 0.45) % 1;
    const dy = -Math.sin(t * 1.4) * 3.2 - 1.5;
    const dx = Math.sin(t * 2.1) * 2.4;
    const rot = Math.sin(t * 1.6) * 4.5;
    smoke.style.transform = `translate(${dx.toFixed(2)}px, ${dy.toFixed(2)}px) rotate(${rot.toFixed(2)}deg)`;
    smoke.style.opacity = (0.78 + 0.22 * Math.sin(t * 1.8)).toFixed(3);
  }
  if (glow) {
    glow.style.opacity = (0.22 + 0.20 * (0.5 + 0.5 * Math.sin(t * 2.2))).toFixed(3);
  }
}

function animSunsetIcon(rootEl, t, tStart, dur = 3.5) {
  if (!rootEl) return;
  const sun = rootEl.querySelector('.s-sun');
  if (!sun) return;
  const p = smoother(invLerp(tStart, tStart + dur, t));
  const sinkPx = lerp(0, 14, p);
  sun.style.transform = `translateY(${sinkPx.toFixed(2)}px)`;
}

function animFlashlightIcon(rootEl, t, tStart) {
  if (!rootEl) return;
  const beam = rootEl.querySelector('.f-beam');
  const pOn = outCubic(invLerp(tStart + 0.25, tStart + 0.50, t));
  const shimmer = 0.88 + 0.12 * Math.sin(t * 5.2);
  if (beam) beam.style.opacity = (pOn * shimmer).toFixed(4);
  const tilt = Math.sin(Math.max(0, t - tStart) * 1.5) * 2.4;
  rootEl.style.transform = `rotate(${tilt.toFixed(2)}deg)`;
}

function animPopSequence(cloudEl, popEl, t, tPopSfx) {
  const shiverStart = tPopSfx - 0.18;
  const main = cloudEl.querySelector('.cloud-main');
  const trail = cloudEl.querySelector('.cloud-trail');
  if (t < shiverStart) {
    animCloud(cloudEl, t, 0, { alwaysOn: true, bobAmp: 2.2 });
    if (trail) trail.style.transform = 'none';
    popEl.style.opacity = '0';
  } else if (t < tPopSfx) {
    // Smooth continuous shiver onset layered over bob (ZERO vertical discontinuity!)
    const sp = invLerp(shiverStart, tPopSfx, t);
    const bob = Math.sin(t * 1.6) * 2.2 * (1.0 - sp);
    const jx = Math.sin(sp * Math.PI * 7) * 3.0 * Math.min(1, sp * 3.0);
    const jy = bob + Math.sin(sp * Math.PI * 5) * 1.8;
    const sc = lerp(1.0, 1.08, sp);
    cloudEl.style.opacity = '1';
    main.style.opacity = '1';
    main.style.transform = `translate(${jx.toFixed(2)}px, ${jy.toFixed(2)}px) scale(${sc.toFixed(4)})`;
    cloudEl.querySelectorAll('.tdot').forEach(d => { d.style.opacity = '1'; });
    if (trail) trail.style.transform = `translate(${(jx * 0.4).toFixed(2)}px, ${(jy * 0.4).toFixed(2)}px)`;
    popEl.style.opacity = '0';
  } else {
    // 2-frame (67ms) expanding puff-out on cloud + crisp POP! starburst!
    const puff = invLerp(tPopSfx, tPopSfx + 0.068, t);
    cloudEl.style.opacity = (1.0 - outCubic(puff)).toFixed(4);
    main.style.opacity = '1';
    main.style.transform = `scale(${lerp(1.08, 1.18, puff).toFixed(4)})`;
    if (trail) trail.style.transform = 'none';

    const bp = invLerp(tPopSfx, tPopSfx + 0.28, t);
    const rays = popEl.querySelector('.pop-rays');
    const dots = popEl.querySelector('.pop-dots');
    const word = popEl.querySelector('.pop-word');
    popEl.style.opacity = outCubic(invLerp(tPopSfx, tPopSfx + 0.06, t)).toFixed(4);
    const rSc = lerp(0.55, 1.0, outBack(bp, 1.4));
    const dSc = lerp(0.45, 1.04, outCubic(bp));
    const wSc = lerp(0.60, 1.0, outBack(bp, 1.6));
    rays.style.transform = `scale(${rSc.toFixed(4)})`;
    dots.style.transform = `scale(${dSc.toFixed(4)})`;
    word.style.transform = `rotate(-8deg) scale(${wSc.toFixed(4)})`;
  }
}

function drawFireflyGlow(ctx, x, y, radius, alpha) {
  if (alpha <= 0.005) return;
  const g = ctx.createRadialGradient(x, y, 0, x, y, radius);
  g.addColorStop(0.0, `rgba(255, 245, 195, ${(alpha * 0.95).toFixed(3)})`);
  g.addColorStop(0.28, `rgba(246, 208, 99, ${(alpha * 0.65).toFixed(3)})`);
  g.addColorStop(0.65, `rgba(242, 193, 78, ${(alpha * 0.22).toFixed(3)})`);
  g.addColorStop(1.0, 'rgba(242, 193, 78, 0)');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fill();
}

// =========================================================================
// SCENE REGISTRY (All 20 scenes built with pixel-locked geometry!)
// =========================================================================
let TIMING = null;
let CENTROIDS = null;
let SCENES = {};

function buildSceneDefs() {
  const P = TIMING.phrases;
  const Hc = TIMING.hero_cues;
  const S = Object.fromEntries(TIMING.scenes.map(s => [s.id, s]));

  // Pre-seeded 10 gentle outer drifting fireflies for Spread 12 (restraining clutter!)
  const sp12Extra = [
    { x: 0.14, y: 0.36, ph: 0.4, spd: 0.9, r: 16 },
    { x: 0.22, y: 0.44, ph: 1.8, spd: 1.1, r: 14 },
    { x: 0.27, y: 0.24, ph: 3.1, spd: 0.8, r: 15 },
    { x: 0.42, y: 0.14, ph: 4.5, spd: 1.0, r: 17 },
    { x: 0.56, y: 0.18, ph: 2.2, spd: 0.95, r: 15 },
    { x: 0.72, y: 0.26, ph: 5.1, spd: 1.05, r: 16 },
    { x: 0.80, y: 0.34, ph: 0.9, spd: 0.85, r: 14 },
    { x: 0.87, y: 0.48, ph: 3.7, spd: 1.15, r: 15 },
    { x: 0.65, y: 0.52, ph: 1.3, spd: 0.9, r: 13 },
    { x: 0.10, y: 0.56, ph: 4.9, spd: 0.8, r: 13 },
  ];

  // Hand-drawn star positions on Spread 15
  const sp15Stars = [
    { x: 0.074, y: 0.325, ph: 0.3 }, { x: 0.125, y: 0.143, ph: 1.7 },
    { x: 0.181, y: 0.100, ph: 3.2 }, { x: 0.363, y: 0.182, ph: 4.6 },
    { x: 0.612, y: 0.137, ph: 2.1 }, { x: 0.844, y: 0.107, ph: 5.4 },
  ];

  SCENES = {
    s00_cover: {
      html: `<div class="hd-stage" style="background:#2A4168;">
        <img class="hd-bg" src="/film/out/layers/cover_front_16x9.jpg"/>
        <canvas class="fx-canvas" width="1920" height="1080"></canvas>
        <div class="cover-header">
          <div class="cover-eyebrow">SHORT BIG WORDS</div>
          <h1 class="cover-title">It&rsquo;s Getting Dark</h1>
          <div class="cover-rule"></div>
          <div class="cover-author">Derek Bredensteiner</div>
        </div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s00_cover.dur, lt));
        const camInfo = applyCamera(cam, 50, 50, lerp(1.035, 1.00, p));
        const cv = root.querySelector('canvas');
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 1920, 1080);
        // Firefly orb at exact cover center (960, 480.6)
        const fx = 960 + Math.sin(t * 1.3) * 4;
        const fy = 480.6 + Math.cos(t * 1.7) * 3.5;
        const pulse = 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(t * 2.6));
        drawFireflyGlow(ctx, fx, fy, 46 + 10 * pulse, 0.55 * pulse);
        return camInfo;
      },
    },

    s01a_halftitle: {
      html: `<div class="hd-stage" style="background:#F7F3E7;">
        <img class="hd-bg" src="/film/out/layers/p01_half_title_16x9.jpg"/>
        <div class="ht-header">
          <div class="ht-eyebrow">SHORT BIG WORDS</div>
          <div class="ht-title">It&rsquo;s Getting Dark</div>
        </div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s01a_halftitle.dur, lt));
        return applyCamera(cam, 50, 50, lerp(1.00, 1.022, p));
      },
    },

    s01b_title: {
      html: `<div class="hd-stage" style="background:#F7F3E8;">
        <div style="position:absolute; right:0; bottom:0; width:960px; height:960px; overflow:hidden;">
          <img src="/film/out/layers/p03_bg_no_ball.jpg" style="position:absolute; inset:0; width:100%; height:100%;"/>
          <img id="p03Ball" src="/film/out/layers/p03_ball.png" style="position:absolute; inset:0; width:100%; height:100%; transform-origin:50% 67.5%;"/>
        </div>
        <div id="sp1Ded" class="sp1-dedication" style="opacity:0;">
          <p class="sp1-ded-line">For Elliott &mdash;</p>
          <p class="sp1-ded-line">who asks good questions.</p>
        </div>
        <div class="sp1-copy">
          <p><strong>Short Big Words: It&rsquo;s Getting Dark</strong> &middot; Book 1</p>
          <p>Inspired by Chase Roberts&rsquo;s <em>Computer Engineering for Babies</em></p>
          <p>&copy; 2026 Derek Bredensteiner. All rights reserved.</p>
        </div>
        <div id="sp1Title" class="sp1-title-header">
          <div class="sp1-eyebrow">SHORT BIG WORDS</div>
          <h1 class="sp1-title">It&rsquo;s Getting Dark</h1>
          <div class="sp1-rule"></div>
          <div id="sp1Author" class="sp1-author">Derek Bredensteiner</div>
        </div>
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s01b_title.dur, lt));
        const camInfo = applyCamera(cam, lerp(50.8, 49.6, p), 50.8, lerp(1.00, 1.025, p));
        const ball = root.querySelector('#p03Ball');
        const by = -Math.sin(t * 2.1) * 5.5;
        const brot = Math.sin(t * 1.4) * 8;
        ball.style.transform = `translateY(${by.toFixed(2)}px) rotate(${brot.toFixed(2)}deg)`;
        // Legible warm dedication settling to 1.0 as Roger reads "For Elliott..."
        const dedOp = smoother(invLerp(pVis(P.p01_dedication) - 0.55, pVis(P.p01_dedication) + 0.35, t));
        root.querySelector('#sp1Ded').style.opacity = lerp(0.78, 1.0, dedOp).toFixed(4);
        return camInfo;
      },
    },

    s02_catch: {
      html: `<div class="pano-stage" style="background:#F5F1E5;">
        <img class="pano-bg" src="/film/out/layers/sp02_bg_no_kit.jpg"/>
        <img id="sp02Kit" class="pano-bg" src="/film/out/layers/sp02_kit_airborne.png"/>
        ${panoBubble({ id: 'b02_catch', text: 'Catch!', speaker: 'pip', x: 3.65, y: 2.35, maxW: 2.1, tail: 'down-left', pt: 23.5, align: 'center' })}
        ${panoCloud({ id: 'c02_ball', speaker: 'kit', x: 11.45, y: 0.72, w: 3.15, h: 2.25, innerHtml: iconBallHtml(68), trail: 'down-center' })}
        <div id="w02_left" class="whisper-cap" data-track="overlay" style="left:118px; bottom:56px; opacity:0;">Some things we say out loud.</div>
        <div id="w02_right" class="whisper-cap" data-track="overlay" style="right:82px; bottom:56px; text-align:right; opacity:0;">Some things stay inside our heads.</div>
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        // Gentle restrained pan left -> right capped at s=1.038 (zero whisper caption clipping!)
        const pRight = smoother(invLerp(pVis(P.p02_inside) - 0.6, pVis(P.p02_inside) + 0.9, t));
        const camInfo = applyCamera(cam, lerp(48.3, 51.7, pRight), 50.8, 1.038);

        // Airborne Kit soft buoyant catch hover (full shoe intact, zero ground contact!)
        const kit = root.querySelector('#sp02Kit');
        kit.style.transform = `translateY(${(Math.sin(t * 2.4) * 3.0).toFixed(2)}px)`;

        // Whisper captions
        const wl = outCubic(invLerp(pVis(P.p02_outloud) - 0.15, pVis(P.p02_outloud) + 0.45, t));
        const wr = outCubic(invLerp(pVis(P.p02_inside) - 0.15, pVis(P.p02_inside) + 0.45, t));
        root.querySelector('#w02_left').style.opacity = (wl * lerp(1.0, 0.62, pRight)).toFixed(4);
        root.querySelector('#w02_right').style.opacity = wr.toFixed(4);

        // Catch! bubble (smooth dim when narration shifts to Kit)
        animBubble(root.querySelector('#b02_catch'), t, pVis(P.p02_catch), pVis(P.p02_inside), 0.85);

        // Kit's ball thought cloud blooms on "Like this..."
        animCloud(root.querySelector('#c02_ball'), t, pVis(P.p02_likethis) - 0.10, { bobAmp: 2.5 });

        // Hero b'doink 3-beat choreography synced to exact word timestamps (keeps >=3px clearance from dash_00!)
        const [b1, b2, b3] = Hc.badoink_beats;
        const ballEl = root.querySelector('#c02_ball .b-ball');
        const moonEl = root.querySelector('#c02_ball .b-moon');
        const hopPulse = (tb) => {
          const dt = t - tb;
          if (dt < 0 || dt > 0.55) return 0;
          return Math.sin((dt / 0.55) * Math.PI);
        };
        const h1 = hopPulse(b1), h2 = hopPulse(b2), h3 = hopPulse(b3);
        const h = Math.max(h1, h2 * 0.92, h3 * 0.85);
        const sx = 1.0 - 0.05 * h;
        const sy = 1.0 + 0.06 * h;
        ballEl.style.transform = `translate(${(-2.2 * h).toFixed(2)}px, ${(-4.5 * h).toFixed(2)}px) scale(${sx.toFixed(3)}, ${sy.toFixed(3)})`;

        // 13 alternating dashes chalk-reveal across the 3 b'doink beats!
        root.querySelectorAll('#c02_ball .b-dash').forEach(el => {
          const i = Number(el.dataset.d);
          let tShow;
          if (i < 5) tShow = b1 + i * 0.06;
          else if (i < 9) tShow = b2 + (i - 5) * 0.07;
          else tShow = b3 + (i - 9) * 0.07;
          el.style.opacity = outCubic(invLerp(tShow, tShow + 0.14, t)).toFixed(4);
        });
        const mTilt = 5 * outCubic(invLerp(b3, b3 + 0.35, t)) * Math.sin((t - b3) * 3.0);
        moonEl.style.transform = `rotate(${(t >= b3 ? mTilt : 0).toFixed(2)}deg)`;
        return camInfo;
      },
    },

    s03_dark: {
      html: `<div class="pano-stage" style="background:#ECEAE9;">
        <img class="pano-bg" src="/book-1/illustrations/sp03_dark.jpg"/>
        ${panoCloud({ id: 'c03_pip', speaker: 'pip', x: 1.15, y: 0.65, w: 3.05, h: 2.10, innerHtml: iconSunsetHtml(74), trail: 'down-right' })}
        ${panoBubble({ id: 'b03_dark', text: "It's getting dark.", speaker: 'pip', x: 4.45, y: 2.75, maxW: 3.35, tail: 'down-left', pt: 21.5 })}
        ${panoCloud({ id: 'c03_kit', speaker: 'kit', x: 11.20, y: 0.85, w: 3.20, h: 2.30, innerHtml: iconHouseHtml(66), trail: 'down-center' })}
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const pPip = smoother(invLerp(pVis(P.p03_q_pip) - 0.7, pVis(P.p03_q_pip) + 0.3, t));
        const pKit = smoother(invLerp(pVis(P.p03_q_kit) - 0.7, pVis(P.p03_q_kit) + 0.3, t));
        const cx = lerp(50.0, 47.9, pPip) + (52.1 - 47.9) * pKit;
        const sc = lerp(1.00, 1.044, pPip);
        const camInfo = applyCamera(cam, cx, 50.8, sc);

        animBubble(root.querySelector('#b03_dark'), t, pVis(P.p03_dark), pVis(P.p03_q_pip), 0.88);
        animCloud(root.querySelector('#c03_pip'), t, P.p03_dark.end + 0.15, { bobAmp: 2.4 });
        animSunsetIcon(root.querySelector('#c03_pip .sunset-anim'), t, pVis(P.p03_q_pip), 3.6);
        animCloud(root.querySelector('#c03_kit'), t, pVis(P.p03_q_kit) - 0.50, { bobAmp: 2.4 });
        animHouseIcon(root.querySelector('#c03_kit .house-anim'), t);
        return camInfo;
      },
    },

    s04_agency: {
      html: `<div class="hd-stage" style="background:#F7F3E7;">
        <!-- Left Half (Kit walking away on serene cream) -->
        <div id="sp04Left" style="position:absolute; left:0; top:0; width:960px; height:1080px; overflow:hidden;">
          <img src="/film/out/layers/sp04_left_bg.jpg" style="position:absolute; left:-60px; top:0; width:1080px; height:1080px;"/>
          <img id="sp04KitL" src="/film/out/layers/sp04_left_kit.png" style="position:absolute; left:-60px; top:0; width:1080px; height:1080px;"/>
          ${makeCloudHtml({ id: 'c04_l', speaker: 'kit', xPx: 295, yPx: 145, wPx: 325, hPx: 235, innerHtml: iconHouseHtml(64), trail: 'down-center' })}
        </div>
        <!-- Right Half: clean textured cream paper always present (0 seam at x=960!); Kit/ball/grass reveal 0.55s before "Wait."! -->
        <div style="position:absolute; left:960px; top:0; width:960px; height:1080px; overflow:hidden;">
          <img src="/film/out/layers/sp04_left_bg.jpg" style="position:absolute; left:-60px; top:0; width:1080px; height:1080px; transform:scaleX(-1); clip-path:inset(0 0 20% 0);"/>
          <div id="sp04Right" style="position:absolute; inset:0; opacity:0;">
            <img src="/film/out/layers/sp04_right_bg.jpg" style="position:absolute; left:-60px; top:0; width:1080px; height:1080px;"/>
            <img id="sp04BallR" src="/film/out/layers/sp04_right_ball.png" style="position:absolute; left:-60px; top:0; width:1080px; height:1080px; transform-origin:36% 84%;"/>
            <img id="sp04KitR" src="/film/out/layers/sp04_right_kit.png" style="position:absolute; left:-60px; top:0; width:1080px; height:1080px;"/>
            ${makeCloudHtml({ id: 'c04_r', speaker: 'kit', xPx: 465, yPx: 120, wPx: 280, hPx: 202, innerHtml: iconHouseHtml(62), sideQ: true, trail: 'down-left' })}
            ${makeBubbleHtml({ id: 'b04_wait', text: 'Wait.', speaker: 'kit', xPx: 88, yPx: 232, maxWPx: 230, tail: 'none', fontPx: 33, align: 'center' })}
            ${makeBubbleHtml({ id: 'b04_why', text: 'Why did you say that?', speaker: 'kit', xPx: 88, yPx: 356, maxWPx: 410, tail: 'down-right', fontPx: 30 })}
          </div>
        </div>
        <div id="sp04Spine" class="spine-shadow" style="opacity:0.4;"></div>
      </div>`,
      update(root, cam, t, lt) {
        const tRev = Hc.sp04_right_reveal;
        const pRev = smoother(invLerp(tRev, tRev + 0.42, t));
        const camInfo = applyCamera(cam, lerp(49.2, 51.4, pRev), 50.0, lerp(1.00, 1.032, pRev));

        // Left Kit: gentle slumped walking drift right during Beat 4A
        const walkP = smoother(invLerp(0.4, Math.max(1.0, tRev - S.s04_agency.start), lt));
        const wx = lerp(-10, 14, walkP);
        const wy = Math.abs(Math.sin(walkP * Math.PI * 3.0)) * -3.2;
        root.querySelector('#sp04KitL').style.transform = `translate(${wx.toFixed(2)}px, ${wy.toFixed(2)}px)`;
        animCloud(root.querySelector('#c04_l'), t, S.s04_agency.start, { alwaysOn: true, bobAmp: 2.2 });
        animHouseIcon(root.querySelector('#c04_l .house-anim'), t);

        // Right Half reveal + Kit crisp braking jolt + dropped ball roll left (grass stays 100% planted!)
        const rWrap = root.querySelector('#sp04Right');
        rWrap.style.opacity = pRev.toFixed(4);
        root.querySelector('#sp04Spine').style.opacity = lerp(0.25, 0.9, pRev).toFixed(3);
        const brakeP = outCubic(invLerp(tRev, tRev + 0.45, t));
        const bx = lerp(-18, 0, brakeP);
        root.querySelector('#sp04KitR').style.transform = `translateX(${bx.toFixed(2)}px)`;
        const ballP = outCubic(invLerp(tRev + 0.08, tRev + 0.72, t));
        root.querySelector('#sp04BallR').style.transform = `translateX(${lerp(16, 0, ballP).toFixed(2)}px) rotate(${lerp(22, 0, ballP).toFixed(1)}deg)`;

        animCloud(root.querySelector('#c04_r'), t, tRev, { alwaysOn: true, bobAmp: 2.0 });
        animHouseIcon(root.querySelector('#c04_r .house-anim'), t);
        const sq = root.querySelector('#c04_r .cloud-side-q');
        const qp = outBack(invLerp(pVis(P.p04_wait) - 0.05, pVis(P.p04_wait) + 0.25, t), 1.5);
        sq.style.opacity = outCubic(invLerp(pVis(P.p04_wait) - 0.05, pVis(P.p04_wait) + 0.15, t)).toFixed(4);
        sq.style.transform = `scale(${lerp(0.5, 1.0, qp).toFixed(3)}) rotate(${lerp(-18, 6, qp).toFixed(1)}deg)`;

        animBubble(root.querySelector('#b04_wait'), t, pVis(P.p04_wait), pVis(P.p04_whysay), 0.88);
        animBubble(root.querySelector('#b04_why'), t, pVis(P.p04_whysay), null, 0.92);
        return camInfo;
      },
    },

    s05_clarify: {
      html: `<div class="pano-stage" style="background:#E6EAF2;">
        <img class="pano-bg" src="/book-1/illustrations/sp05_clarify.jpg"/>
        ${panoCloud({ id: 'c05_pip', speaker: 'pip', x: 0.85, y: 0.58, w: 2.35, h: 1.65, questionMark: true, trail: 'down-right' })}
        ${panoCloud({ id: 'c05_kit', speaker: 'kit', x: 13.55, y: 0.58, w: 2.45, h: 1.70, innerHtml: iconHouseHtml(62), sideQ: true, trail: 'down-left' })}
        ${panoBubble({ id: 'b05_1', text: 'Why do you ask?', speaker: 'pip', x: 4.15, y: 0.62, maxW: 3.55, tail: 'down-left', pt: 20.5 })}
        ${panoBubble({ id: 'b05_2', text: 'To clarify.', speaker: 'kit', x: 5.05, y: 1.60, maxW: 2.75, tail: 'right', pt: 21.0 })}
        ${panoBubble({ id: 'b05_3', text: 'Why clarify?', speaker: 'pip', x: 9.45, y: 2.58, maxW: 2.90, tail: 'left', pt: 20.5 })}
        ${panoBubble({ id: 'b05_4', text: "I don't assume to know.", speaker: 'kit', x: 14.02, y: 3.52, maxW: 2.55, tail: 'left', pt: 20.2 })}
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s05_clarify.dur, lt));
        const camInfo = applyCamera(cam, 50, 50, lerp(1.00, 1.018, p));
        animCloud(root.querySelector('#c05_pip'), t, S.s05_clarify.start + 0.15, { bobAmp: 2.4 });
        animCloud(root.querySelector('#c05_kit'), t, S.s05_clarify.start, { alwaysOn: true, bobAmp: 2.2 });
        animHouseIcon(root.querySelector('#c05_kit .house-anim'), t);

        animBubble(root.querySelector('#b05_1'), t, pVis(P.p05_whyask), pVis(P.p05_clarify), 0.85);
        animBubble(root.querySelector('#b05_2'), t, pVis(P.p05_clarify), pVis(P.p05_whyclar), 0.85);
        animBubble(root.querySelector('#b05_3'), t, pVis(P.p05_whyclar), pVis(P.p05_assume), 0.85);
        animBubble(root.querySelector('#b05_4'), t, pVis(P.p05_assume), null, 0.90);
        return camInfo;
      },
    },

    s06_loop: {
      html: `<div class="pano-stage" style="background:#DCE2EE;">
        <img class="pano-bg" src="/book-1/illustrations/sp06_loop_closeup.jpg"/>
        ${panoCloud({ id: 'c06_pip', speaker: 'pip', x: 1.15, y: 0.65, w: 2.55, h: 1.80, questionMark: true, trail: 'down-center' })}
        ${panoBubble({ id: 'b06_1', text: "What don't you know?", speaker: 'pip', x: 4.15, y: 0.68, maxW: 3.65, tail: 'down-left', pt: 20.0 })}
        ${panoBubble({ id: 'b06_2', text: 'What you intend.', speaker: 'kit', x: 4.72, y: 1.68, maxW: 3.35, tail: 'right', pt: 20.5 })}
        ${panoBubble({ id: 'b06_3', text: 'What *do* I intend?', speaker: 'pip', x: 9.35, y: 2.74, maxW: 3.55, tail: 'left', pt: 20.0 })}
        ${panoBubble({ id: 'b06_4', text: "That's what I'm asking!", speaker: 'kit', x: 9.35, y: 3.74, maxW: 2.35, tail: 'right', pt: 20.2 })}
        <div id="loopArrow" style="position:absolute; left:${inX(14.30).toFixed(1)}px; top:${inY(1.62).toFixed(1)}px; width:${inX(1.26).toFixed(1)}px; height:${inX(1.26).toFixed(1)}px; z-index:20;">
          <svg viewBox="0 0 110 110" width="100%" height="100%" style="overflow:visible;">
            <defs>
              <mask id="loopDrawMask">
                <path class="loop-mask-path" d="M 55,16 A 39,39 0 1,1 21.23,74.50" fill="none" stroke="white" stroke-width="10" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
              </mask>
            </defs>
            <g class="loop-group" style="transform-origin:55px 55px;">
              <path class="loop-arc" d="M 55,16 A 39,39 0 1,1 21.23,74.50" fill="none" stroke="#5D6B82" stroke-width="3.0" stroke-dasharray="5 5" stroke-linecap="round" mask="url(#loopDrawMask)"/>
              <path class="loop-head" d="M 17.3,84.7 L 21.23,74.50 L 31.9,80.6" fill="none" stroke="#5D6B82" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
            </g>
          </svg>
        </div>
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s06_loop.dur, lt));
        const camInfo = applyCamera(cam, 50, 51.2, lerp(1.00, 1.032, p));
        animCloud(root.querySelector('#c06_pip'), t, S.s06_loop.start, { alwaysOn: true, bobAmp: 3.0 });

        animBubble(root.querySelector('#b06_1'), t, pVis(P.p06_whatdont), pVis(P.p06_intend), 0.85);
        animBubble(root.querySelector('#b06_2'), t, pVis(P.p06_intend), pVis(P.p06_whatdo), 0.85);
        animBubble(root.querySelector('#b06_3'), t, pVis(P.p06_whatdo), pVis(P.p06_asking), 0.85);
        animBubble(root.querySelector('#b06_4'), t, pVis(P.p06_asking), null, 0.92);

        // Genuine clockwise self-drawing dotted circle via SVG mask + tangent-aligned arrowhead, zero spinning!
        const lp = outCubic(invLerp(pVis(P.p06_asking), pVis(P.p06_asking) + 0.68, t));
        const maskPath = root.querySelector('.loop-mask-path');
        const head = root.querySelector('.loop-head');
        maskPath.style.strokeDashoffset = (1.0 - lp).toFixed(4);
        const hp = outBack(invLerp(0.78, 1.0, lp), 1.3);
        head.style.opacity = outCubic(invLerp(0.78, 0.96, lp)).toFixed(4);
        head.style.transformOrigin = '21.23px 74.50px';
        head.style.transform = `scale(${lerp(0.6, 1.0, hp).toFixed(3)})`;
        return camInfo;
      },
    },

    s07_inside: {
      html: `<div class="pano-stage" style="background:#D4DCE9;">
        <img class="pano-bg" src="/book-1/illustrations/sp07_inside_ask.jpg"/>
        ${panoCloud({ id: 'c07_kit', speaker: 'kit', x: 9.65, y: 0.72, w: 2.95, h: 2.08, innerHtml: iconHouseHtml(64), trail: 'down-right' })}
        ${panoBubble({ id: 'b07_1', text: 'Help me clarify.', speaker: 'kit', x: 4.40, y: 0.92, maxW: 3.35, tail: 'right', pt: 21.5 })}
        ${panoBubble({ id: 'b07_2', text: "Did you intend to imply it's time to go inside?", speaker: 'kit', x: 12.75, y: 1.75, maxW: 3.75, tail: 'down-center', pt: 19.8 })}
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(P.p07_help.end, pVis(P.p07_inside) + 1.2, t));
        const camInfo = applyCamera(cam, lerp(50.0, 52.1, p), 50.5, lerp(1.00, 1.044, p));
        animBubble(root.querySelector('#b07_1'), t, pVis(P.p07_help), pVis(P.p07_inside), 0.86);
        animCloud(root.querySelector('#c07_kit'), t, pVis(P.p07_inside) - 0.50, { bobAmp: 2.5 });
        animHouseIcon(root.querySelector('#c07_kit .house-anim'), t);
        animBubble(root.querySelector('#b07_2'), t, pVis(P.p07_inside), null, 0.92);
        return camInfo;
      },
    },

    s08_pop1: {
      html: `<div class="pano-stage" style="background:#C8D3E5;">
        <img class="pano-bg" src="/book-1/illustrations/sp08_nudge_ball.jpg"/>
        ${panoBubble({ id: 'b08_no', text: "No! We don't have to go in yet.", speaker: 'pip', x: 1.45, y: 1.05, maxW: 3.45, tail: 'down-center', pt: 20.8 })}
        ${panoCloud({ id: 'c08_prepop', speaker: 'kit', x: 10.60, y: 0.92, w: 2.65, h: 1.88, innerHtml: iconHouseHtml(62), trail: 'down-center' })}
        ${popBurstHtml('pop08', inX(10.85), inY(0.82), inX(2.15))}
        ${panoBubble({ id: 'b08_phew', text: 'Phew!', speaker: 'kit', x: 13.55, y: 2.02, maxW: 2.0, tail: 'left', pt: 21.5, align: 'center' })}
        ${panoBubble({ id: 'b08_wait', text: '...Wait.', speaker: 'kit', x: 13.55, y: 3.10, maxW: 2.2, tail: 'down-left', pt: 21.5, align: 'center' })}
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const pW = smoother(invLerp(P.p08_phew.end, P.p08_wait.end + 0.6, t));
        const camInfo = applyCamera(cam, lerp(50.0, 52.0, pW), 50.4, lerp(1.00, 1.042, pW));

        animBubble(root.querySelector('#b08_no'), t, pVis(P.p08_no), Hc.sp08_pop_sfx, 0.85);
        animPopSequence(root.querySelector('#c08_prepop'), root.querySelector('#pop08'), t, Hc.sp08_pop_sfx);
        animHouseIcon(root.querySelector('#c08_prepop .house-anim'), t);
        animBubble(root.querySelector('#b08_phew'), t, pVis(P.p08_phew), pVis(P.p08_wait), 0.85);
        animBubble(root.querySelector('#b08_wait'), t, pVis(P.p08_wait), null, 0.92);
        return camInfo;
      },
    },

    s09_grass: {
      html: `<div class="pano-stage" style="background:#B8C6DC;">
        <img class="pano-bg" src="/book-1/illustrations/sp09_low_grass.jpg"/>
        ${panoCloud({ id: 'c09_kit', speaker: 'kit', x: 13.05, y: 0.72, w: 3.15, h: 2.20, innerHtml: iconFlashlightHtml(62), trail: 'down-center' })}
        ${panoBubble({ id: 'b09_flash', text: 'Did you intend to imply we need a flashlight?', speaker: 'kit', x: 9.35, y: 1.75, maxW: 3.60, tail: 'down-right', pt: 20.0 })}
        <div class="spine-shadow"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0.4, S.s09_grass.dur - 0.6, lt));
        const camInfo = applyCamera(cam, lerp(48.3, 52.0, p), 50.5, lerp(1.036, 1.044, p));
        animCloud(root.querySelector('#c09_kit'), t, pVis(P.p09_flash) - 0.75, { bobAmp: 2.2 });
        animFlashlightIcon(root.querySelector('#c09_kit .flash-anim'), t, pVis(P.p09_flash) - 0.75);
        animBubble(root.querySelector('#b09_flash'), t, pVis(P.p09_flash), null, 0.92);
        return camInfo;
      },
    },

    s10a_scoop: {
      html: `<div class="hd-stage" style="background:#AABBD4;">
        <img class="hd-bg" src="/film/out/layers/sp10_left_16x9.jpg"/>
        ${makeBubbleHtml({ id: 'b10_no', text: 'No! I can still see it fine.', speaker: 'pip', xPx: 440, yPx: 225, maxWPx: 475, tail: 'down-center', fontPx: 32 })}
        ${makeCloudHtml({ id: 'c10_prepop', speaker: 'kit', xPx: 1120, yPx: 185, wPx: 320, hPx: 228, innerHtml: iconFlashlightHtml(62), trail: 'none' })}
        ${popBurstHtml('pop10', 1145, 165, 270)}
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s10a_scoop.dur, lt));
        const camInfo = applyCamera(cam, 50, 50.5, lerp(1.00, 1.028, p));
        animBubble(root.querySelector('#b10_no'), t, pVis(P.p10_no), Hc.sp10_pop_sfx, 0.88);
        animPopSequence(root.querySelector('#c10_prepop'), root.querySelector('#pop10'), t, Hc.sp10_pop_sfx);
        animFlashlightIcon(root.querySelector('#c10_prepop .flash-anim'), t, S.s10a_scoop.start - 1.0);
        return camInfo;
      },
    },

    s10b_closeup: {
      html: `<div class="hd-stage" style="background:#AABBD4;">
        <img class="hd-bg" src="/film/out/layers/sp10_right_16x9.jpg"/>
        <img id="sp10BlinkHalf" class="hd-bg" src="/film/out/layers/sp10b_blink_half.png" style="opacity:0;"/>
        <img id="sp10Blink" class="hd-bg" src="/film/out/layers/sp10b_blink.png" style="opacity:0;"/>
        ${makeCloudHtml({ id: 'c10_q', speaker: 'kit', xPx: 1245, yPx: 155, wPx: 285, hPx: 200, questionMark: true, trail: 'down-left' })}
        ${makeBubbleHtml({ id: 'b10_any', text: 'Wait... did you intend to imply anything at all?', speaker: 'kit', xPx: 190, yPx: 235, maxWPx: 490, tail: 'down-right', fontPx: 30 })}
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s10b_closeup.dur, lt));
        const camInfo = applyCamera(cam, 50, lerp(50.0, 51.8, p), lerp(1.00, 1.055, p));
        animCloud(root.querySelector('#c10_q'), t, S.s10b_closeup.start + 0.56, { bobAmp: 2.6 });
        animBubble(root.querySelector('#b10_any'), t, pVis(P.p10_anything), null, 0.95);

        // Clean 2D cel animation blinks (1f half-lid -> 4f closed -> 1f half-lid -> open, ZERO grey ghosting!)
        const celState = (center) => {
          const d = Math.abs(lt - center);
          if (d < 0.072) return 2;
          if (d < 0.106) return 1;
          return 0;
        };
        const st = Math.max(celState(0.36), celState(4.55));
        root.querySelector('#sp10BlinkHalf').style.opacity = st === 1 ? '1' : '0';
        root.querySelector('#sp10Blink').style.opacity = st === 2 ? '1' : '0';
        return camInfo;
      },
    },

    s11_gate0: {
      html: `<div class="pano-stage" style="background:#566A91;">
        <img class="pano-bg" src="/film/out/layers/sp11_no_firefly.jpg"/>
        <img id="sp11OrigFF" class="pano-bg" src="/book-1/illustrations/sp11_high_sky.jpg" style="opacity:0; clip-path:circle(70px at 85.37% 85.44%);"/>
        <canvas class="fx-canvas" width="1656" height="924"></canvas>
        ${panoCloud({ id: 'c11_pip', speaker: 'pip', x: 1.10, y: 0.72, w: 3.05, h: 2.10, innerHtml: iconSunsetHtml(74), trail: 'down-right', night: true })}
        ${panoBubble({ id: 'b11_no', text: "No! I didn't intend to imply.", speaker: 'pip', x: 4.35, y: 1.32, maxW: 2.75, tail: 'down-left', pt: 20.5, night: true })}
        ${panoBubble({ id: 'b11_saw', text: 'I just said what I saw.', speaker: 'pip', x: 9.45, y: 2.68, maxW: 3.85, tail: 'left', pt: 20.5, night: true })}
        ${panoBubble({ id: 'b11_look', text: 'Oh—look!', speaker: 'pip', x: 13.05, y: 3.82, maxW: 2.65, tail: 'none', pt: 22.0, night: true, align: 'center' })}
        <div class="spine-shadow night"></div>
      </div>`,
      update(root, cam, t, lt) {
        const tSpark = Hc.sp11_firefly_spark;
        const pLook = smoother(invLerp(tSpark, tSpark + 1.45, t));
        // Poetically dissolve Pip's sunset cloud right on "Oh—look!" + glide safely down-right (s=1.105!)
        const camInfo = applyCamera(cam, lerp(50.0, 54.7, pLook), lerp(50.0, 54.7, pLook), lerp(1.00, 1.105, pLook));

        animCloud(root.querySelector('#c11_pip'), t, pVis(P.p11_no) - 0.15, { bobAmp: 2.2, fadeOutAt: tSpark, fadeOutDur: 0.45 });
        animSunsetIcon(root.querySelector('#c11_pip .sunset-anim'), t, pVis(P.p11_no), 2.8);
        animBubble(root.querySelector('#b11_no'), t, pVis(P.p11_no), pVis(P.p11_saw), 0.85);
        animBubble(root.querySelector('#b11_saw'), t, pVis(P.p11_saw), pVis(P.p11_ohlook), 0.85);
        animBubble(root.querySelector('#b11_look'), t, pVis(P.p11_ohlook), null, 0.95);

        // Spark FIRST FIREFLY alive right at (85.37%, 85.44%) with additive 'screen' blend locked to abdomen!
        const ffOn = smoother(invLerp(tSpark - 0.05, tSpark + 0.45, t));
        root.querySelector('#sp11OrigFF').style.opacity = ffOn.toFixed(4);
        const cv = root.querySelector('canvas');
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 1656, 924);
        if (ffOn > 0.01) {
          ctx.globalCompositeOperation = 'screen';
          const fx = 1656 * 0.8537;
          const fy = 924 * 0.8544;
          const pulse = 0.60 + 0.40 * (0.5 + 0.5 * Math.sin((t - tSpark) * 4.2));
          drawFireflyGlow(ctx, fx, fy, 38 + 10 * pulse, ffOn * 0.48 * pulse);
          ctx.globalCompositeOperation = 'source-over';
        }
        return camInfo;
      },
    },

    s12_fireflies: {
      html: `<div class="pano-stage" style="background:#253352;">
        <img class="pano-bg" src="/book-1/illustrations/sp12_fireflies.jpg"/>
        <canvas class="fx-canvas" width="1656" height="924"></canvas>
        ${panoBubble({ id: 'b12_ff', text: 'Fireflies!', speaker: 'pip', x: 0.90, y: 0.85, maxW: 2.65, tail: 'none', pt: 24.0, night: true, align: 'center' })}
        ${panoBubble({ id: 'b12_in', text: "Good thing you didn't go inside.", speaker: 'pip', x: 0.90, y: 1.98, maxW: 3.35, tail: 'down-center', pt: 19.8, night: true })}
        ${panoBubble({ id: 'b12_ass', text: "Good thing I didn't assume.", speaker: 'kit', x: 12.85, y: 3.22, maxW: 2.55, tail: 'down-center', pt: 20.0, night: true })}
        <div class="spine-shadow night"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s12_fireflies.dur, lt));
        const camInfo = applyCamera(cam, lerp(49.5, 50.3, p), 50.0, lerp(1.036, 1.00, p));

        animBubble(root.querySelector('#b12_ff'), t, pVis(P.p12_fireflies), pVis(P.p12_good_in), 0.90);
        animBubble(root.querySelector('#b12_in'), t, pVis(P.p12_good_in), pVis(P.p12_good_ass), 0.88);
        animBubble(root.querySelector('#b12_ass'), t, pVis(P.p12_good_ass), null, 0.94);

        const cv = root.querySelector('canvas');
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 1656, 924);
        ctx.globalCompositeOperation = 'screen';
        const pts = CENTROIDS.sp12_fireflies || [];
        pts.forEach((pt, idx) => {
          const ph = idx * 1.13;
          const wave = 0.5 + 0.5 * Math.sin(t * (1.7 + (idx % 5) * 0.25) + ph);
          const x = (pt.x_pct / 100) * 1656;
          const y = (pt.y_pct / 100) * 924;
          drawFireflyGlow(ctx, x, y, 16 + 10 * wave, 0.36 * wave);
        });
        sp12Extra.forEach((f) => {
          const wave = 0.5 + 0.5 * Math.sin(t * f.spd * 2.1 + f.ph);
          const x = f.x * 1656 + Math.sin(t * f.spd + f.ph) * 18;
          const y = f.y * 924 + Math.cos(t * f.spd * 0.8 + f.ph) * 12;
          drawFireflyGlow(ctx, x, y, f.r * (0.8 + 0.4 * wave), 0.55 * wave);
        });
        ctx.globalCompositeOperation = 'source-over';
        return camInfo;
      },
    },

    s13_seed: {
      html: `<div class="pano-stage" style="background:#253352;">
        <img class="pano-bg" src="/book-1/illustrations/sp13_sitting_seed.jpg"/>
        <canvas class="fx-canvas" width="1656" height="924"></canvas>
        ${panoBubble({ id: 'b13_why', text: 'Why do you ask?', speaker: 'pip', x: 0.85, y: 0.82, maxW: 3.30, tail: 'down-center', pt: 20.0, night: true })}
        ${panoBubble({ id: 'b13_clar', htmlBody: `I ask to ${coreWordSlot('clarify')}`, speaker: 'kit', x: 4.35, y: 1.86, maxW: 3.45, tail: 'down-center', pt: 21.5, night: true })}
        ${panoBubble({ id: 'b13_rest', htmlBody: `because I don&rsquo;t ${coreWordSlot('assume')} to ${coreWordSlot('know')} if you ${coreWordSlot('intend')} to ${coreWordSlot('imply')}.`, speaker: 'kit', x: 9.55, y: 2.62, maxW: 6.10, tail: 'left', pt: 21.5, night: true })}
        <div class="spine-shadow night"></div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s13_seed.dur, lt));
        const camInfo = applyCamera(cam, 50.0, 50.0, lerp(1.00, 1.032, p));

        animBubble(root.querySelector('#b13_why'), t, pVis(P.p13_whyask), pVis(P.p13_clarify), 0.86);
        animBubble(root.querySelector('#b13_clar'), t, pVis(P.p13_clarify), null, 0.96);
        animBubble(root.querySelector('#b13_rest'), t, pVis(P.p13_seed_rest), null, 0.96);

        // Print-native ZERO-reflow illumination of the 5 core words locked to Whisper timestamps!
        const cwTimes = Hc.sp13_core_words || {};
        const cwList = ['clarify', 'assume', 'know', 'intend', 'imply'];
        cwList.forEach((cw) => {
          const slot = root.querySelector(`.core-slot[data-core="${cw}"]`);
          const info = cwTimes[cw];
          if (!slot || !info) return;
          const prog = outCubic(invLerp(info.start - 0.04, info.start + 0.28, t));
          const reg = slot.querySelector('.core-reg');
          const bld = slot.querySelector('.core-bold');
          const path = slot.querySelector('.core-underline path');
          reg.style.opacity = (1.0 - prog).toFixed(4);
          bld.style.opacity = prog.toFixed(4);
          slot.style.setProperty('--hl', (0.24 * prog).toFixed(4));
          path.style.strokeDashoffset = (1.0 - prog).toFixed(4);
        });

        // True sky fireflies (fixed JSON key + filtered out Pip/Kit cheek contaminants & wing specks!)
        const cv = root.querySelector('canvas');
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 1656, 924);
        ctx.globalCompositeOperation = 'screen';
        const skyPts = (CENTROIDS.sp13_sky_fireflies || []).filter(
          (pt) => (pt.px ?? 30) >= 20 && !(pt.y_pct > 55 && pt.x_pct > 15 && pt.x_pct < 35)
        );
        skyPts.forEach((pt, idx) => {
          let boost = 0;
          if (idx < cwList.length) {
            const info = cwTimes[cwList[idx]];
            if (info) {
              const dt = t - info.start;
              if (dt > 0 && dt < 0.9) boost = Math.sin((dt / 0.9) * Math.PI) * 0.50;
            }
          }
          const wave = 0.5 + 0.5 * Math.sin(t * (1.5 + (idx % 4) * 0.28) + idx * 1.37);
          drawFireflyGlow(ctx, (pt.x_pct / 100) * 1656, (pt.y_pct / 100) * 924, 18 + 12 * (wave + boost), 0.34 * wave + boost * 0.42);
        });
        // Hero winged firefly between noses (locked to drawn abdomen — zero drift!)
        const hfPulse = 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(t * 2.8));
        drawFireflyGlow(ctx, 1656 * 0.2734, 924 * 0.6316, 26 + 8 * hfPulse, 0.48 * hfPulse);
        // Distant glowing cottage porch (87.78%, 75.47%)
        const cGlow = 0.65 + 0.35 * (0.5 + 0.5 * Math.sin(t * 1.9));
        drawFireflyGlow(ctx, 1656 * 0.8778, 924 * 0.7547, 42, 0.32 * cGlow);
        ctx.globalCompositeOperation = 'source-over';
        return camInfo;
      },
    },

    s14_chilly: {
      html: `<div class="pano-stage" style="background:#253352;">
        <img class="pano-bg" src="/film/out/layers/sp14_bg_no_pip.jpg"/>
        <img id="sp14Pip" class="pano-bg" src="/film/out/layers/sp14_pip_shiver.png" style="transform-origin:24% 90%;"/>
        <img id="sp14BlinkHalf" class="pano-bg" src="/film/out/layers/sp14_kit_blink_half.png" style="opacity:0;"/>
        <img id="sp14Blink" class="pano-bg" src="/film/out/layers/sp14_kit_blink.png" style="opacity:0;"/>
        <canvas class="fx-canvas" width="1656" height="924"></canvas>
        ${panoCloud({ id: 'c14_pip', speaker: 'pip', x: 1.05, y: 0.68, w: 3.05, h: 2.12, innerHtml: iconHouseHtml(64), trail: 'down-right', night: true })}
        ${panoBubble({ id: 'b14_brr', text: "Brrr... it's getting chilly.", speaker: 'pip', x: 4.02, y: 2.52, maxW: 4.05, tail: 'down-left', pt: 19.6, night: true })}
        <div class="spine-shadow night"></div>
      </div>`,
      update(root, cam, t, lt) {
        const pGrin = smoother(invLerp(P.p14_chilly.end + 0.65, P.p14_chilly.end + 1.50, t));
        const camInfo = applyCamera(cam, lerp(49.0, 51.3, pGrin), 50.0, lerp(1.00, 1.028, pGrin));

        // Pip damped 5.0 Hz upper-body shiver anchored at boots (zero 30fps aliasing, boots stay planted!)
        const shDt = t - pVis(P.p14_chilly);
        let shRot = 0, shX = 0;
        if (shDt >= -0.08 && shDt <= 0.78) {
          const u = clamp((shDt + 0.08) / 0.86, 0, 1);
          const env = Math.sin(u * Math.PI) * Math.exp(-u * 1.4);
          const osc = Math.sin(u * Math.PI * 8);
          shRot = osc * 0.42 * env;
          shX = osc * 0.65 * env;
        }
        root.querySelector('#sp14Pip').style.transform = `translateX(${shX.toFixed(2)}px) rotate(${shRot.toFixed(3)}deg)`;

        animCloud(root.querySelector('#c14_pip'), t, pVis(P.p14_chilly) - 0.15, { bobAmp: 2.2 });
        animHouseIcon(root.querySelector('#c14_pip .house-anim'), t);
        animBubble(root.querySelector('#b14_brr'), t, pVis(P.p14_chilly), null, 0.94);

        // ONE slow, deliberate knowing Klassen cel blink (1f half-lid -> 6f closed -> 1f half-lid, ZERO ghost pupils!)
        const bd = Math.abs(t - Hc.sp14_kit_blink);
        const st14 = bd < 0.095 ? 2 : bd < 0.130 ? 1 : 0;
        root.querySelector('#sp14BlinkHalf').style.opacity = st14 === 1 ? '1' : '0';
        root.querySelector('#sp14Blink').style.opacity = st14 === 2 ? '1' : '0';

        // Soft luminance pulse traveling L->R along existing painted breeze curl + distant window glow + 7 sky fireflies
        const cv = root.querySelector('canvas');
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 1656, 924);
        ctx.globalCompositeOperation = 'screen';
        const brP = invLerp(Hc.sp14_breeze_start, Hc.sp14_breeze_start + 1.9, t);
        if (brP > 0 && brP < 1) {
          const bx = lerp(1656 * 0.30, 1656 * 0.68, outCubic(brP));
          const by = 924 * 0.715 + Math.sin(brP * Math.PI * 2) * 18;
          const bAlpha = Math.sin(brP * Math.PI) * 0.22;
          const bg = ctx.createRadialGradient(bx, by, 0, bx, by, 130);
          bg.addColorStop(0, `rgba(218, 232, 250, ${bAlpha.toFixed(3)})`);
          bg.addColorStop(1, 'rgba(218, 232, 250, 0)');
          ctx.fillStyle = bg;
          ctx.beginPath(); ctx.arc(bx, by, 130, 0, Math.PI * 2); ctx.fill();
        }
        drawFireflyGlow(ctx, 1656 * 0.9141, 924 * 0.6915, 34, 0.35 + 0.12 * Math.sin(t * 2.1));
        (CENTROIDS.sp14_fireflies || []).forEach((pt, idx) => {
          const wave = 0.5 + 0.5 * Math.sin(t * 1.8 + idx * 1.7);
          drawFireflyGlow(ctx, (pt.x_pct / 100) * 1656, (pt.y_pct / 100) * 924, 15 + 7 * wave, 0.32 * wave);
        });
        ctx.globalCompositeOperation = 'source-over';
        return camInfo;
      },
    },

    s15_home: {
      html: `<div class="pano-stage" style="background:#253352;">
        <img class="pano-bg" src="/book-1/illustrations/sp15_walking_home.jpg"/>
        <canvas class="fx-canvas" width="1656" height="924"></canvas>
        ${panoBubble({ id: 'b15_1', text: 'Just to clarify—', speaker: 'kit', x: 1.15, y: 0.88, maxW: 3.35, tail: 'none', pt: 20.5, night: true })}
        ${panoBubble({ id: 'b15_2', text: "Did you intend to imply it's time to go inside?", speaker: 'kit', x: 1.15, y: 1.88, maxW: 3.85, tail: 'right', pt: 20.0, night: true })}
        ${panoCloud({ id: 'c15_merged', speaker: 'merged', merged: true, x: 11.40, y: 0.50, w: 3.40, h: 2.05, innerHtml: iconHouseHtml(70), trail: 'twin', night: true })}
        ${panoBubble({ id: 'b15_3', text: '*This* time? Yes!', speaker: 'pip', x: 9.30, y: 2.55, maxW: 2.95, tail: 'down-right', pt: 20.5, night: true })}
        ${panoBubble({ id: 'b15_4', text: 'Now I know.', speaker: 'kit', x: 13.55, y: 2.88, maxW: 2.75, tail: 'down-left', pt: 20.5, night: true })}
        <div class="spine-shadow night"></div>
      </div>`,
      update(root, cam, t, lt) {
        const pMid = smoother(invLerp(P.p15_inside.end, P.p15_yes.end + 0.8, t));
        const pEnd = smoother(invLerp(pVis(P.p15_know), S.s15_home.end - 0.5, t));
        const s = lerp(1.00, 1.028, pMid) - 0.028 * pEnd;
        const cx = lerp(50.0, 51.2, pMid) - 1.2 * pEnd;
        const camInfo = applyCamera(cam, cx, 50.0, Math.max(1.0, s));

        animBubble(root.querySelector('#b15_1'), t, pVis(P.p15_just), pVis(P.p15_inside), 0.88);
        animBubble(root.querySelector('#b15_2'), t, pVis(P.p15_inside), pVis(P.p15_yes), 0.88);
        animBubble(root.querySelector('#b15_3'), t, pVis(P.p15_yes), pVis(P.p15_know), 0.90);
        animBubble(root.querySelector('#b15_4'), t, pVis(P.p15_know), null, 0.96);

        // Native-ink Merged Sage Cloud Convergence: Pip + Kit mini-clouds converge and DISSOLVE CLEANLY
        // to 0.0 as the unified sage house blooms right on "Yes!" (ZERO protruding blue/terracotta ears!)
        const tM = Hc.sp15_cloud_merge;
        const cloud = root.querySelector('#c15_merged');
        const main = cloud.querySelector('.cloud-main');
        const d1 = cloud.querySelectorAll('.tdot-1');
        const d2 = cloud.querySelectorAll('.tdot-2');
        const mcPip = cloud.querySelector('.mc-pip');
        const mcKit = cloud.querySelector('.mc-kit');
        const mcSage = cloud.querySelector('.mc-sage');
        const inner = cloud.querySelector('.cloud-inner');

        const pDots1 = outCubic(invLerp(tM, tM + 0.22, t));
        const pDots2 = outCubic(invLerp(tM + 0.10, tM + 0.30, t));
        const pVenn = smoother(invLerp(tM + 0.14, tM + 0.62, t));
        const pSage = smoother(invLerp(tM + 0.42, tM + 0.86, t));
        const vennOut = 1.0 - smoother(invLerp(tM + 0.48, tM + 0.84, t));

        d1.forEach(d => { d.style.opacity = pDots1.toFixed(4); });
        d2.forEach(d => { d.style.opacity = pDots2.toFixed(4); });
        main.style.opacity = (pVenn > 0.01 ? 1 : 0);
        main.style.transform = `translateY(${(Math.sin(t * 1.6) * 2.2).toFixed(2)}px)`;
        mcPip.style.opacity = (pVenn * vennOut).toFixed(4);
        mcPip.style.transform = `translateX(${lerp(-24, 16, pVenn).toFixed(2)}px)`;
        mcKit.style.opacity = (pVenn * vennOut).toFixed(4);
        mcKit.style.transform = `translateX(${lerp(24, -16, pVenn).toFixed(2)}px)`;
        mcSage.style.opacity = pSage.toFixed(4);
        inner.style.opacity = pSage.toFixed(4);
        animHouseIcon(root.querySelector('#c15_merged .house-anim'), t);

        // Warm hearth doorway breathing glow + 5 escort fireflies (fixed JSON key!) + 6 twinkling stars!
        const cv = root.querySelector('canvas');
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 1656, 924);
        ctx.globalCompositeOperation = 'screen';
        const hearth = 0.72 + 0.28 * (0.5 + 0.5 * Math.sin(t * 1.7));
        drawFireflyGlow(ctx, 1656 * 0.9242, 924 * 0.6138, 175, 0.26 * hearth);
        (CENTROIDS.sp15_escort_fireflies || []).forEach((pt, idx) => {
          const wave = 0.5 + 0.5 * Math.sin(t * 2.2 + idx * 1.4);
          const x = (pt.x_pct / 100) * 1656;
          const y = (pt.y_pct / 100) * 924;
          drawFireflyGlow(ctx, x, y, 22 + 8 * wave, 0.44 * wave);
        });
        sp15Stars.forEach((st) => {
          const tw = 0.5 + 0.5 * Math.sin(t * 2.1 + st.ph);
          drawFireflyGlow(ctx, st.x * 1656, st.y * 924, 14 + 5 * tw, 0.24 * tw);
        });
        ctx.globalCompositeOperation = 'source-over';
        return camInfo;
      },
    },

    s16a_colophon: {
      html: `<div class="hd-stage colophon-wrap">
        <div id="colMark" style="transform-origin:50% 50%;">${fireflyMarkSvg(104, 'ffGradCol')}</div>
        <div class="colophon-series">SHORT BIG WORDS &middot; BOOK 1</div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s16a_colophon.dur, lt));
        const camInfo = applyCamera(cam, 50, 50, lerp(1.00, 1.025, p));
        const mark = root.querySelector('#colMark');
        const fy = -6 * p + Math.sin(t * 2.1) * 2.5;
        mark.style.transform = `translateY(${fy.toFixed(2)}px)`;
        const pulse = 0.72 + 0.28 * (0.5 + 0.5 * Math.sin(t * 2.6));
        mark.querySelector('.ffm-halo').setAttribute('opacity', (0.86 * pulse).toFixed(3));
        return camInfo;
      },
    },

    s16b_backcover: {
      html: `<div class="hd-stage back-wrap">
        <div id="bkWords" class="back-words" style="opacity:0;">imply &middot; intend &middot; assume &middot; clarify &middot; know</div>
        <div id="bkRule" class="back-rule" style="opacity:0;"></div>
        <p id="bkQuote" class="back-quote" style="opacity:0;">
          &ldquo;I ask to <strong>clarify</strong> because I don&rsquo;t <strong>assume</strong><br/>to <strong>know</strong> if you <strong>intend</strong> to <strong>imply</strong>.&rdquo;
        </p>
        <div id="bkFF" style="margin-top:40px; opacity:0;">${fireflyMarkSvg(86, 'ffGradBack')}</div>
        <div id="bkFoot" class="back-footer" style="opacity:0;">
          SHORT BIG WORDS &middot; BOOK 1
          <span class="back-url">shortbigwords.com</span>
        </div>
      </div>`,
      update(root, cam, t, lt) {
        const p = smoother(invLerp(0, S.s16b_backcover.dur, lt));
        const camInfo = applyCamera(cam, 50, 50, lerp(1.02, 1.00, p));
        root.querySelector('#bkWords').style.opacity = outCubic(invLerp(0.4, 1.2, lt)).toFixed(4);
        root.querySelector('#bkRule').style.opacity = outCubic(invLerp(0.8, 1.5, lt)).toFixed(4);
        root.querySelector('#bkQuote').style.opacity = outCubic(invLerp(1.1, 2.0, lt)).toFixed(4);
        root.querySelector('#bkFF').style.opacity = outCubic(invLerp(1.7, 2.5, lt)).toFixed(4);
        root.querySelector('#bkFoot').style.opacity = outCubic(invLerp(2.0, 2.8, lt)).toFixed(4);
        const ff = root.querySelector('#bkFF');
        ff.style.transform = `translateY(${(Math.sin(t * 2.0) * 3.0).toFixed(2)}px)`;
        const pulse = 0.74 + 0.26 * (0.5 + 0.5 * Math.sin(t * 2.4));
        ff.querySelector('.ffm-halo').setAttribute('opacity', (0.88 * pulse).toFixed(3));
        return camInfo;
      },
    },
  };
}

// =========================================================================
// SLOT MANAGER & TRANSITION COMPOSITOR
// =========================================================================
const slotBack = document.getElementById('slotBack');
const slotFront = document.getElementById('slotFront');
const turnShadow = document.getElementById('turnShadow');
const twilightVeil = document.getElementById('twilightVeil');
const masterFade = document.getElementById('masterFade');
const slotSceneId = { back: null, front: null };

function mountSlot(slotEl, key, sceneId) {
  if (slotSceneId[key] === sceneId) return;
  slotSceneId[key] = sceneId;
  if (!sceneId) {
    slotEl.innerHTML = '';
    return;
  }
  slotEl.innerHTML = `<div class="cam">${SCENES[sceneId].html}</div>`;
}

function findSceneIndex(t) {
  const arr = TIMING.scenes;
  for (let i = arr.length - 1; i >= 0; i--) {
    if (t >= arr[i].start) return i;
  }
  return 0;
}

function checkSafeMargins(slotEl) {
  const warnings = [];
  slotEl.querySelectorAll('[data-track="overlay"]').forEach((el) => {
    if (parseFloat(getComputedStyle(el).opacity || '0') < 0.25) return;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    const ml = r.left, mr = W - r.right, mt = r.top, mb = H - r.bottom;
    if (ml < 24 || mr < 24 || mt < 18 || mb < 18) {
      warnings.push({ id: el.id, ml: Math.round(ml), mr: Math.round(mr), mt: Math.round(mt), mb: Math.round(mb) });
    }
  });
  return warnings;
}

window.renderFrame = function renderFrame(frame, options = {}) {
  const t = frame / TIMING.fps;
  const idx = findSceneIndex(t);
  const sc = TIMING.scenes[idx];
  const lt = t - sc.start;
  const trans = sc.trans_in || { type: 'dissolve', dur: 0 };

  // Global fade-in (0..0.9s) and gentle twilight fade-out (final 1.5s)
  let mf = 0;
  if (t < 0.9) mf = 1.0 - smoother(t / 0.9);
  else if (t > TIMING.duration - 1.55) mf = smoother(invLerp(TIMING.duration - 1.55, TIMING.duration - 0.15, t));
  masterFade.style.opacity = mf.toFixed(4);

  const inTransition = idx > 0 && trans.dur > 0 && lt < trans.dur;
  let camInfo = { cx: 50, cy: 50, scale: 1 };

  if (inTransition) {
    const prev = TIMING.scenes[idx - 1];
    mountSlot(slotBack, 'back', prev.id);
    mountSlot(slotFront, 'front', sc.id);
    slotBack.style.display = 'block';
    slotFront.style.display = 'block';

    // Clamp outgoing scene time to prev.end so outgoing scenes settle calmly instead of twitching!
    const tOut = Math.min(t, prev.end);
    SCENES[prev.id].update(slotBack, slotBack.querySelector('.cam'), tOut, tOut - prev.start);
    camInfo = SCENES[sc.id].update(slotFront, slotFront.querySelector('.cam'), t, lt);

    const p = smoother(lt / trans.dur);
    // Fade outgoing bubbles & titles smoothly out in the first 38% of any transition (ZERO colliding titles or ghost bubbles!)
    const outFade = 1.0 - smoother(invLerp(0.0, 0.38, p));
    slotBack.querySelectorAll('[data-track="overlay"], .cover-header, .ht-header, .sp1-dedication, .sp1-title-header, .sp1-copy').forEach((el) => {
      const cur = parseFloat(el.style.opacity || getComputedStyle(el).opacity || '1');
      el.style.opacity = (cur * outFade).toFixed(4);
    });

    if (trans.type === 'book_turn') {
      const edgePct = (1.0 - p) * 100.0;
      slotFront.style.opacity = '1';
      slotFront.style.clipPath = `inset(0 0 0 ${edgePct.toFixed(3)}%)`;
      turnShadow.style.opacity = Math.sin(p * Math.PI).toFixed(4);
      turnShadow.style.left = `${(edgePct * 19.2 - 112).toFixed(1)}px`;
      twilightVeil.style.opacity = '0';
    } else if (trans.type === 'twilight_dissolve') {
      // Soft midnight-indigo twilight veil dip eliminates double-Kit ghosting & muddy grey midpoints!
      slotFront.style.clipPath = 'none';
      slotFront.style.opacity = p.toFixed(4);
      turnShadow.style.opacity = '0';
      twilightVeil.style.opacity = (0.58 * Math.sin(p * Math.PI)).toFixed(4);
    } else {
      slotFront.style.clipPath = 'none';
      slotFront.style.opacity = p.toFixed(4);
      turnShadow.style.opacity = '0';
      twilightVeil.style.opacity = '0';
    }
  } else {
    mountSlot(slotFront, 'front', sc.id);
    slotBack.style.display = 'none';
    slotFront.style.display = 'block';
    slotFront.style.opacity = '1';
    slotFront.style.clipPath = 'none';
    turnShadow.style.opacity = '0';
    twilightVeil.style.opacity = '0';
    camInfo = SCENES[sc.id].update(slotFront, slotFront.querySelector('.cam'), t, lt);
  }

  const marginWarnings = options.checkMargins ? checkSafeMargins(slotFront) : [];
  return { frame, t: Number(t.toFixed(3)), scene: sc.id, lt: Number(lt.toFixed(3)), cam: camInfo, marginWarnings };
};

// =========================================================================
// BOOTSTRAP: PRELOAD ALL FONTS + IMAGES BEFORE SETTING window.filmReady = true
// =========================================================================
async function preloadAll() {
  const [tRes, cRes] = await Promise.all([
    fetch('/film/out/audio/timing.json'),
    fetch('/film/firefly_centroids.json'),
  ]);
  TIMING = await tRes.json();
  CENTROIDS = await cRes.json();
  buildSceneDefs();

  const imgUrls = new Set();
  Object.values(SCENES).forEach((def) => {
    for (const m of def.html.matchAll(/src="([^"]+)"/g)) imgUrls.add(m[1]);
  });

  await Promise.all([
    document.fonts.ready,
    ...[...imgUrls].map((url) => new Promise((resolve, reject) => {
      const im = new Image();
      im.onload = () => resolve();
      im.onerror = () => reject(new Error('Failed to load ' + url));
      im.src = url;
    })),
  ]);

  window.TIMING = TIMING;
  window.filmReady = true;

  const qs = new URLSearchParams(location.search);
  if (qs.has('t')) {
    window.renderFrame(Math.round(Number(qs.get('t')) * TIMING.fps), { checkMargins: true });
  } else if (qs.has('play')) {
    const t0 = performance.now();
    const tick = (now) => {
      const f = Math.min(TIMING.frames - 1, Math.floor(((now - t0) / 1000) * TIMING.fps));
      window.renderFrame(f);
      if (f < TIMING.frames - 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  } else {
    window.renderFrame(0);
  }
}

preloadAll().catch((err) => {
  console.error(err);
  window.filmError = String(err);
});
