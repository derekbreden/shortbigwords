# Short Big Words

The [README](README.md) maps the published books, website, and film pipeline.
Read the guide for the area you are working on before planning, drafting, or editing.

- **New books, series voice, guardrails & idea bank:** [series/SERIES_BIBLE.md](series/SERIES_BIBLE.md)
- **Early-childhood pedagogy & failure modes:** [series/PEDAGOGY.md](series/PEDAGOGY.md)
- **Visual grammar, Pip & Kit lock, typography & Lulu print spec:** [series/ART_BIBLE.md](series/ART_BIBLE.md)
- **Repeatable 7-stage book-making process & critic contracts:** [series/BOOK_PROCESS.md](series/BOOK_PROCESS.md)
- **Book 1 PDF builder:** [book-1/build_book.py](book-1/build_book.py) (built on shared `harness_press` via `press-python`)
- **Companion book (*How It Was Made*):** [making-of/ARCHITECTURE.md](making-of/ARCHITECTURE.md) & [making-of/build_making_of.py](making-of/build_making_of.py)
- **Animated film & YouTube release pipeline:** [film/README.md](film/README.md)
- **Website, WebP reader & storefront:** [scripts/build_web_assets.py](scripts/build_web_assets.py), [shop.json](shop.json) (`craft-shop`), and `docs/`
- **Mounted craft benches (`.agents/craft.json`):** `print-press` (`press-python`, `craft-press`), `visual-proof`, `direct-shop` (`craft-shop`), and `audio-post`

## What Counts

What readers see on [shortbigwords.com](https://shortbigwords.com), hold in printed `8.5" × 8.5"` Lulu hardcovers, and watch on `@shortbigwords` are the measure of the work.
Always run `craft-press preflight` and visually inspect rendered pages (`visual-proof` / `pdftoppm` + image inspection) before treating any book layout or art change as done.

## Python & Craft Tooling

Run book PDF builds and WebP asset generators with `press-python` (resolves Homebrew Python with `weasyprint`, `Pillow`, `pdfplumber`, and `harness_press` on `PYTHONPATH`). Run film scripts with `video-python` (see [film/README.md](film/README.md)).

## Public Repository Boundary

`derekbreden/shortbigwords` is **public**. Keep private personal notes, family details beyond published dedications, financial/tax records, credentials, and local absolute paths out of this repository.

## Shared Checkout

Work directly on `main`, keep current with `origin/main`, stage only your paths, and push cleanly.
