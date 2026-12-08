# *Short Big Words* — Art, Typography & Print Bible

Visual continuity, vector/raster architecture, layout invariants, and print specifications shared across the series.

---

## 1. Visual Aesthetic & Raster/Vector Split

**"xkcd conceptual economy × Jon Klassen deadpan dot-eyes × Oliver Jeffers quiet space × Chase Roberts schematic clarity."**

- **Linework:** Uniform hand-drawn charcoal fineliner pen (`#232220`), clean unshaded 2D side-view staging, zero heavy crosshatching, zero painterly clutter, zero 3D rendering.
- **Negative Space:** Reserve **55–65% open uncluttered sky/paper** in the upper region of every spread so vector bubbles and thought clouds sit cleanly clear of heads, props, and horizons.
- **Strict Raster/Vector Split:**
  - **Generated raster art (`illustrations/`) contains ZERO text, ZERO letters/numbers, ZERO speech bubbles, ZERO thought clouds, and ZERO borders.**
  - **Code (`build_book.py`) renders 100% of typography, speech bubbles, tails, scalloped dashed thought clouds, `?`, `POP!` bursts, arrows, and any optically constrained vector sky/sightline geometry (gated by programmatic geometry assertions).**
  - **Spot icons for thought clouds:** Generate standalone square illustrations on plain light paper, then strip only the outer background via **border-seeded outside-in BFS flood fill** (`tolerance=28`, white interior shapes protected by ink walls) into transparent `*_cut.png` assets.

---

## 2. Collector's 4-Ink Palette (Print-Safe, TAC < 220%)

| Token | Daytime Hex | Night-Mode Cloud Stroke | Usage |
|---|---|---|---|
| **Archival Paper** | `#FAF6EE` | — | Daylight spreads, front/back matter, character fills |
| **Charcoal Ink** | `#232220` | — | Uniform pen outlines, horizons, limbs, dot eyes |
| **Typography Ink** | `#141413` | — | Read-aloud dialogue text (>14:1 contrast) |
| **Pip — Slate Blue** | `#2F5D8C` (tint `#E8F0F6`) | `#6090BF` | Pip's knit beanie + Pip's speech border & dashed thought clouds |
| **Kit — Warm Terracotta** | `#B85233` (tint `#F8EAE4`) | `#E0866B` | Kit's scarf + Kit's speech border, dashed clouds & `POP!` |
| **Shared Clarity — Sage Gold** | `#4E7A65` / `#F2C14E` (tint `#F2F5EC`) | `#7DB399` | Merged shared clouds, fireflies, warm porch glow |
| **Night Indigo** | `#253352` → `#3A4B6E` | — | Dusk/night skies, back cover, hardcover spine |

---

## 3. Character Model Sheet & Stage Continuity (Pip & Kit)

Locked reference: [book-1/illustrations/model_sheet.jpg](../book-1/illustrations/model_sheet.jpg).

