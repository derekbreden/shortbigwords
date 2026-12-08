# Book 2: *From Here* — Visual Continuity & Object-Permanence Audit (v4)

**Edition:** Book 2 v4 — True-3D Object-Permanent Single-Model Rebuild  
**3D Architectural Source of Truth:** `book-2/house_3d.py` → `book-2/world_raytrace.png` & `book-2/blueprints/bp_*.jpg`  
**Preflight Status:** `PASS` (`craft-press preflight --spec lulu-8.5x8.5-cw-32 --check-raster` on both `Lulu_Interior.pdf` [32 pp., 0 blank, 10/10 embedded fonts, 0 unbled rims] and `Cover.pdf` [19"×10.25" hardcover casewrap, 200 PPI, 5/5 embedded fonts, 0 unbled rims]).

---

## 1. Structural Upgrade: v3.1 → v4 True-3D Object Permanence

Every interior and exterior spread is now generated from **one immutable 3D cottage** (`book-2/house_3d.py`) with **zero X-ray dollhouse cutaways** and **zero teleporting doors, walls, windows, or cats**:

- **Unambiguous Inside vs. Outside:** `Sp3–10` are 100% honest enclosed warm cream interiors; `Cover` and `Sp11–15` are 100% solid exterior walls.
- **Unambiguous Covered Porch & Privacy Fence:** One smooth cream cottage (`X ∈ [0, 16]`, `Y ∈ [0, 14]`, hip dark slate-blue roof, single terracotta chimney on the left slope) wraps into one continuous L-shaped covered dry flagstone porch (`Front` + `East`) whose flat dark slate-blue roof tucks honestly 6.5" below the main hip eave, enclosed on the East & North patio edges by an L-shaped warm vertical-cedar privacy fence (`0%` rain/sky leak through `Window B` at ±50.2° FOV).
- **180° Carpenter-Accurate Permanent Front Door:**
  - `Cover`: Closed flush light-tan door under front porch, round knob on LEFT.
  - `Sp10` (inside Room B facing South): Flanked by double-hung cream-framed dry `Window B` on the far left (header cleanly below door header) and the open central partition doorway on the far right revealing rainy `Window A-South`; closed flush light-tan door centered with **3 dark hinges LEFT & round knob RIGHT**.
  - `Sp11–14` (outside facing North): Exact same solid flush light-tan door standing **OPEN inward** with **3 dark hinges RIGHT & round knob LEFT**.
- **Permanent Unmoved Charcoal Cat:** Remains on the exact same dry East patio flagstone spot across `Cover`, `Sp1`, `Sp3–9`, and `Sp11–14` through 14 distinct expressive beats (including paw-licking `Sp4`, startled arched back `Sp7`, cautious crouch `Sp8`, deadpan stare `Sp9`, alert watch `Sp11–12`, curled sleeping `Sp13`, and curious watch `Sp14`), and stays honestly off-screen right on pure pan-left `Sp15`.
- **Verified Hard 3D & 2D Optics:**
  - `Sp02`: Single shared tall wooden table blocks Pip's view of the ball and Kit's view of the cup.
  - `Sp03–09`: Wide open walk-through central archway with grounded rear dividing pier cleanly behind Pip & Kit's standing and `Sp07` foreground sprint paths.
  - `Sp12`: Pip stays dry on the front porch flagstones while reaching cleanly left *across* the vertical drip line falling off the front-left porch corner.
  - `Sp14 → Sp15`: Hard compile-time `[OPTICS PASS]` verifies `balloon_cut.png` sits strictly left of the porch roof eave (`7.04" < 8.74"`) and `+0.99"` above Kit's roof-eave cutoff ray (`+0.96 ft / +6.1°` blocked in 3D ray-slab intersection), then drifts up-left along Pip's pointing ray on pan-left `Sp15`.

---

## 2. Independent Verification Gates Passed

1. **3-Specialist 3D Architecture Exploration & Bake-Off:** Evaluated 3 candidate architectures in 3D and locked the single smooth cream cottage + continuous L-wrap dry porch + L-shaped vertical-cedar privacy fence.
2. **Blank-Slate 3D Blueprint Veto Gate:** Passed all 8 pinhole 3D camera blueprints (`LOCK 3D MODEL FOR V4 ILLUSTRATION`, 0 remaining adjustments).
3. **Blank-Slate Cross-Spread Plate Audit (Step 7):** Caught and drove locked-tripod rebuilds of `Sp12` & `Sp13` (plus `Sp14` 3-hinge alignment), returning **`PASS PLATE AUDIT`** across all 19 plates (0 blocking defects).
4. **Final Blank-Slate Post-Build Veto Panel (Step 9):** Two independent judges inspected all 20 compiled renders (`casewrap-1.jpg` + `spread-01..19.jpg`):
   - **Final Veto Judge A (Homeowner, Carpenter & Object-Permanence Skeptic):** Caught cover right-margin clearance, `Sp10` left `WinB` casing/header height, and `Sp07`/`Sp06` pier walk-through clearance; after surgical fixes and re-inspection, returned **`APPROVE FOR DEREK READ-ALOUD`** (**0 blocking defects**).
   - **Final Veto Judge B (Bedtime Picture-Book Critic):** Verified Book 1 aesthetic bar, canonical seated white bell-tunics & thin black stick legs (`Sp02`, `Sp13`), 14-beat cat arc, core-word highlighting strictly on `Sp13` & Back Cover, rhythmic Back Cover line break, and centered `Sp07` SFX, returning **`APPROVE FOR DEREK READ-ALOUD`** (**0 blocking defects**).

---

## 3. Final Pre-Print Polish & Release Gate
- Applied final human read-aloud catches and micro-craft sweep fixes: updated Page 2 dedication to *"For Great Grandpa Gary — who enjoys the rain."* and edition line to `First Private Edition`, moved seated legs strictly beneath white bell-tunic hems across all seated spreads (`p03`, `Sp02`, `Sp13`), shortened Pip's pointing arm on `Sp12` (standing right beside the timber post), straightened the upper-left West wall corner on `Sp15`, closed the bottom ink line of the center pier on `Sp06`, and raised `Sp11–13` bottom framing (`center 62%`) for generous print-trim clearance below the drip splash and porch slab.
