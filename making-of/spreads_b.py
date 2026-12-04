#!/usr/bin/env python3
"""
Spreads 11–19 (pp. 22–39), Page 40 Colophon, and Back Cover
for "Short Big Words: How It Was Made".
"""
from book_helpers import (
    asset_uri,
    code_panel,
    corner_ticks_svg,
    docs_asset_uri,
    folio_pair,
    mini_cloud_svg,
    page_header,
    pitch_tunnel_svg,
    prepress_blueprint_svg,
    qa_loop_svg,
    studio_emblem_svg,
)


def build_spreads_part2() -> list[tuple[str, str]]:
    spreads: list[tuple[str, str]] = []

    # ==========================================================================
    # SPREAD 11 (pp. 22–23): Pillow & Poppler Gallery (L) · SVG Math & Type Microscope (R)
    # ==========================================================================
    svg_snippet = [
        '<span class="kw">&lt;path</span> <span class="fn">d</span>=<span class="st">"M 68,150 C 34,152 16,126 26,96 ..."</span>',
        '      <span class="fn">fill</span>=<span class="st">"rgba(232,240,246,0.94)"</span>',
        '      <span class="fn">stroke</span>=<span class="st">"#2F5D8C"</span> <span class="fn">stroke-width</span>=<span class="st">"2.8"</span>',
        '      <span class="fn">stroke-dasharray</span>=<span class="st">"8 5.5"</span><span class="kw">/&gt;</span>',
    ]
    sp11 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("ABSTRACTION IN ACTION · PART 2", "What else Pillow &amp; Poppler build every day", compact=True)}
        <div class="pp-grid">
          <div class="pp-card pp-og">
            <img class="pp-og-img" src="{docs_asset_uri('og-card.jpg')}" alt="Code-drawn Open Graph link preview card"/>
            <div class="pp-txt"><strong>1. Code-Drawn Link Preview Card (Pillow)</strong><p>Our real preview card when you text the link&mdash;painted row-by-row with a dusk gradient, blurred firefly glow, shadow &amp; TrueType text.</p></div>
          </div>
          <div class="pp-card">
            <div class="pp-mini-vis mv-webp">
              <div class="mv-box">2 PDFs<br/><em>15.5 MB</em></div>
              <span class="mv-arr">&rarr;</span>
              <div class="mv-box mv-ok">72 WebP<br/><em>1.9 MB</em></div>
            </div>
            <div class="pp-txt"><strong>2. Fast Online Galleries (Pillow)</strong><p>Turns our 2 master PDFs into 72 compact web images (<code>WebP</code>) using sharp high-detail shrinking&mdash;the same code powering online stores.</p></div>
          </div>
          <div class="pp-card">
            <div class="pp-mini-vis mv-pop">
              <div class="mv-sheet">PDF</div>
              <span class="mv-arr">&rarr;</span>
              <div class="mv-sheet mv-png">PNG<br/><em>eyes</em></div>
            </div>
            <div class="pp-txt"><strong>3. Document Previews &amp; Eyes (Poppler)</strong><p>Powers Linux PDF viewers and document search&mdash;turning PDFs into PNGs so multimodal AI (models that see pictures) can proof pages.</p></div>
          </div>
          <div class="pp-card">
            <div class="pp-mini-vis mv-sheet-grid">
              <span></span><span></span><span></span><span></span>
              <span></span><span></span><span></span><span></span>
            </div>
            <div class="pp-txt"><strong>4. Photo Contact Sheets (Pillow)</strong><p>Tiles dozens of frames onto one sheet so photographers, labs, and print editors can inspect consistency side by side.</p></div>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("CURVES & LETTERS", "Four lines of curve math &amp; the single-story &lsquo;a&rsquo;", compact=True)}
        <div class="svg-demo-card">
          <div class="sdc-top">
            <div class="sdc-code">{code_panel(svg_snippet, title="Thought cloud vector path", font_pt=7.7, line_height=1.42, extra_cls="cp-tight")}</div>
            <div class="sdc-vis">
              {mini_cloud_svg(152, 106, "#2F5D8C", "#E8F0F6")}
              <div class="sdc-lbl">Smooth math curves (like Illustrator) &mdash; crisp at 1,000% zoom.</div>
            </div>
          </div>
        </div>

        <div class="type-scope-card">
          <div class="ts-eyebrow">EARLY-READER TYPOGRAPHY MICROSCOPE</div>
          <div class="ts-cols">
            <div class="ts-col">
              <div class="ts-label">LITERATA <span>(Titles &middot; classic book serif)</span></div>
              <div class="ts-glyphs tg-lit">a g I l</div>
              <p>Double-story <strong>a</strong> and looped <strong>g</strong> look handsome on covers, but look unfamiliar to a 3-year-old learning to write letters.</p>
            </div>
            <div class="ts-col ts-col-hi">
              <div class="ts-label">ANDIKA <span>(Dialogue &middot; SIL early-reader sans)</span></div>
              <div class="ts-glyphs tg-and">a g I l</div>
              <p>Single-story <strong>a</strong> and <strong>g</strong> match hand-printed letters, with a barred <strong>I</strong> and curved <strong>l</strong> that never get confused.</p>
            </div>
          </div>
        </div>
      </div>
      {folio_pair(22, 23, "LIBRARIES & TYPE")}
    </div>"""
    spreads.append(("sp11", sp11))

    # ==========================================================================
    # SPREAD 12 (pp. 24–25) — FULL-SPREAD TWILIGHT BLUEPRINT: One Canvas, Three PDFs
    # ==========================================================================
    scissor_code = [
        '<span class="cm"># 1. Write Spread 3 ONCE in master 17.25" x 8.75" coordinates</span>',
        'spread_03 = Canvas(art=<span class="st">"sp03_dark.jpg"</span>, overlays=[',
        '    thought_cloud(<span class="st">"pip"</span>, x_in=<span class="nu">1.15</span>, y_in=<span class="nu">0.65</span>, icon=<span class="st">"sunset.png"</span>),',
        '    speech_bubble(<span class="st">"It\'s getting dark."</span>, <span class="st">"pip"</span>, x_in=<span class="nu">4.45</span>, y_in=<span class="nu">2.75</span>),',
        '    thought_cloud(<span class="st">"kit"</span>, x_in=<span class="nu">11.20</span>, y_in=<span class="nu">0.85</span>, icon=<span class="st">"house.png"</span>),',
        '])',
        '',
        '<span class="cm"># 2. CSS virtual scissors (overflow: hidden viewports)</span>',
        '<span class="kw">.trim-shift-spread</span> { left: <span class="nu">-0.125in</span>; top: <span class="nu">-0.125in</span>; }',
        '<span class="kw">.clip-left</span>         { left:  <span class="nu">0.000in</span>; width: <span class="nu">17.25in</span>; }',
        '<span class="kw">.clip-right</span>        { left: <span class="nu">-8.500in</span>; width: <span class="nu">17.25in</span>; }',
        '',
        '<span class="cm"># 3. Compile all THREE synced PDFs from one script</span>',
        '<span class="fn">build_reader_pdf</span>(spreads)  <span class="cm"># 19 views: 8.5" covers + 17" spreads</span>',
        '<span class="fn">build_lulu_pdf</span>(spreads)    <span class="cm"># 32 pages @ 8.75"x8.75" full bleed</span>',
        '<span class="fn">build_cover_pdf</span>()          <span class="cm"># 2 plates @ 8.75"x8.75" (Front/Back)</span>',
    ]
    sp12 = f"""
    <div class="spread-canvas blueprint-spread">
      <div class="page-box verso">
        {page_header("PREPRESS ENGINEERING", "One master canvas, two pairs of scissors", dark=True, compact=True)}
        <p class="prose prose-sm prose-dark"><strong>Bleed</strong> is an extra eighth-inch (<code>0.125&quot;</code>) of art beyond the cut line so a printer&rsquo;s blade never leaves a sliver of white edge; the <strong>gutter</strong> is the center fold tucked into the binding. Building Book 1 once on a master canvas lets CSS crop both screen spreads and Lulu print pages with zero drift.</p>
        <div class="bp-svg-wrap">{prepress_blueprint_svg()}</div>
      </div>

      <div class="page-box recto">
        {page_header("SINGLE-SOURCE EXPORT", "Actual CSS scissors in build_book.py", dark=True, compact=True)}
        {code_panel(scissor_code, title="book-1/build_book.py (simplified)", badge="3 SYNCED PDFS", font_pt=8.0, line_height=1.42, extra_cls="cp-on-dark")}
        <div class="bp-outputs">
          <div class="bpo-card"><strong>Reader Spreads</strong><span>19 views &middot; 17&times;8.5&quot; trimmed &middot; screen reading</span></div>
          <div class="bpo-card"><strong>Lulu Interior</strong><span>32 single pages &middot; 8.75&times;8.75&quot; full bleed</span></div>
          <div class="bpo-card"><strong>Cover Plates</strong><span>2 plates &middot; 8.75&times;8.75&quot; for Cover Template</span></div>
        </div>
        <div class="bp-foot-note">Fix one comma in <code>build_spreads()</code> and re-run Python: screen PDF, print hardcover PDF, and web assets stay 100% in lockstep.</div>
      </div>
      {folio_pair(24, 25, "PREPRESS BLUEPRINT", dark=True)}
    </div>"""
    spreads.append(("sp12", sp12))

    # ==========================================================================
    # SPREAD 13 (pp. 26–27): Closing the Loop (L) & Real Catch #1: Vanished Cloud (R)
    # ==========================================================================
    cloud_diff = [
        '<span class="cm"># .cloud-svg is position: absolute inside its wrapper box</span>',
        '<span class="df-rm">- &lt;svg class="cloud-svg" width="100%" height="100%" ...&gt;</span>',
        '<span class="df-ad">+ px_w = int(round(w_in * 96))   # 96 pixels per inch</span>',
        '<span class="df-ad">+ px_h = int(round(h_in * 96))</span>',
        '<span class="df-ad">+ &lt;svg class="cloud-svg" width="{px_w}" height="{px_h}"&gt;</span>',
    ]
    sp13 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("PART 5 · REAL BUGS CAUGHT", "Giving the builder eyes", compact=True)}
        <p class="prose prose-sm">Writing <code>left: 4.45in; top: 2.75in</code> in Python without viewing the rendered page is like developing film in a darkroom and mailing the prints without turning the lights on. Early text-only AI workflows failed at design because they compiled blind.</p>
        <p class="prose prose-sm">Because Gemini 4 Neon is <strong>multimodal</strong> (it can inspect images, not just text), we closed the loop: every compile was immediately rasterized into PNGs by Poppler so the model could open each page, spot glitches, edit coordinates, and re-check.</p>
        <div class="qa-svg-wrap">{qa_loop_svg()}</div>
      </div>

      <div class="page-box recto">
        {page_header("REAL CATCH #1 · CAUGHT BY AI VISUAL PROOFING", "The case of the vanished thought cloud", compact=True)}
        <div class="vanished-wrap">
          <div class="vanished-img-box">
            <img src="{asset_uri('outtake_sp06_cloud_crop.jpg')}" alt="First draft Spread 6 showing vanished thought cloud"/>
            <svg class="vanished-ring" width="120" height="120" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="46" fill="none" stroke="#B85233" stroke-width="3.2" stroke-dasharray="7 5"/>
            </svg>
            <div class="vanished-tag">CLOUD GONE!</div>
          </div>
          <div class="vanished-explain">
            <p><strong>What happened:</strong> Web browsers stretch an absolutely positioned <code>&lt;svg width=&quot;100%&quot;&gt;</code> to fit its box. WeasyPrint collapsed <code>.cloud-svg</code> to <strong>0&times;0 pixels</strong> (while in-flow SVGs like the loop arrow still rendered!), leaving a bare floating <strong>?</strong> above tiny dots.</p>
            <p style="margin-top:6pt;"><strong>Why eyes mattered:</strong> Zero error messages were thrown. Only opening the rendered PNG caught it immediately.</p>
          </div>
        </div>
        {code_panel(cloud_diff, title="book-1/build_book.py (3-line fix)", badge="DIFF", font_pt=8.0, line_height=1.42)}
      </div>
      {folio_pair(26, 27, "VISUAL PROOFING")}
    </div>"""
    spreads.append(("sp13", sp13))

    # ==========================================================================
    # SPREAD 14 (pp. 28–29) — HORIZONTAL SPLIT PANORAMIC EXHIBIT: Human Catches
    # ==========================================================================
    sp14 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <!-- TOP LEFT: Catches 1 & 2 -->
      <div class="page-box verso">
        {page_header("HUMAN IN THE LOOP", "Three subtle catches only the author spotted", compact=True)}
        <div class="human-top-cards">
          <div class="hc-mini">
            <div class="hc-head"><span class="hc-num">1</span><strong>&ldquo;Why?&rdquo; &rarr; &ldquo;Why clarify?&rdquo;</strong> <em>(Spread 5)</em></div>
            <p>Tightened Pip&rsquo;s echo right after Kit&rsquo;s <em>&ldquo;To clarify,&rdquo;</em> lifting <em>clarify</em> cleanly to 5&times; across Book 1.</p>
          </div>
          <div class="hc-mini">
            <div class="hc-head"><span class="hc-num">2</span><strong>The Spoken-Emphasis Trap</strong> <em>(Spread 6)</em></div>
            <div class="prosody-pills">
              <span class="pp-bad">&ldquo;What do I <strong>intend</strong>?&rdquo; ✗</span>
              <span class="pp-arr">&rarr;</span>
              <span class="pp-ok">&ldquo;What <em>do</em> I intend?&rdquo; ✓</span>
            </div>
            <p>Auto-bolding vocabulary made parents stress the repeated word. Stripped dialogue bolding, added true italic vocal stress, and reserved bold highlights strictly for Spread 13 &amp; Back Cover.</p>
          </div>
        </div>

        <!-- BOTTOM LEFT: HUGE REAL BEFORE SPREAD 6 -->
        <div class="exhibit-frame ef-bad">
          <div class="ef-bar ef-bar-bad">BEFORE (DRAFT 1) &middot; Horizontal row trap fuses both blue bubbles across the spine</div>
          <div class="ef-img-wrap">
            <img src="{asset_uri('outtake_sp06_draft1.jpg')}" alt="Draft 1 Spread 6 before staircase fix"/>
            <svg class="ef-overlay" width="676" height="338" viewBox="0 0 676 338">
              <!-- Dashed horizontal red eye-skip arrow from blue 1 to blue 3 -->
              <path d="M 304,54 L 366,54" stroke="#C93B2B" stroke-width="4" stroke-dasharray="7 5" fill="none"/>
              <polygon points="364,46 382,54 364,62" fill="#C93B2B"/>
              <rect x="258" y="4" width="160" height="21" rx="10.5" fill="#C93B2B"/>
              <text x="338" y="18" text-anchor="middle" font-family="Lexend, sans-serif" font-size="9.2" font-weight="700" fill="#FAF6EE">EYE SKIPS ACROSS ✗</text>
            </svg>
          </div>
        </div>
      </div>

      <!-- TOP RIGHT: Catch 3 -->
      <div class="page-box recto">
        {page_header("GESTALT READING ORDER", "Catch #3: The blue-to-blue eye skip", compact=True)}
        <div class="hc-mini hc-tall">
          <div class="hc-head"><span class="hc-num">3</span><strong>Horizontal Row Trap &rarr; Vertical Staircase</strong> <em>(Spreads 5 &amp; 6)</em></div>
          <p>After three AI critics and an AI visual check, Derek read Spreads 5 &amp; 6 aloud and spotted an immediate perceptual bug: because both blue bubbles sat at the same top height and both terracotta bubbles sat below them across a borderless spread, his eye read blue-to-blue straight across the center fold (<em>&ldquo;What don&rsquo;t you know? What do I intend?&rdquo;</em>) before ever reading Kit&rsquo;s reply.</p>
          <p style="margin-top:4pt;"><strong>Derek&rsquo;s fix:</strong> Drop the right page&rsquo;s first bubble strictly below the left page&rsquo;s reply so your eye cascades cleanly <strong>1 &rarr; 2 &rarr; 3 &rarr; 4</strong> like a waterfall.</p>
        </div>

        <!-- BOTTOM RIGHT: HUGE REAL AFTER SPREAD 6 -->
        <div class="exhibit-frame ef-ok">
          <div class="ef-bar ef-bar-ok">AFTER (FINAL) &middot; Restored cloud, italic &ldquo;do,&rdquo; unmistakable 1 &rarr; 2 &rarr; 3 &rarr; 4 staircase</div>
          <div class="ef-img-wrap">
            <img src="{asset_uri('final_sp06-08.png')}" alt="Final polished Spread 6 with vertical staircase"/>
            <svg class="ef-overlay" width="676" height="338" viewBox="0 0 676 338">
              <!-- Smooth green descending staircase arrows 1->2->3->4 -->
              <path d="M 326,90 L 358,112" stroke="#367A59" stroke-width="3.6" fill="none" stroke-linecap="round"/>
              <polygon points="352,118 369,119 360,104" fill="#367A59"/>
              <circle cx="152" cy="40" r="11" fill="#367A59"/><text x="152" y="44" text-anchor="middle" font-family="Lexend, sans-serif" font-size="10.5" font-weight="700" fill="#FAF6EE">1</text>
              <circle cx="176" cy="80" r="11" fill="#367A59"/><text x="176" y="84" text-anchor="middle" font-family="Lexend, sans-serif" font-size="10.5" font-weight="700" fill="#FAF6EE">2</text>
              <circle cx="346" cy="128" r="11" fill="#367A59"/><text x="346" y="132" text-anchor="middle" font-family="Lexend, sans-serif" font-size="10.5" font-weight="700" fill="#FAF6EE">3</text>
              <circle cx="346" cy="168" r="11" fill="#367A59"/><text x="346" y="172" text-anchor="middle" font-family="Lexend, sans-serif" font-size="10.5" font-weight="700" fill="#FAF6EE">4</text>
            </svg>
          </div>
        </div>
      </div>
      {folio_pair(28, 29, "HUMAN IN THE LOOP")}
    </div>"""
    spreads.append(("sp14", sp14))

    # ==========================================================================
    # SPREAD 15 (pp. 30–31): Full-Book Sweep (Spread 12 Cropped L · Ledger + Real Diff R)
    # ==========================================================================
    sp12_diff = [
        '<span class="cm"># Real Spread 12 (Fireflies) coordinate diff in book-1/build_book.py</span>',
        '<span class="df-rm">- speech_bubble("Good thing you didn\'t go inside.", "pip", 0.90, 2.50, ...)</span>',
        '<span class="df-rm">- speech_bubble("Good thing I didn\'t assume.", "kit", 12.60, 1.95, ...)</span>',
        '<span class="df-ad">+ speech_bubble("Good thing you didn\'t go inside.", "pip", 0.90, 1.98, ...)</span>',
        '<span class="df-ad">+ speech_bubble("Good thing I didn\'t assume.", "kit", 12.85, 3.22,</span>',
        '<span class="df-ad">+               max_w_in=2.55, night=True)  # drops strictly below Pip!</span>',
    ]
    sp15 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("SYSTEMIC POLISH", "One human catch becomes a book-wide sweep", compact=True)}
        <p class="prose prose-sm">Derek gave a seven-word instruction: <em>&ldquo;Adjust anywhere else you see.&rdquo;</em> Auditing all 15 story spreads (19 reader views) exposed five more spreads where right-hand replies quietly sat higher than left-hand lines.</p>
        <div class="sp12-stack">
          <div class="sp12-card">
            <div class="ef-bar ef-bar-bad">BEFORE (SPREAD 12) &middot; Kit&rsquo;s reply sat higher than Pip&rsquo;s + lonely orphan &ldquo;assume.&rdquo;</div>
            <div class="sp12-crop-wrap"><img class="sp12-crop-img" src="{asset_uri('outtake_sp12_draft1.jpg')}" alt="Spread 12 before polish"/></div>
          </div>
          <div class="sp12-card">
            <div class="ef-bar ef-bar-ok">AFTER (FINAL SPREAD 12) &middot; Pip tightened high; Kit dropped cleanly below with balanced wrap</div>
            <div class="sp12-crop-wrap"><img class="sp12-crop-img" src="{asset_uri('final_sp12-14.png')}" alt="Spread 12 after polish"/></div>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("WHAT CHANGED ACROSS BOOK 1", "10 spreads tuned in one 9-minute pass", compact=True)}
        <table class="audit-tbl">
          <tr><td class="at-sp">Sp. 1</td><td>Matched Dedication cream seamlessly to Title art edge across the fold.</td></tr>
          <tr><td class="at-sp">Sp. 4, 7, 8, 10</td><td>Aligned stacked beats and aimed bubble tails straight at faces instead of sky.</td></tr>
          <tr><td class="at-sp">Sp. 11</td><td>Fixed a 2-inch inverted height jump (<code>1.32&quot; &rarr; 2.68&quot; &rarr; 3.82&quot;</code>); cut orphan word.</td></tr>
          <tr><td class="at-sp">Sp. 12</td><td>Dropped Kit&rsquo;s reply below Pip&rsquo;s; balanced two-line wrap; removed dialogue bold.</td></tr>
          <tr><td class="at-sp">Sp. 13</td><td>Stepped the 15-word seed sentence smoothly downward with a bridge tail.</td></tr>
          <tr><td class="at-sp">Sp. 14&ndash;15</td><td>Single-line <em>&ldquo;Brrr... it&rsquo;s getting chilly,&rdquo;</em> brighter night clouds, stepped close.</td></tr>
        </table>
        {code_panel(sp12_diff, title="Real before/after edit (Spread 12)", badge="build_book.py", font_pt=7.7, line_height=1.38)}
        <div class="caption-strip">Because WeasyPrint calculates wrapped bubble heights at layout time, Python couldn&rsquo;t auto-assert this&mdash;every spread was verified by eye on rendered PNGs (strictly below on 4-bubble spreads; stepped downward everywhere else).</div>
      </div>
      {folio_pair(30, 31, "FULL-BOOK SWEEP")}
    </div>"""
    spreads.append(("sp15", sp15))

    # ==========================================================================
    # SPREAD 16 (pp. 32–33) — FLIPPED: Hero Site Screenshots (L) · Real reader.js + Notes (R)
    # ==========================================================================
    reader_js_code = [
        '<span class="cm">// Exact verified math from docs/reader.js (lines 176-186)</span>',
        '<span class="cm">// sIdx = 0-based stop (0=Cover, 1=Half-Title, 6=Spread 5)</span>',
        '<span class="kw">function</span> <span class="fn">spreadToPage</span>(sIdx) {',
        '  <span class="kw">if</span> (sIdx &lt;= <span class="nu">1</span>)  <span class="kw">return</span> sIdx;',
        '  <span class="kw">if</span> (sIdx &gt;= <span class="nu">17</span>) <span class="kw">return</span> sIdx + <span class="nu">15</span>; <span class="cm">// Colophon &amp; Back</span>',
        '  <span class="kw">return</span> (sIdx - <span class="nu">1</span>) * <span class="nu">2</span>;            <span class="cm">// sIdx 6 -&gt; Page 10</span>',
        '}',
        '<span class="kw">function</span> <span class="fn">pageToSpread</span>(pIdx) {',
        '  <span class="kw">if</span> (pIdx &lt;= <span class="nu">1</span>)  <span class="kw">return</span> pIdx;',
        '  <span class="kw">if</span> (pIdx &gt;= <span class="nu">32</span>) <span class="kw">return</span> pIdx - <span class="nu">15</span>;',
        '  <span class="kw">return</span> Math.floor(pIdx / <span class="nu">2</span>) + <span class="nu">1</span>;  <span class="cm">// pp. 10-11 -&gt; sIdx 6</span>',
        '}',
    ]
    sp16 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("PART 6 · PUBLISHING TO THE WEB", "From print PDFs to shortbigwords.com in 31 min", compact=True)}
        <div class="site-showcase">
          <div class="ss-desk">
            <div class="ss-chrome"><span></span><span></span><span></span><em>shortbigwords.com &middot; Desktop Spread Mode</em></div>
            <img src="{asset_uri('site_desk_reader.png')}" alt="Desktop spread reader on shortbigwords.com"/>
          </div>
          <div class="ss-mob">
            <div class="ss-phone-bezel">
              <img src="{asset_uri('site_mob_reader_clean.png')}" alt="Mobile single-page reader on shortbigwords.com"/>
            </div>
            <div class="ss-mob-cap">Phone: 34 solo pages</div>
          </div>
        </div>
        <div class="pipe-strip">
          <div class="ps-node"><strong>2 Master PDFs</strong><span>Print + Screen</span></div>
          <span class="ps-arr">&rarr;</span>
          <div class="ps-node"><strong>Poppler</strong><span>150 DPI PNGs</span></div>
          <span class="ps-arr">&rarr;</span>
          <div class="ps-node"><strong>Pillow Crop</strong><span>Trim 0.125&quot; bleed</span></div>
          <span class="ps-arr">&rarr;</span>
          <div class="ps-node ps-ok"><strong>72 WebP</strong><span>Just 1.9 MB total</span></div>
          <span class="ps-arr">&rarr;</span>
          <div class="ps-node ps-live"><strong>Live Site</strong><span>GitHub Pages</span></div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("ZERO-FRAMEWORK FRONTEND", "Keeping your place from desktop to phone", compact=True)}
        <p class="prose prose-sm">Once the print PDFs were locked, Derek bought <code>shortbigwords.com</code>. Rather than installing a sprawling JavaScript toolkit, <code>scripts/build_web_assets.py</code> (201 lines) renders both master PDFs into 72 compact web images (19 desktop spreads, 34 trimmed phone pages, 19 thumbnails) plus the link-preview card.</p>
        <p class="prose prose-sm">The site runs on plain HTML, CSS, and JavaScript&mdash;automatically picking Single-Page mode on phones and Spread mode on laptops while mapping your exact page spot between them:</p>
        {code_panel(reader_js_code, title="docs/reader.js (mode-switch math)", badge="VANILLA JS", font_pt=8.0, line_height=1.40)}
        <div class="launch-strip">
          <span>Public code on GitHub ✓</span>
          <span>Domain connected ✓</span>
          <span>HTTPS padlock active ✓</span>
          <span>Live &amp; fast ✓</span>
        </div>
      </div>
      {folio_pair(32, 33, "THE WEBSITE")}
    </div>"""
    spreads.append(("sp16", sp16))

    # ==========================================================================
    # SPREAD 17 (pp. 34–35): Making Invisible Craft Testable + Paired Ledger
    # ==========================================================================
    sp17 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("CRAFT & INSTRUMENTATION", "Making invisible mechanics testable", compact=True)}
        <p class="prose prose-sm">Modern baseball lived through this same debate over the last twenty years. First came <em>Moneyball</em>&mdash;replacing folklore with disciplined scouting data. Then came high-speed pitch cameras breaking an <strong>85-mph slider</strong> down into release height, spin axis, gyro versus active side-spin, and horizontal sweep.</p>
        <p class="prose prose-sm">Far from turning hitting and pitching into a sterile black box, instrumentation made invisible mechanics visible and testable: a pitcher can see why a slider backed up flat, shift one finger two millimeters across a seam, and measure the bite on the very next throw. Here, the honest difference is that in baseball the player still throws every pitch&mdash;whereas in Book 1 the AI acted like an entire front office <em>plus</em> execution crew, while the human owned the thesis, constraints, and final cut.</p>
        <div class="tunnel-svg-wrap">{pitch_tunnel_svg()}</div>
      </div>

      <div class="page-box recto">
        {page_header("HONEST ACCOUNTABILITY", "Who actually brought what", compact=True)}
        <div class="ledger-cols-head">
          <span class="lch-h">HUMAN SPINE (DEREK)</span>
          <span class="lch-m">MODEL EXECUTION (NEON + ART)</span>
        </div>
        <div class="paired-ledger">
          <div class="pl-row">
            <div class="pl-cell pl-h"><strong>The 15-word idea &amp; ethic</strong>22 months shaping non-presumptive <em>&ldquo;if&rdquo;</em> and warm, zero-malice curiosity.</div>
            <div class="pl-cell pl-m"><strong>10-discipline integration</strong>Connected child psych, word edges, prepress, and web code in one session.</div>
          </div>
          <div class="pl-row">
            <div class="pl-cell pl-h"><strong>Benchmark &amp; real reader</strong>Chase Roberts&rsquo;s zero-sidebar standard and 3-year-old Elliott on a couch.</div>
            <div class="pl-cell pl-m"><strong>Writer&rsquo;s room &amp; bake-off</strong>Spawned 13 isolated sub-chats; caught 11 logic and staging bugs early.</div>
          </div>
          <div class="pl-row">
            <div class="pl-cell pl-h"><strong>Studio directive</strong>Asked for research first, a repeatable process, and adversarial critics.</div>
            <div class="pl-cell pl-m"><strong>Toolchain &amp; 3,851 lines</strong>Picked WeasyPrint/Pillow/Poppler, wrote layout code, ran 31-min web launch.</div>
          </div>
          <div class="pl-row">
            <div class="pl-cell pl-h"><strong>Visual &amp; artistic taste</strong>Minimalist stick-figure restraint; approving or rejecting proofs.</div>
            <div class="pl-cell pl-m"><strong>24 plates &amp; visual QA</strong>Generated art against model sheet; caught vanished SVG cloud via PNGs.</div>
          </div>
          <div class="pl-row">
            <div class="pl-cell pl-h"><strong>Three surgical catches</strong><em>&ldquo;Why clarify?,&rdquo;</em> italic <em>do</em>, and the horizontal blue-to-blue eye-skip.</div>
            <div class="pl-cell pl-m"><strong>9-minute full-book sweep</strong>Applied the staircase rule consistently across 10 refined spreads.</div>
          </div>
        </div>
      </div>
      {folio_pair(34, 35, "CRAFT & LEDGER")}
    </div>"""
    spreads.append(("sp17", sp17))

    # ==========================================================================
    # SPREAD 18 (pp. 36–37): What Does "Understanding It" Mean? (L) · 5 Habits (R)
    # ==========================================================================
    sp18 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        {page_header("THE HONEST QUESTION", "What does &ldquo;understanding it&rdquo; actually mean?", compact=True)}
        <p class="prose prose-sm">Back on Page 2 we asked the blunt question: <em>do you really understand 3,851 lines of code you didn&rsquo;t type by hand?</em> Think of the difference between an <strong>architect</strong> and a <strong>bricklayer</strong>&mdash;here is the honest 3-zone map:</p>
        <div class="zone-stack">
          <div class="zone-card zc-1">
            <div class="zc-head"><span class="zc-badge b-blue">ZONE 1</span><strong>Authored &amp; Checked Word-for-Word</strong></div>
            <p>The 15-word spine, the exact meaning of every word, the zero-malice ethic, every spread read aloud, and the three final catches that shaped how the book feels in your hands.</p>
          </div>
          <div class="zone-card zc-2">
            <div class="zc-head"><span class="zc-badge b-sage">ZONE 2</span><strong>Understood at the Blueprint Level</strong></div>
            <p>Why raster art and vector text are split; how outside-in flood fill protects white interiors; how one master canvas clips into two PDFs; how the website tracks spreads to phone pages. Verified by reading outputs and code&mdash;without memorizing every CSS flag.</p>
          </div>
          <div class="zone-card zc-3">
            <div class="zc-head"><span class="zc-badge b-terra">ZONE 3</span><strong>The Honest Calendar &amp; Craft Boundary</strong></div>
            <p>Every code, prepress, and web step here is documented and learnable solo if you have a big enough calendar. Drawing 19 cohesive hand-inked plates is a real artistic craft that solo normally means years of practice or hiring an illustrator. The model bridged both gaps so one person could ship a complete book.</p>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("IF YOU EVER WANT TO TRY", "Five habits that actually made this work", compact=True)}
        <div class="habits-list">
          <div class="habit-item"><span class="hi-num">01</span><div><strong>Know what you care about before opening the chat.</strong><p>Bring a sharp idea, real taste, and a real person you&rsquo;re making it for. AI amplifies a clear spine and waters down a vague wish.</p></div></div>
          <div class="habit-item"><span class="hi-num">02</span><div><strong>Do the homework and lock constraints before drafting.</strong><p>Set trim sizes, palette, and definitions up front so the creative draft has real guardrails to push against.</p></div></div>
          <div class="habit-item"><span class="hi-num">03</span><div><strong>Hand drafts to blank-slate critics, not the author chat.</strong><p>Fresh sub-chats with separate jobs catch logical leaks and blind spots the original thread will politely gloss over.</p></div></div>
          <div class="habit-item"><span class="hi-num">04</span><div><strong>Split creative guesswork from exact math.</strong><p>Let image models paint expressive skies and characters; let deterministic code handle every letter, curve, and print margin.</p></div></div>
          <div class="habit-item"><span class="hi-num">05</span><div><strong>Close the loop with real eyes&mdash;including yours.</strong><p>Make the system render and inspect its own outputs, then always do the final read-through yourself as the actual audience.</p></div></div>
        </div>
      </div>
      {folio_pair(36, 37, "UNDERSTANDING IT")}
    </div>"""
    spreads.append(("sp18", sp18))

    # ==========================================================================
    # SPREAD 19 (pp. 38–39): Meta-Colophon (L) & Open Workshop + Closing Wave (R)
    # ==========================================================================
    repo_tree = [
        '<span class="kw">github.com/derekbreden/shortbigwords</span>',
        '├── <span class="fn">book-1/</span>',
        '│   ├── build_book.py         <span class="cm"># Book 1 master PDF builder</span>',
        '│   ├── fonts/                <span class="cm"># Andika, Literata, Lexend</span>',
        '│   └── illustrations/        <span class="cm"># Model sheet, 4 icons, 19 plates</span>',
        '├── <span class="fn">making-of/</span>',
        '│   ├── build_making_of.py    <span class="cm"># Builds THIS 40-page book</span>',
        '│   ├── fonts/                <span class="cm"># JetBrains Mono (code font)</span>',
        '│   └── assets/               <span class="cm"># Real outtakes &amp; studio art</span>',
        '├── <span class="fn">scripts/</span>',
        '│   └── build_web_assets.py   <span class="cm"># Web images &amp; link preview card</span>',
        '└── <span class="fn">docs/</span>                     <span class="cm"># shortbigwords.com (live site)</span>',
    ]
    sp19 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="page-box verso">
        <div class="measure-col">
          {page_header("META-COLOPHON", "This very page came out of the same machine", compact=True)}
          <p class="prose prose-sm">Look at the page in your hands (or on your screen). It wasn&rsquo;t laid out by hand in desktop publishing software either. <em>How It Was Made</em> was compiled by its own Python script into the exact same <code>8.5&quot; &times; 8.5&quot;</code> Lulu square twin footprint as Book 1.</p>
          <p class="prose prose-sm">Even its draft ran through its own three-critic room&mdash;<strong>three simulated adversarial subagent personas</strong> (a curious non-coder sister over holiday coffee, a technical <em>Moneyball</em>-minded brother-in-law checking the code against GitHub, and a visual book designer) before a single real family member opened it.</p>
        </div>
        <div class="bom-card">
          <div class="bom-head">BILL OF MATERIALS &middot; THIS COMPANION BOOK</div>
          <div class="bom-grid">
            <div><span>Trim &amp; Bleed</span><strong>8.5&quot;&times;8.5&quot; (8.75&quot; full bleed)</strong></div>
            <div><span>Length</span><strong>40 interior pages (19 spreads)</strong></div>
            <div><span>Lulu Stock</span><strong>80-lb Coated White &middot; Premium Color</strong></div>
            <div><span>Bindings</span><strong>Hardcover, Paperback, Coil or Saddle</strong></div>
            <div><span>Engines</span><strong>WeasyPrint 68.1 &middot; Pillow 12.1 &middot; Poppler 25.07</strong></div>
            <div><span>Free Fonts</span><strong>Andika, Literata, Lexend, JetBrains Mono (SIL OFL)</strong></div>
          </div>
        </div>
      </div>

      <div class="page-box recto">
        {page_header("THE OPEN WORKSHOP", "Everything is public and open to inspect", compact=True)}
        {code_panel(repo_tree, title="Public GitHub repository", badge="OPEN SOURCE", font_pt=7.8, line_height=1.36, extra_cls="cp-tight")}
        <div class="closing-art-wrap">
          <img class="closing-art-img" src="{asset_uri('making_closing_books_clean.jpg')}" alt="Pip and Kit waving beside both matched square books"/>
        </div>
        <div class="closing-credits">
          Read both Book 1 and <em>How It Was Made</em> free at <strong>shortbigwords.com</strong><br/>
          Inspired by Chase Roberts&rsquo;s <em>Computer Engineering for Babies</em> &middot; &copy; 2026 Derek Bredensteiner
        </div>
      </div>
      {folio_pair(38, 39, "OPEN WORKSHOP")}
    </div>"""
    spreads.append(("sp19", sp19))

    return spreads


