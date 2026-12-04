#!/usr/bin/env python3
"""
Front Cover, Page 1 Half-Title, and Spreads 1–10 (pp. 2–21)
for "Short Big Words: How It Was Made".
"""
from book_helpers import (
    asset_uri,
    b1_illus_uri,
    barcode_svg,
    bfs_step_svg,
    broken_axis_timeline_svg,
    code_panel,
    corner_ticks_svg,
    cover_blueprint_overlay_svg,
    folio_pair,
    fresh_chat_diagram_svg,
    lab_slider_svg,
    mini_cloud_svg,
    page_header,
    pitching_zone_svg,
    staging_diagrams_svg,
    studio_emblem_svg,
)


def build_front_cover_inner() -> str:
    return f"""
    <div class="single-canvas cover-bg">
      <img class="bg-full" src="{asset_uri('making_cover_studio_2x.jpg')}" style="object-position: center bottom;"/>
      <div class="cover-header">
        <div class="cover-eyebrow">SHORT BIG WORDS &middot; BEHIND BOOK 1</div>
        <h1 class="cover-title">How It Was Made</h1>
        <div class="cover-rule"></div>
        <div class="cover-sub">A Visual Tour Inside <em>It&rsquo;s Getting Dark</em></div>
        <div class="cover-author">Derek Bredensteiner &middot; Companion Edition</div>
      </div>
      <div class="cover-blueprint-band">
        {cover_blueprint_overlay_svg()}
      </div>
    </div>"""


def build_page_01_inner() -> str:
    """Page 1 (Recto): Quiet Studio Half-Title."""
    return f"""
    <div class="single-canvas" style="background:#FAF6EE;">
      <div class="ht-ticks">{corner_ticks_svg(708, 708, dark=False)}</div>
      <div class="half-title-block">
        <div class="ht-eyebrow">SHORT BIG WORDS &middot; BEHIND BOOK 1</div>
        <h1 class="ht-title">How It Was Made</h1>
        <div class="ht-rule"></div>
        <div class="ht-sub">A Sausage Factory Tour</div>
        <div class="ht-emblem">{studio_emblem_svg(74, dark=False)}</div>
      </div>
    </div>"""


