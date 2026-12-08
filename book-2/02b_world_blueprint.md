# Book 2: *From Here* — True-3D Physical-World & Optical Blueprint (v4)

**World Complexity Tier:** Tier 1 (Single-Model True-3D Object-Permanent Physical & Optical World)  
**Verified By:** `book-2/house_3d.py` → `book-2/world_raytrace.png` + 8 exact pinhole 3D camera blueprints in `book-2/blueprints/` (`0` ray leaks, `0` X-ray cutaways, all hard 3D optical assertions passing).

---

## 1. Immutable Single-Model 3D Architectural Truth (`X=East, Y=North, Z=Up`)

Every interior and exterior spread in Book 2 is rendered from **ONE single immutable 3D house** with **ZERO X-ray dollhouse cutaways** and **ZERO teleporting walls, doors, windows, or cats**:

1. **Main Cottage (`X ∈ [0, 16]`, `Y ∈ [0, 14]`, `Z ∈ [0, 8.0]` ft):**
   - 1-story smooth warm archival cream stucco cottage (`#FAF6EE`), topped by ONE pitched matte dark slate-blue hip roof (`ridge Z = 12.2 ft`) with ONE signature small terracotta brick chimney on the left roof slope (`X ∈ [3.0, 4.3]`).
   - Divided indoors along `X = 8.0 ft` by a central interior partition wall with a **wide open walk-through central archway (`Y ∈ [3.2, 10.6]`, `Z ∈ [0.25, 6.6]` ft)** so Pip (Room A) and Kit (Room B) stand facing each other across continuous open floor (`Sp3, 5, 6, 7, 8, 9`) AND Room B looks cleanly through that archway into rainy Room A (`Sp10`).
2. **Continuous L-Wrap Covered Dry Flagstone Porch:**
   - **Front Porch (`X ∈ [10.4, 22.5]`, `Y ∈ [-4.5, 0.0]` ft)** wrapping seamlessly into the **East Patio (`X ∈ [16.0, 22.5]`, `Y ∈ [0.0, 14.0]` ft)** at `Z = 0.25 ft` (`"dry stone"` pale fitted flagstones).
   - Sheltered by ONE continuous flat dark slate-blue porch roof (`Z = 6.95..7.45 ft`) tucked honestly **6.5" BELOW** the main cottage hip eave (`Z = 8.0 ft`) for realistic rainwater drainage, supported by two slim dark-wood corner posts, creating a razor-crisp vertical West drip line at `X = 10.2 ft`.
3. **L-Shaped Warm Vertical-Cedar Privacy Fence:**
   - Encloses BOTH the East edge (`X ∈ [22.1, 22.5]`, `Y ∈ [0.0, 14.0]`) and North back edge (`X ∈ [16.0, 22.5]`, `Y ∈ [13.6, 14.0]`) of the East patio (`#DDD3C2` warm vertical wood boards). Kills any "cutaway vs. open wall" confusion and guarantees `0%` rain or sky leak through `Window B` even at close-up (`d = 1.25 ft`, `±50.2°` FOV, `+0.88 ft` solid cedar margin!).
4. **ONE Shared Child-Height Window Elevation Everywhere (`Z ∈ [1.75, 5.8]` ft):**
   - **Room A (Wet Corner Pair):** `Window A-West` (`X = 0`, `Y ∈ [5.6, 8.6]`, seen inside on `Sp3–9` and outside on the West corner of `Sp15`) + `Window A-South` (`Y = 0`, `X ∈ [2.6, 5.6]`, seen outside on `Cover` & `Sp11–15`, AND glimpsed rainy through the open partition archway on `Sp10`!).
   - **Room B (Dry Patio):** `Window B` (`X = 16`, `Y ∈ [8.2, 11.2]`, seen inside on `Sp1`, `Sp3–9`, and angled far-left on `Sp10`, and outside under the porch roof on `Cover` & `Sp11–14`).
5. **180° Carpenter-Accurate Permanent Front Door (`Y = 0`, `X ∈ [11.6, 14.4]`, `Z ∈ [0.25, 6.8]` ft):**
   - Always 100% solid **flush smooth** light-tan wood (`#C9AD8D`, ZERO glass, ZERO barn planks), sheltered under the dry front porch:
     - **`Cover` (outside, closed):** Round dark doorknob on LEFT stile.
     - **`Sp10` (inside Room B facing South, closed):** 3 dark hinges on LEFT jamb, round dark doorknob on RIGHT stile — flanked by dry `WinB` on far left and open partition doorway showing rainy `WinA-South` on far right!
     - **`Sp11–14` (outside facing North, OPEN inward):** 3 dark hinges on RIGHT jamb, round dark doorknob on LEFT edge, opening into cozy dark interior shadow!
6. **Permanent Unmoved Charcoal Cat (`(18.6, 8.6, 0.25)`):**
   - Stays on the exact same dry East patio flagstone spot across `Cover`, `Sp1`, `Sp3–9`, and `Sp11–14` (living poses: calm upright, paw-licking, startled rearing on `Sp7`, low cautious crouch on `Sp8`, deadpan staring on `Sp9`, alert on `Sp11–12`, curled sleeping on `Sp13`, alertly watching Pip on `Sp14`). Honestly off-screen right on pan-left `Sp15` (returns in the minimalist Page 32 colophon mark).
7. **Verified Spread 14 True-3D Balloon Occlusion (`Sp14 → Sp15`):**
   - On `Sp14`, Pip stands out on the sunlit open West lawn (`(-2.6, -5.5, 0)`) pointing up-right at `balloon_cut.png`, while Kit stands sheltered under the front porch roof (`(15.6, -1.4, 0.25)`) craning steeply straight up (`"Where?! I just see the roof!"`). Both `house_3d.py` (3D ray-slab intersection: `+0.96 ft / +6.1°` blocked!) and `build_book.py` (2D pixel-exact compile-time assertion: `+0.99"` above Kit's eave cutoff ray!) enforce strict optical accuracy.
   - On `Sp15`, the camera pans cleanly LEFT into `76%` sunlit golden meadow & open sky, keeping ONLY the West/South-West cottage corner (`WinA-West`, `WinA-South`, hip roof, terracotta chimney) on the far-right `24%` with ZERO teleported cat.

---

## 2. Verbatim Material & Surface Lock Table
- **Cottage Walls:** Smooth warm archival cream (`#FAF6EE`, zero lap siding).
- **Main Hip Roof & Lower Flat L-Porch Roof:** Matte dark slate blue (`#4E6881`), with ONE small terracotta chimney (`#B85233`) on the left slope.
- **L-Shaped Privacy Fence (East & North Patio Edges):** Warm vertical cedar boards (`#DDD3C2`).
- **Front Door:** Solid flush smooth light-tan wood (`#C9AD8D`, charcoal hinges & round knob).
- **Porch & Patio Floor:** Pale warm-grey fitted flagstones (`#EAE3D5` — spoken noun: **`"dry stone"`**).
- **Lawn:** Wet sage-green grass (`#7A947E` — spoken noun: **`"wet grass"`**).
- **Rain Direction:** Constant gentle top-right-to-bottom-left (`/`) diagonal across every rainy spread (`Cover`, `Sp3–5`, `Sp7–12`, tapering far-left on `Sp13`, stopped on `Sp14–15`); ZERO rain inside the dry covered porch.
- **Striped Hot-Air Balloon:** Hand-inked `balloon_cut.png` composited strictly by `build_book.py` (ZERO baked-in raster balloons on `Sp14`/`Sp15`).