- **Shared Proportions:** ~3.5 heads tall, round warm-cream heads in crisp charcoal ink, solid deadpan charcoal dot-eyes (1–2 mm pupil shifts carry emotion; **avoid arched eyebrows** that read sneaky or sarcastic), minimal curved mouths, plain off-white tunics, slender ink limbs, small dark rounded shoes.
- **Pip (Stage Left):** Slate-blue knit beanie cap (`#2F5D8C`) with small round pom; ~5% taller than Kit, calm open posture.
- **Kit (Stage Right):** Warm terracotta knit scarf (`#B85233`) with one short trailing end + single-stroke charcoal hair tuft; bouncier curious posture.
- **One-Per-Spread Rule:** Never clone a character twice on the same panoramic spread. When a spread requires a before/after time beat (like Book 1 Spreads 4 and 10), split the canvas into **two distinct `1:1` single-page vignettes** (`half-left` / `half-right`).
- **Spatial & Prop Continuity:** Lock left/right character sides and recurring landmark orientation across the entire book; track recurring props (e.g., Book 1's playground ball) continuously from Page 1 through the closing spread. Vary camera framing across spreads (wide, medium, crouching, nose-to-nose close-up, low ground angle, extreme close-up, high-sky panorama) so no two adjacent spreads feel like flat talking heads.

### 3b. Recurring Architecture, Projection & Physical Honesty (Tier-1 Worlds)

- **Pure Flat Orthographic 2D Lock:** Keep multi-room and exterior/interior spreads in pure flat unshaded 2D elevation/cross-section (vertical mullions, horizontal floors/sills, zero mixed 3/4 receding rooms colliding with flat exterior elevations or 2D vector overlays).
- **One Real 3D World & Zero Optical Cheats:** Every window, door, post, roof pitch, stair step, and ground material must project one consistent real building across every spread. Never erase inconvenient backgrounds into blank cream void, never draw rain on a sheltered porch door, never let light beams pierce solid roofs, and never let an "occluded" object dip into an unobstructed sightline. Fix the architecture in the blueprint — never fake the rendering.
- **Material Lock & Lighting Invariance:** Lock recurring surface materials in a verbatim table matching spoken nouns 1:1; translucent lighting effects (sunbeams, mist, shadows) must sit behind or softly around locked character/companion coats without recoloring them.
- **Hero-First Reference Chaining:** Lock the widest master exterior/cutaway plate FIRST and pass it as a mandatory visual reference into every subsequent exterior, interior, and close-up generation batch.

---

## 4. Typography & Reading-Order Invariants

Embedded SIL Open Font License typefaces live in `book-1/fonts/`:
- **`Andika` Regular / Bold / Italic:** Primary read-aloud dialogue (single-story `a` and `g`, distinct `I`/`l`/`1` for early readers; `19.5–23.5pt`, `1.32` line-height).
- **`Literata` Regular / Bold / Italic:** Cover title, half-title, dedication, display accents.
- **`Lexend`:** Quiet spaced-caps series eyebrows and colophon marks.

**Hard Layout Rules (verified visually on every build):**
1. **Spoken prosody vs. concept spotlighting:** Ordinary dialogue uses regular `Andika` with true `Andika-Italic` strictly for vocal emphasis (`*do*`, `*This*`). Bold/colored target-word spotlighting appears **only** on the earned synthesis spread and back cover.
2. **Vertical staircase reading order:** Whenever dialogue spans both facing pages, every right-page bubble must begin **strictly below the bottom edge** of the left-page bubble(s) that precede it (`1 → 2 → 3 → 4`), preventing Gestalt horizontal scanning across same-color bubbles.
3. **Zero orphan words & natural clause breaks:** Balance two-line bubbles at syntactic boundaries; never strand a lone word on line 2.
4. **Tail geometry & clearance:** Every speech tail points unmistakably toward its speaker with clean sky margin around hats, hair tufts, faces, and thought-cloud trails.
5. **WeasyPrint SVG rule:** Always set explicit integer pixel `width` and `height` attributes (`int(round(in * 96))`) on absolutely positioned inline SVGs (never `width="100%"`, which collapses to `0px` in WeasyPrint), and use layered low-opacity circles instead of `<radialGradient>` for soft glows.

---

## 5. Canonical Canvas & Lulu Press Print Specification

Every book compiles **three deliverables from one canonical spread layout** (`build_book.py`, built on `harness_press` / `LULU_85X85_CW_32` and run via `press-python`):

- **Master Spread Canvas:** **`17.25" × 8.75"`** (`0.125"` full bleed on all 4 outer edges; spine fold at **`x = 8.625"`**).
- **Live Safe Zones (all text, faces, and tails):**
  - Verso (left page): `x ∈ [0.625", 8.000"]`, `y ∈ [0.625", 8.125"]`
  - Recto (right page): `x ∈ [9.250", 16.625"]`, `y ∈ [0.625", 8.125"]`
  - (`0.50"` outer trim margin; `0.625"` inner gutter margin → `1.25"` center spine no-fly zone.)
- **Deliverables:**
  1. **Reader Spreads PDF:** Trimmed `8.5" × 8.5"` cover/half-title/colophon/back + `17.0" × 8.5"` panoramic facing spreads (screen & web reader source).
  2. **Lulu Press Interior PDF:** **32 single pages** @ **`8.75" × 8.75"`** (`0.125"` bleed all 4 sides, zero crop marks; Page 1 prints as the first visible recto page inside the white endsheet). Target stock: **80# Coated White · Premium Color**.
  3. **Lulu Hardcover Casewrap Cover PDF:** 1-page **`19.00" × 10.25"`** direct-upload wrap spread (`0.625"` casewrap bleed all 4 sides, `0.25"` spine, bottom-right `2.5" × 1.5"` back-cover barcode zone kept clear).
