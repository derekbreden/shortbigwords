#!/usr/bin/env node
/**
 * Deterministic 1920x1080 Chromium + Puppeteer + FFmpeg renderer for
 * "Short Big Words: It's Getting Dark".
 *
 * Modes (Modal cloud rendering by default; pass --local to run Chrome locally):
 *   node film/render.mjs --stills [--local]   Capture 29 keyframe proofs + margin check + thumbnail
 *   node film/render.mjs --render [--local] [--workers 3] [--fresh] [--shots s02_catch,s12_fireflies]
 *   node film/render.mjs --serve              Local live preview server (?play or ?t=42.5)
 */
import fs from 'node:fs/promises';
import fss from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import http from 'node:http';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { createHash } from 'node:crypto';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '..');
const OUT = path.join(HERE, 'out');
const AUDIO = path.join(OUT, 'audio');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const MODAL_PY = [
  process.env.SBW_MODAL_PYTHON,
  path.join(os.homedir(), '.local/bin/modal-python'),
  path.join(os.homedir(), '.local/share/harness/modal-venv/bin/python'),
  path.join(os.homedir(), '.local/share/hsm/modal-venv/bin/python'),
].find((p) => p && fss.existsSync(p)) || path.join(os.homedir(), '.local/bin/modal-python');

const args = process.argv.slice(2);
const has = (s) => args.includes(s);
const arg = (s, d) => { const i = args.indexOf(s); return i >= 0 ? args[i + 1] : d; };

// Default --stills and --render to Modal cloud unless --local or SBW_RENDER_BACKEND=local is set.
if (!has('--serve') && !has('--local') && process.env.SBW_RENDER_BACKEND !== 'local') {
  if (!fss.existsSync(MODAL_PY)) {
    throw new Error(`Modal Python runtime not found at ${MODAL_PY} (pass --local to render on this Mac)`);
  }
  const modalScript = path.join(HERE, 'modal_render.py');
  if (has('--stills')) {
    execFileSync(MODAL_PY, [modalScript, 'stills'], { stdio: 'inherit' });
  }
  if (has('--render')) {
    const cmd = [modalScript, 'render'];
    if (has('--fresh')) cmd.push('--fresh');
    const shots = arg('--shots', '');
    if (shots) cmd.push('--shots', shots);
    execFileSync(MODAL_PY, cmd, { stdio: 'inherit' });
  }
  process.exit(0);
}

const PUPPETEER_PKG = [
  process.env.SBW_PUPPETEER_PKG,
  path.join(HERE, 'package.json'),
  path.join(REPO, 'package.json'),
  path.join(os.homedir(), 'Developer/homesodamachine/tools/render/package.json'),
].find((p) => p && fss.existsSync(p));
if (!PUPPETEER_PKG) {
  throw new Error('Local --local render requires puppeteer (install locally or set SBW_PUPPETEER_PKG)');
}
const require = createRequire(PUPPETEER_PKG);
const { default: puppeteer } = await import(require.resolve('puppeteer'));

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.ttf': 'font/ttf',
  '.woff2': 'font/woff2',
  '.mp4': 'video/mp4',
  '.wav': 'audio/wav',
  '.vtt': 'text/vtt',
};

