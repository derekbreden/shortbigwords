# *Short Big Words* — Repeatable Book-Making Process

Gate-driven workflow proven on Book 1 (*It's Getting Dark*) and reusable for every volume in the series.

---

## Stage 0: Author Lock (Before Research or Drafting)

Do **not** invent a book's core concept or begin drafting from website placeholder cards. Lock five calls with Derek first:

1. **Core Concept, Word Set & Seed Sentence:** The 3–6 words (or single-word focus) and any seed sentence or phrasing that anchors their operational boundaries.
2. **Cast & Visual Continuity:** Continue with Pip & Kit + solid-bubble / dashed-cloud grammar (plus at most one new visual mechanic), or introduce new characters?
3. **Target Age & Complexity Step:** Same age 3+ dual-audience bar (`32 pp`, `8.5" × 8.5"`, ~130–220 words), or a deliberate step up?
4. **Standalone vs. Sequential:** Readable in any order, or building explicitly on earlier volumes?
5. **"Don't Lose This" Guardrails:** The easy cliché, watered-down synonym, or emotional tone trap to refuse up front.

---

## Stage 1: Epistemic & Pedagogy Spec

- Write an explicit **Operational Word Boundary Table** distinguishing every target word from its closest neighbors (what it means, what it is *not*, and how a child sees it happen in the physical world).
- Define both branches of the truth table (**State `0`** and **State `1`**) so the story proves both sides without smuggling in a hidden presupposition.
- Spawn focused read-only research subagents only if the book enters a new developmental-science domain not already covered in [PEDAGOGY.md](PEDAGOGY.md).
- **Exit gate:** Every target word has a sharp observable boundary; zero drift from Derek's voice and guardrails.

---

## Stage 2: Scenario Bake-Off & 32-Page Flatplan

Score **4–5 concrete everyday scenarios** (1–5 scale, `/40`) across 8 dual-audience criteria:
1. Age-3 concrete stakes
2. Adult mirror resonance
3. Benevolent ambiguity (zero malice/tricks)
4. Cleanly tests both State `0` and State `1`
5. Rhythm / loop / spiral structure fit
6. Visual "LED" payoff arc (like Book 1's fireflies)
7. Read-aloud / bedtime pull
8. Minimalist drawability (55–65% open upper sky)

Select the winning scenario (check with Derek if two finalists pull in meaningfully different directions), then build the full **32-page flatplan**:
- Page 1: Quiet half-title (recto)
- Spreads 1–15 (pp. 2–31): Dedication/Title, 1-bit visual rule spread, rising spiral/loop, State `0` payoff, earned synthesis spread, State `1` playful callback, warm close
- Page 32: Quiet colophon (verso)
- Lock stage geometry, continuous prop tracking, camera-angle variety, and sky/color progression before writing prose.

---

## Stage 3: Manuscript Drafting & 3 Blank-Slate Adversarial Critics

Draft the complete spread-by-spread manuscript (spoken dialogue, visual staging, thought-cloud/mechanic states, word counts), then send it to **three isolated fresh subagents** (blank slate, no author-chat loyalty) with an explicit mandate to flag **`[BLOCKING]`** defects:

1. **Age-3 Read-Aloud & Developmental Tester:** Audits couch bedtime mouthfeel, working-memory load (≤ 20 words/spread), active visual scaffolding during abstract dialogue, choral toddler beats, and 1-bit-per-page onboarding.
2. **Epistemic & Author-Voice Critic:** Audits every target word's operational boundary, checks for dropped-word semantic leaks (like Book 1's `"didn't imply"` → `"didn't intend to imply"`), checks **1:1 predicate & icon parity** between State `0` and State `1` (preventing Book 1's draft Cocoa-vs-House mismatch), checks agency preservation, and rejects pasted-in billboards or moralizing lines.
3. **Picture-Book Editorial Director & Staging Choreographer:** Audits spatial left/right continuity, One-Pip/One-Kit-per-panoramic-spread rule, camera variety, recto page-turn valves, Nikolajeva-Scott counterpoint (cutting text that narrates the drawing), and prop continuity.

- **Exit gate:** Zero unresolved `[BLOCKING]` critiques across all three reviewers; total spoken words within working-memory ceiling; zero sidebars or morals.

---

## Stage 4: Art Reference Lock & Spot Icons

- Reuse [book-1/illustrations/model_sheet.jpg](../book-1/illustrations/model_sheet.jpg) for Pip & Kit (or lock a fresh 3×2 reference sheet before generating any spread).
- Generate any standalone thought-cloud / mechanic spot icons first and strip outer paper backgrounds with border-seeded outside-in flood fill (`tolerance=28`) into transparent `*_cut.png` cutouts.
- **Exit gate:** Visually inspected model sheet and transparent spot icons; zero opaque sticker rectangles inside colored clouds.

---

## Stage 5: Illustration Generation & Consistency QA

- Generate cover, half-title, title plate, and all story spreads anchored directly to the locked model sheet (using separate `1:1` panels for any split-beat spreads).
- Prompt every plate explicitly for **zero text, zero bubbles, zero clouds, zero borders**, uniform `#232220` ink weight, deadpan dot-eyes (no arched eyebrows), and 55–65% open upper sky.
- **Inspect EVERY single generated image visually** (`read_file`); regenerate any plate with character drift, leaked letters, extra hair tufts, sly eyebrows, or crowded skies.

---

## Stage 6: Deterministic Multi-PDF Typesetting

- Author `book-N/build_book.py` on top of the mounted `print-press` bench (`harness_press`: `LULU_85X85_CW_32`, `build_reader_html`, `build_lulu_interior_html`, `build_casewrap_cover_html`, `speech_bubble`, `preflight_pdf`) compiling all three deliverables directly into `docs/downloads/` from one `17.25" × 8.75"` master canvas (following [ART_BIBLE.md](ART_BIBLE.md) safe zones, typography, and explicit-pixel SVG rules):
  - Reader Spreads PDF (`17.0" × 8.5"` spreads + `8.5" × 8.5"` covers/half-title/colophon)
  - Lulu Interior PDF (`32 pp @ 8.75" × 8.75"` full bleed)
  - Lulu Hardcover Casewrap Cover PDF (`19.00" × 10.25"` wrap spread, barcode corner clear)
- Build with `press-python book-N/build_book.py` and pass `craft-press preflight --spec lulu-8.5x8.5-cw-32 --check-raster` on both print PDFs.

---

## Stage 7: Full-Book Visual Proofing, Human Read-Aloud & Publishing

1. Run `visual-proof pdf` on the Reader Spreads PDF with `--trim 8.5x8.5 --bleed 0` and on the Lulu Interior PDF with `--trim 8.5x8.5 --bleed 0.125` (page size against trim + bleed, safe and gutter margins, embedded fonts, bleed white-slivers; add `--cmyk-profile <icc>` for an ink-coverage estimate), and rasterize **every page** of the Reader Spreads PDF (plus spot-checked solo pages of the Lulu Interior PDF).
2. Visually inspect every rendered page (`read_file` / `visual-proof sheet` & `crops`) against the **Layout Invariant Checklist**:
   - Vertical staircase reading order (`1 → 2 → 3 → 4`, zero horizontal same-color scan traps across the spine)
   - Vocal italics vs. concept bolding (bold/color strictly on synthesis spread & back cover)
   - Zero orphan single-word bubble wraps; natural clause breaks
   - Crisp bubble-tail aim clear of caps, hair tufts, faces, and cloud trails
   - Crisp night-sky thought-cloud contrast
   - Every text element inside `0.50"` outer / `0.625"` gutter safe margins
3. Present visual proofs to Derek for his **human read-aloud pass** and apply his catches book-wide.
4. Only after Derek signs off: extend `scripts/build_web_assets.py` (via `press-python`), `shop.json` (via `craft-shop`), and `docs/` for the new book on `shortbigwords.com`, update `README.md` and `SERIES_BIBLE.md`, and optionally run the Lulu hardcover + `film/` release pipelines.