def build_spreads_part1() -> list[tuple[str, str]]:
    spreads: list[tuple[str, str]] = []

    # ==========================================================================
    # SPREAD 1 (pp. 2–3): Before We Open the Hood & Visual Map of the Tour
    # ==========================================================================
    sp01 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        <div class="measure-col">
          {page_header("COMPANION NOTE", "Before we open the hood")}
          <p class="prose">When someone hands you a finished 32-page children&rsquo;s book and casually mentions they built it with an AI in an evening, two reasonable reactions show up at once:</p>
          <p class="prose"><em>&ldquo;That&rsquo;s neat.&rdquo;</em> And right behind it: <em>&ldquo;Wait&mdash;what did the AI actually do, and how much of it do you really understand?&rdquo;</em></p>
          <p class="prose">This little companion book is the tour of the sausage factory. You can flip through it at your own pace over coffee instead of listening to me ramble at the kitchen table. Inside, you&rsquo;ll see the writer&rsquo;s room that argued over the draft, the real outtakes we threw away, the free open-source engines that did the heavy lifting, the logic behind the code, and the exact dividing line between what a human brought and what the model brought.</p>
          <p class="prose prose-tight">Just the machinery, laid out flat on the table.</p>
        </div>
        <div class="colophon-foot">
          <p><strong>How It Was Made</strong> &middot; Companion to <em>Short Big Words: Book 1</em> (not a story volume in the series).</p>
          <p>Compiled with Gemini 4 Neon using the exact same open-source pipeline that built Book 1 &middot; Lincoln, Nebraska &middot; 2026</p>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("SIX STOPS ON THE TOUR", "Map of the factory", compact=True)}
        <div class="map-top-row">
          <div class="map-intro">Flip straight to whatever makes you curious&mdash;or follow the path from a 15-word idea to ink on paper.</div>
          <img class="map-spot-art" src="{asset_uri('making_workshop_peek_clean.jpg')}" alt="Pip and Kit peeking over a drafting table"/>
        </div>
        <div class="tour-list">
          <div class="tour-stop"><span class="tour-badge b-blue">01</span><div class="tour-body"><div class="tour-head"><strong>Translators All the Way Down</strong><span class="tour-pp">pp. 4&ndash;7</span></div><p>Why speed looks like mystery, what AI weights actually are, and the ten skills inside one small book.</p></div></div>
          <div class="tour-stop"><span class="tour-badge b-terra">02</span><div class="tour-body"><div class="tour-head"><strong>The Writer&rsquo;s Room</strong><span class="tour-pp">pp. 8&ndash;13</span></div><p>Thirteen specialist sub-chats, a five-story bake-off, and what three blank-slate critics shot down.</p></div></div>
          <div class="tour-stop"><span class="tour-badge b-sage">03</span><div class="tour-body"><div class="tour-head"><strong>Art &amp; Constraints</strong><span class="tour-pp">pp. 14&ndash;17</span></div><p>Character cheat sheets, sneaky-eyebrow outtakes, why AI drew zero letters, and cutting out four icons.</p></div></div>
          <div class="tour-stop"><span class="tour-badge b-blue">04</span><div class="tour-body"><div class="tour-head"><strong>The Engine Room</strong><span class="tour-pp">pp. 18&ndash;25</span></div><p>3,851 lines standing on millions of lines of free software&mdash;and what else those exact libraries build.</p></div></div>
          <div class="tour-stop"><span class="tour-badge b-terra">05</span><div class="tour-body"><div class="tour-head"><strong>Real Bugs Caught &amp; Fixed</strong><span class="tour-pp">pp. 26&ndash;31</span></div><p>How the AI looked at its own pages, three bugs only a human caught, and the full-book sweep.</p></div></div>
          <div class="tour-stop"><span class="tour-badge b-sage">06</span><div class="tour-body"><div class="tour-head"><strong>Web, Craft &amp; Honesty</strong><span class="tour-pp">pp. 32&ndash;39</span></div><p>Shipping <code>shortbigwords.com</code>, modern baseball mechanics, and what &ldquo;understanding it&rdquo; really means.</p></div></div>
        </div>
      </div>
      {folio_pair(2, 3, "ORIENTATION")}
    </div>"""
    spreads.append(("sp01", sp01))

    # ==========================================================================
    # SPREAD 2 (pp. 4–5): Translators All the Way Down + 7-Layer Stack
    # ==========================================================================
    sp02 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        <div class="measure-col">
          {page_header("PART 1 · THE BIG PICTURE", "Translators all the way down")}
          <p class="prose">Honestly, skepticism about AI-made books is healthy&mdash;plenty of AI projects really are generic, unchecked mush. And for most of history, <strong>time spent</strong> was our receipt for care: if an author disappeared for months, the calendar proved they wrestled with the messy parts. When a tool compresses months of execution into an evening, it is fair to wonder whether nobody looked inside the box.</p>
          <p class="prose">Here is the simplest accurate picture of what a <strong>Large Language Model (LLM)</strong> like Gemini 4 Neon actually is: during training, it digested billions of pages of books, technical manuals, design guides, and public code, compressing patterns from all of it into billions of tuned numbers (called its <em>weights</em>). It isn&rsquo;t magic and it isn&rsquo;t a tiny person&mdash;it is a <strong>loss-tolerant translator</strong>.</p>
          <p class="prose">Computing has always been a stack of translators: human code into C, C into machine instructions, instructions into voltage, voltage into ink or light. Every older layer demanded rigid grammar on both sides. Now the top layer translates messy human intent down into working specs, drawings, and layout code&mdash;and translates them right back up so a human can check every seam.</p>
        </div>
        <div class="margin-pull">
          <div class="pull-tag">KEY IDEA</div>
          <p>Every layer below #2 existed years before modern AI. The model didn&rsquo;t replace the stack&mdash;it learned to speak to all of it.</p>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("ONE SENTENCE · SEVEN LAYERS DOWN", "Tracing &ldquo;It&rsquo;s getting dark.&rdquo;", compact=True)}
        <div class="stack-wrap">
          <div class="stack-tier st-human"><span class="st-num">1</span><div class="st-body"><div class="st-title">Human Idea <span class="st-sub">Derek &middot; Jan 2025&ndash;Dec 2026</span></div><p>Teach five everyday words without lecturing; zero malice; let a 3-year-old see two minds at once.</p></div></div>
          <div class="stack-tier st-llm"><span class="st-num">2</span><div class="st-body"><div class="st-title">Large Language Model <span class="st-sub">Gemini 4 Neon</span></div><p>Translates intent into research notes, a 32-page script, critic audits, art briefs, and layout code.</p></div></div>
          <div class="stack-tier st-code"><span class="st-num">3</span><div class="st-body"><div class="st-title">Page Blueprint Code <span class="st-sub">build_book.py &middot; HTML &amp; CSS</span></div><p><code>speech_bubble(&quot;It&apos;s getting dark.&quot;, &quot;pip&quot;, x=4.45&quot;, y=2.75&quot;)</code></p></div></div>
          <div class="stack-tier st-eng"><span class="st-num">4</span><div class="st-body"><div class="st-title">Letter &amp; Box Layout <span class="st-sub">WeasyPrint &middot; Pango &middot; HarfBuzz</span></div><p>Spaces every letter cleanly, wraps lines, turns CSS inches into exact geometry on the page.</p></div></div>
          <div class="stack-tier st-eng"><span class="st-num">5</span><div class="st-body"><div class="st-title">Crisp Curves &amp; Fonts <span class="st-sub">pydyf &middot; fontTools &middot; Andika</span></div><p>Writes mathematical vector outlines for dashed clouds and early-reader letters&mdash;sharp at any zoom.</p></div></div>
          <div class="stack-tier st-pdf"><span class="st-num">6</span><div class="st-body"><div class="st-title">Print &amp; Screen PDFs <span class="st-sub">32 full-bleed pages &middot; 19 screen views</span></div><p>Packs all art, fonts, and vector bubbles into files ready for Lulu Press or a tablet screen.</p></div></div>
          <div class="stack-tier st-phys"><span class="st-num">7</span><div class="st-body"><div class="st-title">Physical World <span class="st-sub">Ink on 80-lb coated paper / pixels on glass</span></div><p>Motors spinning on a printing press&mdash;or light shining through a phone screen in your hand.</p></div></div>
        </div>
      </div>
      {folio_pair(4, 5, "TRANSLATORS")}
    </div>"""
    spreads.append(("sp02", sp02))

    # ==========================================================================
    # SPREAD 3 (pp. 6–7): Two Very Different Clocks (Broken-Axis Zoom) & 10 Workbenches
    # ==========================================================================
    sp03 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("THE TIMELINE", "Two very different clocks", compact=True)}
        <div class="timeline-svg-box">{broken_axis_timeline_svg()}</div>
        <div class="clock-cols">
          <div class="clock-card cc-blue">
            <div class="cc-head">22 Months of Human Thinking</div>
            <ul>
              <li><strong>Jan 31, 2025:</strong> Wrote the 15-word seed sentence; locked a deadpan stick-figure tone (like <em>xkcd</em>).</li>
              <li><strong>Feb 2025:</strong> Locked non-presumptive <em>&ldquo;if&rdquo;</em>&mdash;never smuggling in an assumption that a hint exists.</li>
              <li><strong>Jan&ndash;Feb 2026:</strong> Notes on context, wording, and mental maps vs. reality.</li>
              <li><strong>Mar 7&ndash;8, 2026:</strong> Tied a famously ambiguous card-game rulebook pronoun to Chase Roberts&rsquo;s <em>Computer Engineering for Babies</em> for grand-nephew Elliott&rsquo;s 3rd birthday; locked warm curiosity over suspicion.</li>
            </ul>
          </div>
          <div class="clock-card cc-terra">
            <div class="cc-head">One Evening of Execution (Dec 1&ndash;2, 2026)</div>
            <ul>
              <li><strong>11:17 PM:</strong> Excavated notes, photos &amp; old chats <em>(7 min)</em>.</li>
              <li><strong>11:24 PM:</strong> Ran 3 specialist research tracks in parallel <em>(6 min)</em>.</li>
              <li><strong>11:30 PM:</strong> Story bake-off, Draft 1, 3 critics &rarr; final script <em>(11 min)</em>.</li>
              <li><strong>11:41 PM:</strong> Character sheet, 4 icons &amp; 19 art plates <em>(8 min)</em>.</li>
              <li><strong>11:49&ndash;12:03 AM:</strong> Cutouts, layout code &amp; 3 proofed PDFs <em>(14 min)</em> &rarr; <strong>46 min total!</strong></li>
              <li><strong>12:21&ndash;2:09 AM:</strong> Human edits + full-book reading-order sweep <em>(~60m)</em> &rarr; <code>shortbigwords.com</code> live <em>(31m)</em>.</li>
            </ul>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("WHY IT WOULD TAKE MONTHS SOLO", "Ten workbenches inside one small book", compact=True)}
        <p class="prose prose-sm">Every library used here is free and documented. The bottleneck isn&rsquo;t secrecy&mdash;it&rsquo;s that one 32-page book quietly sits at the intersection of <strong>ten different crafts</strong>:</p>
        <div class="bench-grid">
          <div class="bench-tile bt-blue"><span class="bt-num">01</span><strong>Child Development</strong><span>How 3-year-olds picture other minds &amp; track story beats</span></div>
          <div class="bench-tile bt-blue"><span class="bt-num">02</span><strong>Word Precision</strong><span>Clean boundaries between <em>imply, intend, assume, clarify, know</em></span></div>
          <div class="bench-tile bt-blue"><span class="bt-num">03</span><strong>Picture-Book Pacing</strong><span>Page-turn suspense, dot-eye humor, effortless scan order</span></div>
          <div class="bench-tile bt-terra"><span class="bt-num">04</span><strong>Print Prep</strong><span>Page count rules, edge-to-edge trim margins &amp; binding folds</span></div>
          <div class="bench-tile bt-terra"><span class="bt-num">05</span><strong>Early-Reader Type</strong><span>Simple single-story letters &amp; natural spoken line breaks</span></div>
          <div class="bench-tile bt-terra"><span class="bt-num">06</span><strong>Character Art</strong><span>Consistent figures across 19 scenes &amp; steady dusk lighting</span></div>
          <div class="bench-tile bt-sage"><span class="bt-num">07</span><strong>Image Cleanup</strong><span>Transparent icon cutouts &amp; fast-loading web pictures</span></div>
          <div class="bench-tile bt-sage"><span class="bt-num">08</span><strong>Code Typesetting</strong><span>HTML/CSS pages, crisp vector bubbles &amp; single-source PDFs</span></div>
          <div class="bench-tile bt-sage"><span class="bt-num">09</span><strong>Web Flipbook</strong><span>Desktop spreads &amp; phone single pages with zero bloat</span></div>
          <div class="bench-tile bt-gold"><span class="bt-num">10</span><strong>Going Live</strong><span>Connecting <code>shortbigwords.com</code>, HTTPS padlock &amp; free hosting</span></div>
        </div>
        <div class="caption-strip">Trained fluency across all ten workbenches meant the idea didn&rsquo;t stall waiting for months of side-quests before the first proof existed.</div>
      </div>
      {folio_pair(6, 7, "TWO CLOCKS")}
    </div>"""
    spreads.append(("sp03", sp03))

    # ==========================================================================
    # SPREAD 4 (pp. 8–9): Inside the Writer's Room (Prose+Bake-Off L · 13-Cast R)
    # ==========================================================================
    sp04 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("PART 2 · THE WRITER’S ROOM", "Don’t ask one chat to do six jobs", compact=True)}
        <p class="prose prose-sm">Type <em>&ldquo;Write a children&rsquo;s book about not assuming&rdquo;</em> into a chat box and you get predictable oatmeal: rhyming couplets, a squirrel named Sammy, and a preachy last page explaining the moral.</p>
        <p class="prose prose-sm">Instead, Derek told the main AI session to run like a real publishing studio: <em>&ldquo;Find all my notes, design a repeatable process, build the book, and spawn all the help you need.&rdquo;</em> The main session broke the job into isolated, memory-wiped <strong>sub-chats</strong>&mdash;researchers first, then a story bake-off, then Draft 1, then three critics ordered to attack it.</p>
        <div class="bakeoff-box">
          <div class="bo-head">THE 5-STORY BAKE-OFF <span class="bo-sub">Structured tie-breaker (not physics)</span></div>
          <p class="bo-note">Scoring five warm, zero-malice everyday phrases forced explicit checks&mdash;age-3 stakes, adult mirror, visual payoff, and testing both <em>No</em> and <em>Yes</em> answers to <em>&ldquo;if&rdquo;</em>&mdash;instead of running with the first cute idea.</p>
          <div class="bo-row bo-win"><span class="bo-name"><strong>&ldquo;It&rsquo;s getting dark.&rdquo;</strong> (Twilight &amp; fireflies)</span><div class="bo-bar-bg"><div class="bo-bar" style="width:100%; background:#4E7A65;"></div></div><span class="bo-score">40/40</span></div>
          <div class="bo-row"><span class="bo-name">&ldquo;That&rsquo;s a big tower.&rdquo; (Wooden blocks)</span><div class="bo-bar-bg"><div class="bo-bar" style="width:90%; background:#2F5D8C;"></div></div><span class="bo-score">36</span></div>
          <div class="bo-row"><span class="bo-name">&ldquo;You can have the last one.&rdquo; (Last cookie)</span><div class="bo-bar-bg"><div class="bo-bar" style="width:85%; background:#2F5D8C;"></div></div><span class="bo-score">34</span></div>
          <div class="bo-row"><span class="bo-name">&ldquo;You can sit over there.&rdquo; (Picnic blanket)</span><div class="bo-bar-bg"><div class="bo-bar" style="width:82.5%; background:#6B84A0;"></div></div><span class="bo-score">33</span></div>
          <div class="bo-row"><span class="bo-name">&ldquo;Your coat is right there.&rdquo; (By the door)</span><div class="bo-bar-bg"><div class="bo-bar" style="width:78.7%; background:#8B9DB3;"></div></div><span class="bo-score">31.5</span></div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("CAST OF 13 SPECIALIST SUB-CHATS", "How the studio actually divided the work", compact=True)}
        <div class="wave-card wc-blue">
          <div class="wc-top"><span class="wc-tag">WAVE 1 &middot; 3 RESEARCH SCOUTS</span><span class="wc-meta">Ran in parallel &middot; 6 min</span></div>
          <div class="wc-pills">
            <div class="wc-pill"><strong>Early-Childhood Pedagogy</strong><span>Age-3 Theory of Mind, working memory, Chase Roberts&rsquo;s zero-sidebar craft</span></div>
            <div class="wc-pill"><strong>Philosophy &amp; Voice</strong><span>Exact boundaries of all 5 words &amp; Derek&rsquo;s non-presumptive <em>&ldquo;if&rdquo;</em></span></div>
            <div class="wc-pill"><strong>Print &amp; Art Craft</strong><span>Lulu 8.5&times;8.5 specs, bleed/gutter safety, early-reader fonts &amp; 4-ink palette</span></div>
          </div>
        </div>
        <div class="wave-arrow">&darr; &nbsp; Locked specs &rarr; Wrote Draft 1 (32-page script) &nbsp; &darr;</div>
        <div class="wave-card wc-terra">
          <div class="wc-top"><span class="wc-tag">WAVE 2 &middot; 3 BLANK-SLATE CRITICS</span><span class="wc-meta">Fresh contexts &middot; 6 min</span></div>
          <div class="wc-pills">
            <div class="wc-pill"><strong>Age-3 Bedtime Tester</strong><span>Read aloud for a 3-year-old on a couch: mouthfeel, attention &amp; giggles</span></div>
            <div class="wc-pill"><strong>Word-Meaning Critic</strong><span>Audited every logic seam so no word slipped or contradicted another</span></div>
            <div class="wc-pill"><strong>Picture-Book Editor</strong><span>Checked staging variety, page-turn suspense &amp; illustration feasibility</span></div>
          </div>
        </div>
        <div class="wave-arrow">&darr; &nbsp; 11 structural fixes locked &rarr; Art Bible &nbsp; &darr;</div>
        <div class="wave-card wc-sage">
          <div class="wc-top"><span class="wc-tag">WAVE 3 &middot; 7 ILLUSTRATION WORKERS</span><span class="wc-meta">2 locks + 5 parallel batches &middot; 8 min</span></div>
          <div class="wc-pills">
            <div class="wc-pill"><strong>Character Sheet + 4 Spot Icons</strong><span>Locked Pip &amp; Kit first (3 tries) + 4 clean icons</span></div>
            <div class="wc-pill"><strong>5 Parallel Spread Batches</strong><span>Cover, front matter &amp; 14 story scenes (19 plates, all anchored to sheet)</span></div>
          </div>
        </div>
      </div>
      {folio_pair(8, 9, "THE WRITER'S ROOM")}
    </div>"""
    spreads.append(("sp04", sp04))

    # ==========================================================================
    # SPREAD 5 (pp. 10–11) — FLIPPED: Why Fresh Chats Work (L) · 3 Logic Fixes (R)
    # ==========================================================================
    sp05 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("ADVERSARIAL REVIEW · PART 1", "Why a fresh chat catches what the author missed", compact=True)}
        <p class="prose prose-sm">A fair question: <em>&ldquo;Aren&rsquo;t all three critics the same AI? Why wouldn&rsquo;t it just agree with itself?&rdquo;</em> When one chat reviews its own draft, it still holds all its prior excuses in memory. Wiping memory in a brand-new sub-chat&mdash;and assigning one strict defect-hunting lens&mdash;breaks that loyalty immediately.</p>
        <div class="fresh-svg-box">{fresh_chat_diagram_svg()}</div>
        <div class="real-quote-card">
          <div class="rq-head">REAL VERBATIM CATCH FROM THE WORD-MEANING CRITIC (DRAFT 1 AUDIT)</div>
          <p>&ldquo;<strong>[BLOCKING] B1. Spreads 14&ndash;15: Hidden Propositional Mismatch (Cocoa vs. House Door) Breaks &lsquo;Now I know.&rsquo;</strong> &mdash; Pip pictures cocoa mugs while Kit asks about going inside and declares &lsquo;Now I know!&rsquo; Kit never actually knew about the cocoa.&rdquo;</p>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("LOGIC & VOICE FIXES", "Three subtle bugs that got shot down", compact=True)}
        <div class="fix-card">
          <div class="fc-title"><span class="fc-num">01</span> The Hidden Cocoa Mismatch <span class="fc-loc">Spreads 14&ndash;15</span></div>
          <div class="fc-pair">
            <div class="fc-bad"><span class="fc-lbl">SHOT DOWN ✗</span> Pip shivered picturing <strong>cocoa mugs</strong> while Kit asked about going inside and declared <em>&ldquo;Now I know.&rdquo;</em></div>
            <div class="fc-good"><span class="fc-lbl">FIXED ✓</span> Unified Spreads 3, 7, 14 &amp; 15 to the <strong>glowing house doorway</strong> so both answers to <em>&ldquo;if&rdquo;</em> (No on Sp. 11, Yes on Sp. 15) test the exact same picture.</div>
          </div>
        </div>
        <div class="fix-card">
          <div class="fc-title"><span class="fc-num">02</span> <span>The Dropped <em>intend</em> Leak</span> <span class="fc-loc">Spread 11</span></div>
          <div class="fc-pair">
            <div class="fc-bad"><span class="fc-lbl">SHOT DOWN ✗</span> Draft 1 wrote <em>&ldquo;No! I didn&rsquo;t imply at all.&rdquo;</em> That confuses accidental shadows with speaker goals.</div>
            <div class="fc-good"><span class="fc-lbl">FIXED ✓</span> Restored the missing hinge: <strong>&ldquo;No! I didn&rsquo;t intend to imply.&rdquo;</strong> Speakers control intent, not every guess a listener forms.</div>
          </div>
        </div>
        <div class="fix-card">
          <div class="fc-title"><span class="fc-num">03</span> The Voice-of-God Billboard <span class="fc-loc">Spread 13</span></div>
          <div class="fc-pair">
            <div class="fc-bad"><span class="fc-lbl">SHOT DOWN ✗</span> Draft 1 floated the 15-word seed sentence across the night sky like a pasted-in moral poster.</div>
            <div class="fc-good"><span class="fc-lbl">FIXED ✓</span> Moved the verbatim sentence into <strong>Kit&rsquo;s calm live speech bubbles</strong> answering Pip&rsquo;s warm callback: <em>&ldquo;Why do you ask?&rdquo;</em></div>
          </div>
        </div>
      </div>
      {folio_pair(10, 11, "ADVERSARIAL CRITICS")}
    </div>"""
    spreads.append(("sp05", sp05))

    # ==========================================================================
    # SPREAD 6 (pp. 12–13): Staging Fixes (L) & Age-3 Developmental Science (R)
    # ==========================================================================
    sd = staging_diagrams_svg()
    sp06 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("ADVERSARIAL REVIEW · PART 2", "Choreography for a three-year-old’s eyes", compact=True)}
        <p class="prose prose-sm">The Picture-Book Editor noted Draft 1 read like a flat comic strip&mdash;nine straight spreads of two kids standing on the same line, sometimes drawn twice on one spread!</p>
        <div class="stage-strips">
          <div class="stage-row">
            <div class="sr-svg">{sd['cloning']}</div>
            <div class="sr-txt"><strong>No Character Cloning</strong><p>Locked One Pip &amp; One Kit per panoramic spread; square split panels appear only on Spreads 4 &amp; 10.</p></div>
          </div>
          <div class="stage-row">
            <div class="sr-svg">{sd['stage']}</div>
            <div class="sr-txt"><strong>Locked Theatrical Stage</strong><p>Draft 1 had Kit walking left toward a right-side house. Locked Pip Left, Kit Right, House Far Right, ball tracked pp. 1&ndash;31.</p></div>
          </div>
          <div class="stage-row">
            <div class="sr-svg">{sd['dusk']}</div>
            <div class="sr-txt"><strong>9 Shots &amp; Dusk Ramp</strong><p>Varied framing from wide yard to tight nose-to-nose close-up over a sky that darkens steadily every spread.</p></div>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("AGE-3 COUCH TESTER", "Small tweaks, huge bedtime payoff", compact=True)}
        <div class="sci-grid">
          <div class="sci-card sc-blue">
            <div class="sci-tag">SPREAD 2 &middot; ONE SYMBOL PER PAGE</div>
            <p>Draft 1 mixed a speech bubble and a thought cloud on the same page. Split cleanly like Chase Roberts&rsquo;s board books: <strong>Page 4 = bubble only</strong> (<em>&ldquo;Catch!&rdquo;</em>); <strong>Page 5 = cloud only</strong> (sky-high ball).</p>
          </div>
          <div class="sci-card sc-terra">
            <div class="sci-tag">SPREADS 5&ndash;6 &middot; KEEP CLOUDS ALIVE</div>
            <p>Child-development research (Wellman et al., 1996) shows visual thought bubbles unlock age-3 Theory of Mind. Kept clouds visible during the trickiest Q&amp;A&mdash;including Pip staring straight up at their own <strong>?</strong> cloud.</p>
          </div>
          <div class="sci-card sc-sage">
            <div class="sci-tag">READ-ALOUD RHYTHM &middot; CHORAL BEATS</div>
            <p>Upgraded flat lines (<em>&ldquo;Oh! Okay.&rdquo;</em>) into joyful sound beats toddlers love shouting on cue: <strong>POP!</strong> &middot; <strong>Phew! ...Wait.</strong> &middot; <strong>Brrr...</strong></p>
          </div>
          <div class="sci-card sc-gold">
            <div class="sci-tag">SHOW, DON’T NARRATE</div>
            <p>Cut redundant text describing the pictures (<em>&ldquo;I pictured going inside&rdquo;</em>) and wove <em>clarify</em> naturally into action (lifted from 2&times; to 4&times; by critics, then <strong>5&times;</strong> after Derek&rsquo;s Spread 5 edit).</p>
          </div>
        </div>
        <div class="stat-pill-bar">
          <span><strong>154</strong> spoken words</span>
          <span class="sp-dot">&middot;</span>
          <span><strong>15</strong> story spreads</span>
          <span class="sp-dot">&middot;</span>
          <span><strong>0</strong> parent sidebars</span>
          <span class="sp-dot">&middot;</span>
          <span><strong>0</strong> preachy morals</span>
        </div>
        <div class="grammar-preview-card">
          <div class="gp-head">BOOK 1&rsquo;S ONE VISUAL RULE (ESTABLISHED ON SPREAD 2)</div>
          <div class="gp-pair">
            <div class="gp-side">
              <div class="gp-bubble">Catch!</div>
              <div class="gp-cap"><strong>Solid bubble (p. 4):</strong> Words said out loud where both friends hear them.</div>
            </div>
            <div class="gp-side">
              <div class="gp-cloud-box">
                {mini_cloud_svg(108, 72, "#B85233", "#F8EAE4")}
                <img class="gp-cloud-icon" src="{b1_illus_uri('icon_ball_high_cut.png')}" alt="Bouncing ball icon"/>
              </div>
              <div class="gp-cap"><strong>Dashed cloud (p. 5):</strong> Private picture inside one head&mdash;invisible until asked.</div>
            </div>
          </div>
        </div>
      </div>
      {folio_pair(12, 13, "STAGING & SCIENCE")}
    </div>"""
    spreads.append(("sp06", sp06))

    # ==========================================================================
    # SPREAD 7 (pp. 14–15): Real Outtakes (L) & Raster vs. Vector Split (R)
    # ==========================================================================
    sp07 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("PART 3 · ART & CONSTRAINTS", "Holding characters steady&mdash;and tossing drift", compact=True)}
        <div class="outtake-pair">
          <div class="ot-card">
            <img class="ot-img-sq" src="{asset_uri('outtake_model_sheet_v1.jpg')}" alt="Model sheet attempt 1"/>
            <div class="ot-cap"><span class="ot-bad">ATTEMPT 1 ✗</span> 4 Kits, staggered layout, double hair wisps.</div>
          </div>
          <div class="ot-card">
            <img class="ot-img-sq" src="{b1_illus_uri('model_sheet.jpg')}" alt="Locked model sheet attempt 3"/>
            <div class="ot-cap"><span class="ot-ok">ATTEMPT 3 ✓</span> Locked 3&times;2 sheet passed into all 5 art batches.</div>
          </div>
        </div>
        <div class="outtake-pair" style="margin-top:0.12in;">
          <div class="ot-card">
            <img class="ot-img-zoom" src="{asset_uri('outtake_sp14_v1_zoom.jpg')}" alt="Spread 14 attempt 1 zoomed on Pip"/>
            <div class="ot-cap"><span class="ot-bad">SP. 14 TRY 1 ✗</span> Sly arched eyebrows made Pip look scheming.</div>
          </div>
          <div class="ot-card">
            <img class="ot-img-zoom" src="{asset_uri('outtake_sp14_ok_zoom.jpg')}" alt="Spread 14 accepted zoomed on Pip"/>
            <div class="ot-cap"><span class="ot-ok">TRY 2 ✓</span> Eyebrows stripped; keeps warm sideways glance &amp; shiver.</div>
          </div>
        </div>
        <div class="prompt-strip"><strong>Real Art Prompt Rule:</strong> <em>&ldquo;Flat 2D charcoal fineliner, warm cream ground, top 55% uncluttered sky&mdash;ZERO letters, ZERO speech bubbles, ZERO thought clouds.&rdquo;</em></div>
      </div>

      <div class="page-box recto">
        {page_header("THE GOLDEN ARCHITECTURAL WALL", "Never let an image model draw a single letter", compact=True)}
        <p class="prose prose-sm">A <strong>raster</strong> image is a grid of tiny colored pixels (great for expressive ink lines and twilight washes). A <strong>vector</strong> drawing is a math recipe for crisp curves and letters (sharp at billboard size). Image models garble text and margins&mdash;so we split every spread into three clean layers:</p>
        <div class="layer-stack">
          <div class="ls-row">
            <img class="ls-thumb" src="{b1_illus_uri('sp07_inside_ask.jpg')}" alt="Raw Spread 7 base art"/>
            <div class="ls-txt"><span class="ls-badge b-blue">LAYER 1 · AI RASTER ART (.jpg)</span><p>Pure scene only: Pip, Kit, ball, dusk sky. Top half intentionally open. Zero text or bubbles.</p></div>
          </div>
          <div class="ls-row">
            <div class="ls-icon-box"><img src="{b1_illus_uri('icon_house_door_cut.png')}" alt="Transparent house icon cutout"/></div>
            <div class="ls-txt"><span class="ls-badge b-sage">LAYER 2 · ICON CUTOUT (.png)</span><p>Separate minimalist cottage icon with its paper background removed cleanly (see next spread!).</p></div>
          </div>
          <div class="ls-row">
            <img class="ls-thumb" src="{asset_uri('final_sp07-09.png')}" alt="Final composited Spread 7"/>
            <div class="ls-txt"><span class="ls-badge b-terra">LAYER 3 · VECTOR CODE (SVG + HTML)</span><p>Dashed cloud, bubble tails, and embedded <em>Andika</em> type compiled in code&mdash;editable in 2 seconds without redrawing art.</p></div>
          </div>
        </div>
      </div>
      {folio_pair(14, 15, "ART & CONSTRAINTS")}
    </div>"""
    spreads.append(("sp07", sp07))

    # ==========================================================================
    # SPREAD 8 (pp. 16–17): Outside-In Flood Fill (Pillow at Work)
    # ==========================================================================
    bfs_code = [
        '<span class="cm"># One-off ~40-line asset prep script: erase outer cream,</span>',
        '<span class="cm"># stop cold at solid charcoal ink so inner walls stay white.</span>',
        '',
        '<span class="kw">function</span> <span class="fn">cut_out_icon</span>(jpg_path):',
        '    <span class="cm"># Open with Red, Green, Blue + Transparency (RGBA)</span>',
        '    img     = Pillow.open(jpg_path).convert(<span class="st">"RGBA"</span>)',
        '    bg      = img.pixel(<span class="nu">5</span>, <span class="nu">5</span>)         <span class="cm"># sample corner cream</span>',
        '    queue   = border_pixels_matching(bg, tol=<span class="nu">28</span>)',
        '    visited = <span class="fn">set</span>(queue)              <span class="cm"># mark seeds visited</span>',
        '',
        '    <span class="kw">while</span> queue <span class="kw">is not</span> empty:',
        '        (x, y) = queue.pop_front()',
        '        img.set_transparency(x, y, <span class="nu">0</span>) <span class="cm"># erase outer pixel</span>',
        '        <span class="kw">for</span> n <span class="kw">in</span> [up, down, left, right]:',
        '            <span class="kw">if</span> n <span class="kw">not in</span> visited <span class="kw">and</span> matches(n, bg, tol=<span class="nu">28</span>):',
        '                visited.add(n)',
        '                queue.push_back(n)',
        '',
        '    <span class="cm"># Soften 1-pixel edge halo touching erased pixels,</span>',
        '    <span class="cm"># scaling opacity smoothly by color distance from bg</span>',
        '    soften_border_halo(img, tol=<span class="nu">48</span>)',
        '    <span class="kw">return</span> img.crop(img.non_empty_bounds(pad=<span class="nu">16</span>))',
    ]
    sp08 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("IMAGE CLEANUP · PILLOW", "Why naive transparency punches holes in the house", compact=True)}
        <p class="prose prose-sm">The image generator saves our four tiny thought-cloud icons as solid rectangular <code>.jpg</code> files on warm cream paper. Drop one straight inside a pale-blue thought cloud and you get an ugly cream sticker box. Yet erasing <em>every</em> cream pixel punches holes straight through the cream house walls and playground ball!</p>
        <p class="prose prose-sm">The fix is an <strong>outside-in flood fill</strong>: start at the outer edges, walk inward neighbor by neighbor erasing cream pixels, and let the solid charcoal ink outline stop the flood cold.</p>
        <div class="bfs-trio">
          <div class="bfs-step">
            <div class="bfs-stage bfs-blue-bg"><img class="bfs-raw-jpg" src="{b1_illus_uri('icon_house_door.jpg')}" alt="Opaque jpg sticker on blue"/></div>
            <div class="bfs-cap"><span class="ot-bad">1. RAW .JPG</span> Opaque cream box clashes on tinted blue.</div>
          </div>
          <div class="bfs-step">
            <div class="bfs-stage-svg">{bfs_step_svg()}</div>
            <div class="bfs-cap"><span class="bf-mid">2. OUTSIDE-IN FLOOD</span> Ink outline shields white interior.</div>
          </div>
          <div class="bfs-step">
            <div class="bfs-stage bfs-cloud-bg">
              <div class="bfs-cloud-wrap">
                {mini_cloud_svg(156, 108, "#2F5D8C", "#E8F0F6")}
                <img class="bfs-cut-icon" src="{b1_illus_uri('icon_house_door_cut.png')}" alt="Clean transparent icon inside cloud"/>
              </div>
            </div>
            <div class="bfs-cap"><span class="ot-ok">3. CLEAN .PNG</span> Floats seamlessly inside any cloud.</div>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("PSEUDOCODE · ASSET PREP", "Outside-in flood fill", compact=True)}
        {code_panel(bfs_code, title="icon_cutout (one-off prep script)", badge="~40 LINES", font_pt=8.0, line_height=1.40)}
        <div class="split-bar-box">
          <div class="sb-row sb-ours"><strong>What our code wrote (~40 lines):</strong> The edge-walk rule, color tolerance (28), soft 1-pixel halo fade, and 16-pixel tight trim.</div>
          <div class="sb-row sb-theirs"><strong>What Pillow + free C code handled (100,000+ lines):</strong> Unpacking compressed JPEG photos (<code>libjpeg-turbo</code>), tracking pixel channels in memory, and saving lossless transparent PNGs (<code>zlib</code>).</div>
        </div>
      </div>
      {folio_pair(16, 17, "FLOOD FILL")}
    </div>"""
    spreads.append(("sp08", sp08))

    # ==========================================================================
    # SPREAD 9 (pp. 18–19): 3,851 Lines Standing on Giants + 6-Layer Workbench
    # ==========================================================================
    sp09 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("PART 4 · THE ENGINE ROOM", "3,851 lines standing on giants", compact=True)}
        <p class="prose prose-sm">Building a book and website doesn&rsquo;t mean inventing typography or PDF files from scratch. Book 1 plus <code>shortbigwords.com</code> lives in <strong>five core source files totaling 3,851 lines</strong>&mdash;and roughly <strong>75% of those lines are declarative styling, page structure, and coordinates</strong>, leaving only a few hundred lines of actual program logic.</p>
        <div class="iceberg-box">
          <div class="ice-above">
            <div class="ice-label-top">ABOVE THE WATERLINE &middot; WRITTEN FOR BOOK 1 + SITE (3,851 LINES)</div>
            <div class="loc-row"><span class="loc-f">docs/styles.css</span><div class="loc-bar-w"><div class="loc-bar lb-blue" style="width:100%;"></div></div><span class="loc-n">1,482</span></div>
            <div class="loc-row"><span class="loc-f">book-1/build_book.py</span><div class="loc-bar-w"><div class="loc-bar lb-terra" style="width:77.5%;"></div></div><span class="loc-n">1,149</span></div>
            <div class="loc-row"><span class="loc-f">docs/reader.js</span><div class="loc-bar-w"><div class="loc-bar lb-sage" style="width:35.3%;"></div></div><span class="loc-n">523</span></div>
            <div class="loc-row"><span class="loc-f">docs/index.html</span><div class="loc-bar-w"><div class="loc-bar lb-blue" style="width:33.5%;"></div></div><span class="loc-n">496</span></div>
            <div class="loc-row"><span class="loc-f">scripts/build_web_assets.py</span><div class="loc-bar-w"><div class="loc-bar lb-gold" style="width:13.6%;"></div></div><span class="loc-n">201</span></div>
          </div>
          <div class="ice-waterline"><span>~~~~~~~~~~ WATERLINE · MILLIONS OF LINES OF FREE OPEN-SOURCE ENGINES ~~~~~~~~~~</span></div>
          <div class="ice-below">
            <div class="ice-giant"><strong>WeasyPrint + pydyf + Pango + HarfBuzz + fontTools</strong> &middot; HTML/CSS layout, international text shaping, vector PDF curves &amp; embedded font subsets</div>
            <div class="ice-giant"><strong>Pillow + libjpeg-turbo + zlib + libwebp + FreeType</strong> &middot; Photo decoding, high-detail shrinking, blur compositing, compact web images</div>
            <div class="ice-giant"><strong>Poppler (Splash C++) + SIL Open Fonts + Browser Engines + Git / HTTPS</strong> &middot; PDF rasterization, human-crafted typefaces, global delivery</div>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("WHO DOES WHAT", "Six free engines on the workbench", compact=True)}
        <div class="wb-grid">
          <div class="wb-card">
            <div class="wb-head"><span class="wb-dot d-blue"></span><strong>WeasyPrint</strong><em>Python</em></div>
            <p class="wb-ask"><strong>You ask:</strong> Put a rounded bubble at <code>x=4.45&quot;</code> on an <code>8.75&quot;</code> page.</p>
            <p class="wb-do"><strong>It hides:</strong> Box geometry, page breaks, and assembling valid PDF files.</p>
          </div>
          <div class="wb-card">
            <div class="wb-head"><span class="wb-dot d-blue"></span><strong>Pango · HarfBuzz · pydyf</strong><em>C + Python</em></div>
            <p class="wb-ask"><strong>You ask:</strong> <code>&ldquo;What &lt;em&gt;do&lt;/em&gt; I intend?&rdquo;</code></p>
            <p class="wb-do"><strong>It hides:</strong> Letter spacing used inside Chrome &amp; Android, plus crisp mathematical PDF curves (via <code>pydyf</code> + <code>fontTools</code>).</p>
          </div>
          <div class="wb-card">
            <div class="wb-head"><span class="wb-dot d-terra"></span><strong>Pillow</strong><em>Python + C</em></div>
            <p class="wb-ask"><strong>You ask:</strong> <code>im.crop().resize().save(&quot;WEBP&quot;)</code></p>
            <p class="wb-do"><strong>It hides:</strong> Color math, sharp high-detail shrinking, soft drop shadows, and compact web compression.</p>
          </div>
          <div class="wb-card">
            <div class="wb-head"><span class="wb-dot d-terra"></span><strong>Poppler <code>pdftoppm</code></strong><em>C++</em></div>
            <p class="wb-ask"><strong>You ask:</strong> Turn every PDF page into a crisp PNG picture.</p>
            <p class="wb-do"><strong>It hides:</strong> The C++ rendering engine behind Linux PDF viewers&mdash;feeding our website and visual proofreading.</p>
          </div>
          <div class="wb-card">
            <div class="wb-head"><span class="wb-dot d-sage"></span><strong>Free Open-Licensed Fonts</strong><em>Andika · Literata</em></div>
            <p class="wb-ask"><strong>You ask:</strong> <code>font-family: &apos;Andika&apos;</code></p>
            <p class="wb-do"><strong>It hides:</strong> Thousands of hand-tuned letter outlines crafted by human typographers for young eyes.</p>
          </div>
          <div class="wb-card">
            <div class="wb-head"><span class="wb-dot d-gold"></span><strong>Browser + GitHub Pages</strong><em>Plain Web</em></div>
            <p class="wb-ask"><strong>You ask:</strong> Plain HTML, CSS, and JavaScript (no bulky kits).</p>
            <p class="wb-do"><strong>It hides:</strong> Touch swipes, fullscreen video hardware, automatic HTTPS security, and fast global hosting.</p>
          </div>
        </div>
      </div>
      {folio_pair(18, 19, "THE ENGINE ROOM")}
    </div>"""
    spreads.append(("sp09", sp09))

    # ==========================================================================
    # SPREAD 10 (pp. 20–21): Same Library, Different Worlds — WeasyPrint 4-Up Gallery
    # ==========================================================================
    sp10 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        <div class="measure-col">
          {page_header("ABSTRACTION IN ACTION", "WeasyPrint has no idea what a children&rsquo;s book is")}
          <p class="prose">Most picture books are nudged into place by hand inside desktop layout apps like Adobe InDesign. Book 1 wasn&rsquo;t. Instead, <code>build_book.py</code> writes plain <strong>HTML, CSS, and SVG</strong>&mdash;the same trio of languages behind every website&mdash;and hands that document to <strong>WeasyPrint</strong> to compile straight into a print-ready PDF.</p>
          <p class="prose">That reveals the true level of abstraction we worked at. There is no magical &ldquo;AI Picture Book&rdquo; library here. We used a workhorse document-printing engine that airlines, hospitals, banks, and front offices use every day to turn structured data into crisp printed pages.</p>
          <p class="prose">To prove it, <strong>all four miniature artifacts on the facing page were rendered live by WeasyPrint right inside this PDF</strong>&mdash;using the exact same boxes, fonts, and line-drawing tools that laid out Pip and Kit.</p>
        </div>
        <div class="compare-badge-box">
          <div class="cb-side"><strong>Hand-Placed Apps</strong><span>Drag boxes with a mouse; redo manually for each size</span></div>
          <div class="cb-vs">vs.</div>
          <div class="cb-side cb-hi"><strong>Code-Compiled (Here)</strong><span>Write coordinates once; compile 3 synced PDFs in 2 sec</span></div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("RENDERED LIVE BY WEASYPRINT RIGHT HERE", "Four other worlds from the exact same engine", compact=True)}
        <div class="gallery-2x2">
          <!-- 1. Airline Boarding Pass -->
          <div class="mini-doc md-pass">
            <div class="md-bar" style="background:#212F4B; color:#FAF6EE;">
              <span>AIRLINE BOARDING PASS</span><span>FLIGHT 418</span>
            </div>
            <div class="md-pass-route">
              <div><div class="mpr-code">OMA</div><div class="mpr-city">Omaha</div></div>
              <div class="mpr-arrow">&rarr;</div>
              <div><div class="mpr-code">ORD</div><div class="mpr-city">Chicago</div></div>
              <div class="mpr-seat"><div class="mpr-lbl">SEAT</div><div class="mpr-val">14A</div></div>
            </div>
            <div class="md-pass-meta">
              <div><span>GATE</span><strong>B12</strong></div>
              <div><span>BOARDING</span><strong>08:15</strong></div>
              <div><span>GROUP</span><strong>2</strong></div>
            </div>
            <div class="md-pass-stub">{barcode_svg(192, 26)}</div>
          </div>

          <!-- 2. Blood-Test Lab Report -->
          <div class="mini-doc md-lab">
            <div class="md-bar" style="background:#4E7A65; color:#FAF6EE;">
              <span>CLINICAL LAB SUMMARY</span><span>FINAL</span>
            </div>
            <div class="md-lab-rows">
              <div class="mlr"><span>Glucose</span><strong>91</strong>{lab_slider_svg(48, 20, 76, True)}</div>
              <div class="mlr"><span>Hemoglobin</span><strong>14.6</strong>{lab_slider_svg(62, 22, 82, True)}</div>
              <div class="mlr"><span>Vitamin D</span><strong>24</strong>{lab_slider_svg(16, 26, 82, False)}</div>
              <div class="mlr"><span>Potassium</span><strong>4.2</strong>{lab_slider_svg(54, 20, 80, True)}</div>
            </div>
            <div class="md-foot">Tabular HTML + inline SVG reference sliders</div>
          </div>

          <!-- 3. Studio Print Invoice -->
          <div class="mini-doc md-inv">
            <div class="md-bar" style="background:#2F5D8C; color:#FAF6EE;">
              <span>INVOICE #1042</span><span>PAID</span>
            </div>
            <div style="flex:1;"><table class="inv-tbl">
              <tr><td>80-lb Coated Proof (32pp)</td><td class="tr">$11.40</td></tr>
              <tr><td>Hardcover Casewrap</td><td class="tr">$6.85</td></tr>
              <tr><td>Shipping (Standard)</td><td class="tr">$4.99</td></tr>
              <tr class="inv-tot"><td><strong>Total Due</strong></td><td class="tr"><strong>$23.24</strong></td></tr>
            </table></div>
            <div class="md-foot">Aligned rules &amp; decimal columns via CSS</div>
          </div>

          <!-- 4. Baseball Pitching Scouting Card -->
          <div class="mini-doc md-mlb">
            <div class="md-bar" style="background:#B85233; color:#FAF6EE;">
              <span>PITCH MIX SCOUTING CARD</span><span>RHP</span>
            </div>
            <div class="md-mlb-body">
              <div class="mlb-stats">
                <div class="ms-row"><span class="ms-dot" style="background:#2F5D8C;"></span><div><strong>4-Seam</strong><em>95.4 mph &middot; 2,410 rpm</em></div></div>
                <div class="ms-row"><span class="ms-dot" style="background:#B85233;"></span><div><strong>Slider</strong><em>85.1 mph &middot; 2,580 rpm</em></div></div>
                <div class="ms-row"><span class="ms-dot" style="background:#4E7A65;"></span><div><strong>Changeup</strong><em>86.2 mph &middot; 1,740 rpm</em></div></div>
              </div>
              <div class="mlb-zone">{pitching_zone_svg()}</div>
            </div>
            <div class="md-foot">Strike-zone grid &amp; pitch dots in inline SVG</div>
          </div>
        </div>
        <div class="caption-strip">Same engine. Same layout boxes, fonts, and line drawings. Whether it&rsquo;s a boarding pass, a pitching card, or a bedtime book, the abstraction underneath is identical.</div>
      </div>
      {folio_pair(20, 21, "WEASYPRINT GALLERY")}
    </div>"""
    spreads.append(("sp10", sp10))

    return spreads