const server = http.createServer(async (req, res) => {
  if (req.url === '/favicon.ico') { res.writeHead(204); res.end(); return; }
  try {
    const pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
    const full = path.resolve(REPO, '.' + pathname);
    if (!full.startsWith(REPO + path.sep)) { res.writeHead(403); res.end(); return; }
    const data = await fs.readFile(full);
    res.writeHead(200, { 'Content-Type': MIME[path.extname(full).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(data);
  } catch {
    res.writeHead(404); res.end('Not found');
  }
});

await new Promise((r) => server.listen(Number(arg('--port', '0')), '127.0.0.1', r));
const port = server.address().port;

if (has('--serve')) {
  console.log(`Live preview: http://127.0.0.1:${port}/film/stage.html?play`);
  await new Promise(() => {});
}

const clock = JSON.parse(await fs.readFile(path.join(AUDIO, 'timing.json'), 'utf8'));
const FPS = clock.fps;

async function openStagePage(browser) {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.url()}`); });
  await page.goto(`http://127.0.0.1:${port}/film/stage.html`, { waitUntil: 'networkidle0', timeout: 90000 });
  await page.waitForFunction('window.filmReady === true || window.filmError', { timeout: 90000 });
  const ferr = await page.evaluate(() => window.filmError || null);
  if (ferr) throw new Error('Stage init error: ' + ferr);
  if (errors.length) throw new Error('Page errors:\n' + errors.join('\n'));
  return { page, errors };
}

async function computeSignature() {
  const hash = createHash('sha256');
  for (const rel of ['film/stage.html', 'film/stage.js', 'film/firefly_centroids.json', 'film/out/audio/timing.json']) {
    hash.update(await fs.readFile(path.join(REPO, rel)));
  }
  return hash.digest('hex').slice(0, 16);
}

const browser = await puppeteer.launch({
  headless: true,
  executablePath: CHROME,
  args: ['--enable-webgl', '--ignore-gpu-blocklist', '--force-color-profile=srgb', '--disable-background-timer-throttling'],
});

try {
  if (has('--stills')) {
    const { page, errors } = await openStagePage(browser);
    const reviewDir = path.join(OUT, 'review');
    await fs.mkdir(reviewDir, { recursive: true });
    const P = clock.phrases;
    const Hc = clock.hero_cues;
    const S = Object.fromEntries(clock.scenes.map((s) => [s.id, s]));

    // 28 surgical verification beats covering ALL 20 scenes + every hero animation moment!
    const shots = [
      ['00_cover',          2.4],
      ['01a_halftitle',     S.s01a_halftitle.start + 1.4],
      ['01b_title',         P.p01_dedication.start + 0.6],
      ['02a_catch',         P.p02_catch.start + 0.45],
      ['02b_badoink',       Hc.badoink_beats[2] + 0.25],
      ['03a_sunset',        P.p03_a_sunset.start + 0.4],
      ['03b_house',         P.p03_a_house.start + 0.4],
      ['04a_walk_left',     P.p04_walking.start + 0.4],
      ['04b_wait_right',    P.p04_whysay.start + 0.5],
      ['05_clarify_all',    P.p05_assume.start + 0.5],
      ['06_loop_arrow',     P.p06_asking.start + 0.75],
      ['07_inside_ask',     P.p07_inside.start + 0.5],
      ['08a_prepop_cloud',  P.p08_no.start + 0.6],
      ['08b_pop_phew_wait', P.p08_wait.start + 0.4],
      ['09a_grass_silence', S.s09_grass.start + 1.0],
      ['09b_flashlight',    P.p09_flash.start + 0.7],
      ['10a_prepop',        P.p10_no.start + 0.5],
      ['10a_pop_burst',     Hc.sp10_pop_sfx + 0.35],
      ['10b_closeup_open',  P.p10_anything.start + 0.8],
      ['10b_closeup_blink', S.s10b_closeup.start + 0.36],
      ['11a_sunset_no_ff',  P.p11_saw.start + 0.4],
      ['11b_first_firefly', P.p11_ohlook.start + 0.85],
      ['12_fireflies_all',  P.p12_good_ass.start + 0.7],
      ['13_seed_5words',    P.p13_seed_rest.end + 0.45],
      ['14a_chilly_shiver', P.p14_chilly.start + 0.35],
      ['14b_klassen_blink', Hc.sp14_kit_blink],
      ['15_merged_home',    P.p15_know.start + 0.8],
      ['16a_colophon',      S.s16a_colophon.start + 2.0],
      ['16b_backcover',     S.s16b_backcover.start + 3.8],
    ];

    const allWarnings = [];
    for (const [label, tSec] of shots) {
      const frame = Math.min(clock.frames - 1, Math.max(0, Math.round(tSec * FPS)));
      const state = await page.evaluate(({ frame }) => window.renderFrame(frame, { checkMargins: true }), { frame });
      if (errors.length) throw new Error(errors.join('\n'));
      const outFile = path.join(reviewDir, `${label}.jpg`);
      await page.screenshot({ path: outFile, type: 'jpeg', quality: 94, captureBeyondViewport: false });
      const warnStr = state.marginWarnings.length ? `  MARGIN_WARN=${JSON.stringify(state.marginWarnings)}` : '';
      if (state.marginWarnings.length) allWarnings.push({ label, warnings: state.marginWarnings });
      console.log(`Still ${label.padEnd(20)} t=${tSec.toFixed(2).padStart(6)}s  cam=(${state.cam.cx.toFixed(1)},${state.cam.cy.toFixed(1)},${state.cam.scale.toFixed(3)})${warnStr}`);
    }

    // Also render clean 1280x720 YouTube Thumbnail from Cover + Firefly glow (headline top-centered!)
    await page.evaluate(() => window.renderFrame(Math.round(2.4 * 30)));
    const thumbFull = path.join(OUT, 'thumbnail_1920.jpg');
    await page.screenshot({ path: thumbFull, type: 'jpeg', quality: 96, captureBeyondViewport: false });
    execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-i', thumbFull, '-vf', 'scale=1280:720:flags=lanczos', '-q:v', '2', path.join(OUT, 'thumbnail.jpg')]);
    console.log(`\nCaptured ${shots.length} stills + thumbnail.jpg! Total margin warnings: ${allWarnings.length}`);
    await page.close();
  }

  if (has('--render')) {
    const segDir = path.join(OUT, 'segments');
    await fs.mkdir(segDir, { recursive: true });
    const sig = await computeSignature();
    const selected = arg('--shots', '').split(',').filter(Boolean);
    const workers = Math.max(1, Math.min(4, Number(arg('--workers', '3'))));
    const fresh = has('--fresh');

    const tasks = [];
    const segFiles = [];
    for (let i = 0; i < clock.scenes.length; i++) {
      const s = clock.scenes[i];
      const startFrame = Math.round(s.start * FPS);
      const endFrame = i + 1 < clock.scenes.length ? Math.round(clock.scenes[i + 1].start * FPS) : clock.frames;
      const mp4 = path.join(segDir, `${s.id}.mp4`);
      const meta = `${mp4}.json`;
      segFiles.push(mp4);
      if (selected.length && !selected.includes(s.id)) continue;
      let prior = null;
      try { prior = JSON.parse(await fs.readFile(meta, 'utf8')); } catch {}
      if (!fresh && fss.existsSync(mp4) && prior?.sig === sig && prior?.startFrame === startFrame && prior?.endFrame === endFrame) {
        console.log(`Reuse ${s.id}: ${endFrame - startFrame} frames`);
        continue;
      }
      tasks.push({ id: s.id, startFrame, endFrame, mp4, meta });
    }

    const t0All = Date.now();
    let nextIdx = 0;
    async function workerLoop(wid) {
      const { page, errors } = await openStagePage(browser);
      try {
        while (true) {
          const myIdx = nextIdx++;
          if (myIdx >= tasks.length) break;
          const job = tasks[myIdx];
          const count = job.endFrame - job.startFrame;
          const begun = Date.now();
          console.log(`[W${wid}] Render ${job.id}: frames ${job.startFrame}..${job.endFrame - 1} (${count}f)`);
          const enc = spawn('ffmpeg', [
            '-hide_banner', '-loglevel', 'warning', '-y',
            '-f', 'image2pipe', '-framerate', String(FPS), '-vcodec', 'mjpeg', '-i', 'pipe:0',
            '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', job.mp4,
          ], { stdio: ['pipe', 'ignore', 'pipe'] });
          let errLog = '';
          enc.stderr.on('data', (d) => { errLog += d.toString(); });
          const done = new Promise((res, rej) => enc.on('exit', (code) => code === 0 ? res() : rej(new Error(`ffmpeg ${job.id}: ${code}\n${errLog}`))));
          for (let f = job.startFrame; f < job.endFrame; f++) {
            await page.evaluate((fr) => window.renderFrame(fr), f);
            if (errors.length) throw new Error(errors.join('\n'));
            const buf = await page.screenshot({ type: 'jpeg', quality: 96, captureBeyondViewport: false });
            if (!enc.stdin.write(buf)) await once(enc.stdin, 'drain');
          }
          enc.stdin.end();
          await done;
          await fs.writeFile(job.meta, JSON.stringify({ sig, startFrame: job.startFrame, endFrame: job.endFrame }, null, 2) + '\n');
          const sec = ((Date.now() - begun) / 1000).toFixed(1);
          console.log(`[W${wid}] Done ${job.id} (${count}f in ${sec}s, ${(count / Number(sec)).toFixed(1)} fps)`);
        }
      } finally {
        await page.close();
      }
    }

    if (tasks.length) {
      const nW = Math.min(workers, tasks.length);
      await Promise.all(Array.from({ length: nW }, (_, k) => workerLoop(k + 1)));
      console.log(`All ${tasks.length} segments rendered in ${((Date.now() - t0All) / 1000).toFixed(1)}s`);
    }

    if (segFiles.every((p) => fss.existsSync(p))) {
      const concatTxt = path.join(OUT, 'concat.txt');
      await fs.writeFile(concatTxt, segFiles.map((p) => `file '${p.replaceAll("'", "'\\''")}'`).join('\n') + '\n');
      const pictureMp4 = path.join(OUT, 'picture.mp4');
      const masterMp4 = path.join(OUT, 'short-big-words-its-getting-dark.mp4');

      execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'warning', '-y', '-f', 'concat', '-safe', '0', '-i', concatTxt, '-c', 'copy', pictureMp4]);
      execFileSync('ffmpeg', [
        '-hide_banner', '-loglevel', 'warning', '-y',
        '-i', pictureMp4,
        '-i', path.join(AUDIO, 'mix-master.wav'),
        '-map', '0:v:0', '-map', '1:a:0',
        '-vf', 'scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-profile:v', 'high', '-level:v', '4.1',
        '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
        '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-metadata:s:a:0', 'language=eng',
        '-metadata', "title=Short Big Words: It's Getting Dark",
        '-metadata', 'artist=Derek Bredensteiner',
        '-movflags', '+faststart', '-shortest', masterMp4,
      ]);
      for (const ext of ['srt', 'vtt']) {
        await fs.copyFile(path.join(AUDIO, `film.${ext}`), path.join(OUT, `short-big-words-its-getting-dark.${ext}`));
      }
      const stat = await fs.stat(masterMp4);
      console.log(`\nMASTER FILM READY: ${masterMp4} (${(stat.size / (1024 * 1024)).toFixed(2)} MB)`);
    }
  }
} finally {
  await browser.close();
  server.close();
}
