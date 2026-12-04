# Short Big Words

**Read Book 1 online or download the free PDF at [shortbigwords.com](https://shortbigwords.com).**

*Short Big Words* is a series of minimalist picture books for young minds about the small, everyday words that quietly shape how we think and understand one another. Inspired by Chase Roberts's *Computer Engineering for Babies*, each book simplifies the interface without watering down the concept — zero parent-guide sidebars, zero vocabulary flashcards, and zero moralizing endings.

---

## Book 1: *It's Getting Dark*

A 32-page (`8.5" × 8.5"`) picture book built around five short words that govern how every other sentence is read:

> **clarify · assume · know · intend · imply**
>
> *"I ask to **clarify** because I don't **assume** to **know** if you **intend** to **imply**."*

Using one visual grammar — **solid bubbles for words said out loud, dashed colored clouds for pictures inside our heads** — Pip and Kit play out both branches of *"if you intend to imply"*:

1. **Main Arc (State `0` — No hidden hint):** Pip looks up at dusk and says simply, *"It's getting dark."* Instead of assuming playtime is over, Kit asks to clarify, clears two warm guesses, and discovers Pip didn't intend to imply anything at all — keeping both friends outside long enough to see twilight fireflies light up the grass.
2. **Playful Encore (State `1` — Intended hint):** Later, Pip shivers in a cool breeze and glances toward the lit porch: *"Brrr... it's getting chilly."* Kit smiles and asks the exact same clarifying question — and this time Pip laughs: *"This time? Yes!"*

---

## Downloads

| Edition | File | Details |
|---|---|---|
| **Reader Spreads PDF** | [`docs/downloads/Short_Big_Words_Reader_Spreads.pdf`](docs/downloads/Short_Big_Words_Reader_Spreads.pdf) | 19 pages — `8.5" × 8.5"` covers/half-title/colophon + 15 panoramic `17" × 8.5"` spreads for screen & tablet reading. |
| **Lulu Press Interior PDF** *(Print Kit 1 of 2)* | [`docs/downloads/Short_Big_Words_Lulu_Interior.pdf`](docs/downloads/Short_Big_Words_Lulu_Interior.pdf) | 32 single pages @ `8.75" × 8.75"` (`0.125"` full bleed all 4 sides, no crop marks) — upload together with the Hardcover Cover PDF on Lulu Press (`8.5" × 8.5"` Square Hardcover Casewrap, 80# Coated White Premium Color). |
| **Lulu Hardcover Cover PDF** *(Print Kit 2 of 2)* | [`docs/downloads/Short_Big_Words_Cover.pdf`](docs/downloads/Short_Big_Words_Cover.pdf) | 1-page `19.00" × 10.25"` direct-upload Lulu Hardcover Casewrap spread (`0.625"` wrap all 4 sides, `0.25"` spine, barcode zone clear) — upload together with the Interior PDF. |

---

## Repository Structure

```text
shortbigwords/
├── book-1/
│   ├── build_book.py         # Canonical WeasyPrint builder compiling all 3 PDFs
│   ├── fonts/                # Embedded SIL OFL fonts (Andika, Literata, Lexend)
│   └── illustrations/        # Model sheet, transparent spot icons, and 19 spread plates
├── scripts/
│   └── build_web_assets.py   # Renders WebP spreads, trimmed square pages, thumbs & OG card
└── docs/                     # Static website served via GitHub Pages at shortbigwords.com
    ├── index.html
    ├── styles.css
    ├── reader.js
    ├── downloads/            # Canonical PDFs
    └── assets/               # Optimized WebP reader assets & Open Graph card
```

## Rebuilding the Book & Web Assets

Requires Python 3, [WeasyPrint](https://weasyprint.org/), Pillow, and `pdftoppm` (Poppler):

```bash
# 1. Rebuild all three PDFs into docs/downloads/
python3 book-1/build_book.py

# 2. Regenerate WebP spreads, trimmed single pages, thumbnails, and Open Graph card
python3 scripts/build_web_assets.py
```

---

*Inspired by Chase Roberts's* Computer Engineering for Babies. *Book text and illustrations © 2026 Derek Bredensteiner.*