def build_page_40_inner() -> str:
    """Page 40 (Verso): Quiet Companion Colophon."""
    return f"""
    <div class="single-canvas" style="background:#FAF6EE;">
      <div class="colophon-center">
        <div class="colophon-emblem">{studio_emblem_svg(60, dark=False)}</div>
        <div class="colophon-series">SHORT BIG WORDS &middot; BEHIND BOOK 1</div>
        <div class="colophon-sub">HOW IT WAS MADE &middot; FIRST EDITION &middot; 2026</div>
      </div>
    </div>"""


def build_back_cover_inner() -> str:
    """Back Cover (8.75"x8.75" full bleed): Matched indigo gradient, barcode safe bottom-right 2.5"x1.5"."""
    return f"""
    <div class="single-canvas back-cover-bg">
      <div class="ht-ticks">{corner_ticks_svg(708, 708, dark=True)}</div>
      <div class="back-cover-content">
        <div class="back-stats">
          <div>22 MONTHS OF THINKING &middot; 13 SUBAGENTS</div>
          <div>3,851 LINES OF CODE &middot; 100% OPEN TO INSPECT</div>
        </div>
        <div class="back-rule"></div>
        <p class="back-quote">
          Translators all the way down&mdash;from a <strong>15-word idea</strong> through a three-critic writer&rsquo;s room, free open-source typesetting engines, real bugs caught and fixed, and out to ink on paper.
        </p>
        <div class="back-emblem">{studio_emblem_svg(62, dark=True)}</div>
      </div>
      <!-- Positioned high & centered-left so bottom-right 2.5"x1.5" Lulu barcode corner stays 100% clear -->
      <div class="back-series-mark">COMPANION TO BOOK 1 &middot; SHORTBIGWORDS.COM</div>
    </div>"""
