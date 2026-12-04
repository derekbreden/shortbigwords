# *How It Was Made* — Companion Book Specification

Companion handbook to ***Short Big Words: Book 1 — It's Getting Dark*** (`8.5" × 8.5"` square, 40 interior pages).

---

## 1. Lulu Press Print & Digital Specification

- **Trim Size:** `8.5" × 8.5"` (`215.9 × 215.9 mm`), matching Book 1's footprint (`17.0" × 8.5"` open facing spread).
- **Interior Page Count:** **40 pages** (`p. 1` Half-Title + 19 facing spreads `pp. 2–39` + `p. 40` Colophon). Clears Lulu Press page limits for Perfect Bound Paperback (32–800 pp), Hardcover Casewrap (24–800 pp), Coil Bound (2–470 pp), and Saddle Stitch (4–48 pp, multiples of 4).
- **Full-Bleed Print Interior (`8.75" × 8.75"`):** `0.125"` bleed on all four edges, zero crop marks, `0.50"` outer live safe zone, `0.625"` inner binding safe zone (`1.25"` center spine gutter across facing spreads). Target stock: Lulu **80# Coated White · Premium Color**.
- **Outputs compiled by `making-of/build_making_of.py` into `docs/downloads/`:**
  1. `Short_Big_Words_How_It_Was_Made_Reader_Spreads.pdf` — 23 pages (`8.5" × 8.5"` Front Cover, p. 1, p. 40, Back Cover + 19 panoramic `17" × 8.5"` spreads).
  2. `Short_Big_Words_How_It_Was_Made_Lulu_Interior.pdf` — 40 single full-bleed pages @ `8.75" × 8.75"`.
  3. `Short_Big_Words_How_It_Was_Made_Cover.pdf` — 2 full-bleed cover plates @ `8.75" × 8.75"` (Front & Back cover for Lulu's Cover Template Generator; spine hex `#1E2A44`).

---

## 2. Palette & Embedded Typography (SIL OFL)

- **Palette:** Studio paper `#FAF6EE`, twilight code/blueprint slate `#1E2A44`, charcoal ink `#232220`, text `#141413`, slate blue `#2F5D8C` (`#E8F0F6`), warm terracotta `#B85233` (`#F8EAE4`), sage `#4E7A65` (`#EAF2EC`), firefly gold `#F2C14E` (`#E5A93B`).
- **Fonts:** `Literata` (headings), `Andika` (body prose), `Lexend` (eyebrows, diagram labels, badges) from `book-1/fonts/`, plus `JetBrains Mono` (pseudocode & code excerpts) from `making-of/fonts/`.

---

## 3. 40-Page Visual Flatplan

- **Front Cover:** Twilight studio cover with Pip & Kit holding a pencil and magnifying glass beneath a vector blueprint overlay (*How It Was Made · Behind Book 1*).
- **p. 1 (Recto):** Half-Title (*How It Was Made — A Sausage Factory Tour*) with drafting compass mark.
- **Spread 1 (pp. 2–3):** Reader Note & Colophon (L) · Visual 6-Stop Map of the Tour (R).
- **Spread 2 (pp. 4–5):** *Translators All the Way Down* — loss-tolerant translation from human words to pixels and ink (L) · 7-Layer Stack Diagram tracing `"It's getting dark."` down to silicon and paper (R).
- **Spread 3 (pp. 6–7):** *Two Clocks* — 22 months of human gestation beside 2 hours 15 minutes of active build and launch (L) · The 10 Disciplines Inside One 32-Page Book (R).
- **Spread 4 (pp. 8–9):** *Inside the Writer's Room* — isolated specialist roles replacing a single generic prompt (L) · The 13-Subagent Cast & Book 1's 5-Scenario Bake-Off (R).
- **Spread 5 (pp. 10–11):** *What the Critics Shot Down: Logic & Voice* — the Cocoa-vs-House bug, dropped `intend`, and Spread 13 billboard moved into dialogue (L) · Pseudocode: The Adversarial Review Contract (R).
- **Spread 6 (pp. 12–13):** *What the Critics Shot Down: Staging & Age-3 Minds* — eliminating 4-figure cloning, locking stage geometry, 9 camera angles (L) · 158 → 128 words, 1-bit Spread 2 legend, active clouds on Spreads 5–6, choral beats (R).
- **Spread 7 (pp. 14–15):** *Holding a Character Consistent* — real outtakes: Model Sheet Attempt 1 vs. Attempt 3, and Spread 14 Attempt 1's oval-eye drift vs. final dot-eyes (L) · The Raster/Vector Split cutaway on Spread 7 (R).
- **Spread 8 (pp. 16–17):** *Flood-Filling Four Tiny Icons* — raw opaque `.jpg` vs. border-seeded BFS transparent `.png` inside a blue cloud (L) · Annotated Pseudocode: Border-Seeded Flood Fill + What We Wrote vs. What Pillow Did (R).
- **Spread 9 (pp. 18–19):** *3,851 Lines Standing on Giants* — codebase proportion chart comparing the 5 files in `shortbigwords` against the open-source C/C++/Python engines underneath (L) · 6-Layer Library Workbench (WeasyPrint, Pango/HarfBuzz/Cairo, Pillow, Poppler, SIL Fonts, Browser/GitHub Pages) (R).
- **Spread 10 (pp. 20–21):** *Same Library, Different Worlds: WeasyPrint* — declarative HTML/CSS to PDF abstraction (L) · 4-Up Live Vector Gallery rendered by WeasyPrint right on the page: Boarding Pass, Lab Report, Invoice, Baseball Pitching Card (R).
- **Spread 11 (pp. 22–23):** *Same Libraries, Different Worlds: Pillow & Poppler* — 4-up gallery (thumbnails, our `og-card.jpg`, PDF-to-PNG vision previews, contact sheets) (L) · 4-Line SVG Bezier Cloud Math + Typography Microscope comparing Andika's single-story `a`/`g` to double-story `a`/`g` (R).
- **Spread 12 (pp. 24–25):** *One Canonical Canvas, Three PDFs* — blueprint of the `17.25" × 8.75"` master spread with `0.125"` bleed, `1.25"` spine safe zone, and CSS clipping windows (L) · Annotated Pseudocode: `speech_bubble`, `thought_cloud`, `trim-shift`, `clip-left`/`clip-right` (R).
- **Spread 13 (pp. 26–27):** *Closing the Loop: How the AI Looked at Its Pages* — visual compile → `pdftoppm` → `read_file` → edit cycle (L) · Real Catch #1: First-draft Spread 6's vanished SVG thought cloud (`width="100%"` → explicit pixel width) (R).
- **Spread 14 (pp. 28–29):** *What Only the Human Caught* — Derek's three edits (`"Why clarify?"`, `*do*` vocal stress vs. concept bolding, horizontal blue-to-blue reading trap) (L) · Real Before & After of Spread 6 with eye-tracking arrows showing the vertical staircase fix (R).
- **Spread 15 (pp. 30–31):** *One Catch Becomes a Book-Wide Rule* — Real Before & After of Spread 12 (Fireflies) fixing inverted bubble height and orphan wrap (L) · 10-Spread Audit Delta Ledger + Staircase Reading-Order Pseudocode Invariant (R).
- **Spread 16 (pp. 32–33):** *From Print PDF to `shortbigwords.com` in 31 Minutes* — `build_web_assets.py` pipeline (bleed crop → 72 WebP files @ 1.9 MB + procedural OG card) (L) · Live Desktop/Mobile Screenshots + `spreadToPage`/`pageToSpread` Pseudocode + DNS/TLS Launch Checklist (R).
- **Spread 17 (pp. 34–35):** *Making Invisible Mechanics Visible (Baseball & Books)* — how modern baseball instrumentation turns hidden mechanics into testable craft (L) · Side-by-Side Ledger: Human Spine vs. Model Fluency (R).
- **Spread 18 (pp. 36–37):** *Could You Build This Solo?* — the 10 concrete learning curves side by side, showing every tool is free and open while illustrating why assembling all 10 solo demands calendar-scale learning (L) · Five Concrete Moves for Working With an LLM (R).
- **Spread 19 (pp. 38–39):** *Meta-Colophon: Built by the Same Machine* — bill of materials of *How It Was Made* itself (WeasyPrint 68.1, Pillow 12.1, Poppler 25.07, 40pp Lulu `8.5" × 8.5"`, its own 3-critic review panel) (L) · Open Workshop repo map, open-source credits, and Pip & Kit waving beside both square books (R).
- **p. 40 (Verso):** Quiet Colophon — firefly + drafting mark above `SHORT BIG WORDS · BEHIND BOOK 1`.
- **Back Cover:** Twilight-slate companion back cover (*22 months of thinking · 13 subagents · 3,851 lines of code · 0% magic* + `shortbigwords.com`).
