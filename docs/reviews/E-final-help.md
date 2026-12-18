# E — final independent Help-only reinspection

Reviewed **2026-11-21** by **GPT-6.1 Sol**, provider `agentrouter`, model ID
`gpt-6.1-sol`, as declared by this fresh running harness.

## Outcome

**PASS — Help's previously reported nose/dot overlap and light-background
badge disappearance are corrected in the inspected current PNGs. No major or
medium Help pixel defect remains in this review.**

There is **one FAIL / low** fidelity detail: the new black backing connects the
question hook to its dot. The white glyph remains separated; the backing does
not connect the dot to the pointer. This is not a repeat of the original
high-severity failure and does not prevent recognizing the question mark.

This is **Help artwork approval within the coverage below**, not approval of
the other 17 states, native-format payloads, installation or physical usability.
The earlier child's image-request limit was not approval. Neither another
review's PASS count nor an IoU/SSIM score was used to decide this result.

## Evidence and method

- Original: `reference/harmony-board.png (not redistributed)`,
  confirmed **1672 × 941 RGB**. Independently inspected its Help crop
  `(480,341)–(602,452)` on the first combined sheet, at 2× nearest-neighbor.
- Current source: `source/svg/help.svg`; optical correction:
  `source/optical.json`; anchor declaration: `manifest.json`.
- Actual outputs: `build/png/help/{16,20,24,32,48,64,128,256}/00.png`.
  All eight were independently composited on navy `(22,24,40)`, light
  `(248,246,240)` and a 4-pixel checker alternating `(236,236,236)` and
  `(136,136,136)`.
- **Three image-tool reads total**, all combined sheets, no individual raw-PNG
  image-tool reads. Temporary evidence:
  - `/tmp/opencode/E-final-help/01-native-reference.png` — original crop and
    all eight sizes at **1:1**, 1120 × 1210.
  - `/tmp/opencode/E-final-help/02-small-8x.png` — 16/20/24/32 at **8×**,
    1040 × 961.
  - `/tmp/opencode/E-final-help/03-large-zoom.png` — 48/64 at **4×** and
    128/256 at **2×**, 1740 × 1451.
- Zoom composites use nearest-neighbor, not smoothed interpolation. Full
  output canvases were retained. Reference crops entered QA only.
- Read `docs/reviews/E-visual.md` for the prior findings, then examined the
  current pixels independently. That report's old snapshot is not this one.
- A read-only render of the current SVG plus target-size optical correction
  reproduced **every byte of RGBA pixel data** in all eight inspected PNGs.
  Thus these sheets are not stale renders of the previous Help source.
- Geometry, alpha bounds and component checks below support the observed
  appearance; none substitutes for visual inspection. Pixel facts and full
  PNG hashes are in `/tmp/opencode/E-final-help/pixel-facts.json`.

Coordinates below are **zero-based raw PNG pixels** or explicitly identified
100-unit SVG coordinates. Original-image crop right/bottom bounds are exclusive.

## Results

| Check | Result / severity | Evidence and assessment |
|---|---|---|
| Pointer contour retained | PASS / none | `help.svg:4` retains the rounded right-facing contour and applies only `translate(0 14)`. The original crop and current large pixels preserve tilted back, convex upper-left, round nose and lower inward elbow. The changed relative badge spacing is intentional, not pixel-exact board recovery. |
| E1: pointer nose versus dot | PASS / none | The **whole badge**, white and black backing, is visibly detached from the pointer at all eight sizes on all three backgrounds. There is no bead attached to the nose. See the quantified gap below. |
| E2: identifying question on light | PASS / small-size detail limit | Light composites now show a dark-edged question hook and dot rather than an absent white-only badge. Navy and checker composites also retain the question identity. At 16–24 the keyline is gray from pixel averaging and the tiny dot is not a fully resolved circle; this is not full-detail or all-surface readability certification. |
| Functional keyline documented | PASS / none | `design-specification.md:64–70` explicitly identifies the black edge as an all-background readability adjustment absent from the navy-only reference, and documents the half-pixel minimum. The original white hook path and white dot remain unchanged inside their translated group. |
| Full-canvas fit | PASS / tight small-size margin | No visibly flat-cut hook, nose or lower lobe was found at native size or zoom. Actual corrected vector bounds remain inside the canvas. The 16–24 right margin is subpixel, so border contact is a real padding limit; see below. |
| Nose hotspot and cell quantization | PASS / geometry and inspected PNG ink only | Source and manifest agree on `(77,58)`. Floor-scaled anchors sit on the visible nose rim at all eight sizes, not on the badge. Exact cells/alpha are listed below. Physical targeting remains NOT TESTED. |
| Hook/dot black backing separation | **FAIL / low** | The black hook cap and dot backing touch around SVG `(83,38.3–39.25)`, visibly forming a narrow neck on light/checker at large sizes. The white hook and dot are separate. This remaining detail is described below rather than concealed by the overall PASS. |

### E1 closure — actual background gap at the nose

Current dot center is SVG **`(83,43)`**, from the declared badge translation
`(5,6)`. The pointer moved down 14 units; its nose anchor moved correspondingly
from `(77,44)` to **`(77,58)`**.

The nearest pointer centerline to the dot center is approximately
`(72.918,53.583)`, distance **14.617 units**. At 32+ the combined dot backing
radius and pointer half-stroke are `4.7 + 2.4 = 7.1`, leaving approximately
**7.517 units of actual outer-edge clearance**, or **19.24 pixels at 256**.
Including both small-size optical corrections, clearance remains approximately
**0.90 / 1.30 / 1.66 pixels at 16 / 20 / 24**, respectively.

This agrees with the visible separating background on the sheets. Supporting
alpha≥128, 8-connected inspection finds the pointer and complete badge in
**different components at every inspected size**. At 16 the nearest strong
pixel centers are pointer `(10,7)` and badge `(12,6)`; at 256 they are pointer
`(189,131)` and badge `(203,117)`. Component thresholds alone did not decide PASS.

### Low-severity remaining detail — backing joins hook and dot

`help.svg:6–9` keeps white hook endpoint `(83,35)` and dot center `(83,43)`,
8 units apart after translation. White half-stroke/radius total
`2.75 + 3.2 = 5.95`, so the white shapes retain **2.05 units of clearance**
(5.25 pixels at 256).

The black half-stroke/radius total `4.25 + 4.7 = 8.95`, producing **0.95 units
of overlap** (2.43 pixels at 256). The actual PNG has opaque near-black bridge
pixels at **`(212,98)`, `(212,99)` and `(212,100)`**. This is visible as a short
black neck between the white hook and white dot in the light/checker 256 panel.
Small-size optical widening makes the backing attachment stronger, not weaker.

Consequently the original's fully detached hook/dot/pointer arrangement is not
strictly preserved in the *opaque backing*. The dot stays visibly distinct as
a white disk, the question is recognizable, and the whole badge remains
detached from the pointer. **Low severity; no mandatory Help rejection for this
backing-only detail.** Do not describe all three opaque components as detached.

### Canvas fit and hotspot evidence

The hook's translated centerline has maximum x≈93.320. Including the corrected
black cap, its right-hand vector margin is only **0.129 / 0.286 / 0.443 px** at
16/20/24. It is positive, but not a full pixel of padding. Rightmost-column
maximum alpha is **220 / 187 / 148**, respectively. At 16 the top row also has
an antialiased fringe (maximum alpha 59). These are tight antialiased edges,
not proof of a clipped vector contour; the native and zoomed curved ends were
checked. At 256, the nonzero-alpha bounds are `(26,14)–(252,234)` and the
alpha≥128 bounds are `(28,17)–(250,231)`, leaving clear canvas margins.

The hotspot is inside the rounded nose's light stroke, whose centerline near
the tip is approximately `(75.48,58.75)`. Scaling uses the containing cell:
`(floor(77 × size/100), floor(58 × size/100))`, not blind half-up rounding.

| Native size | Hotspot cell `(x,y)` | Actual alpha /255 | PNG SHA-256 prefix |
|---:|---|---:|---|
| 16 | `(12,9)` | 124 | `76e6669adf43` |
| 20 | `(15,11)` | 142 | `7998caef2c5e` |
| 24 | `(18,13)` | 146 | `a05afc1c9c0d` |
| 32 | `(24,18)` | 220 | `70e5300b48fd` |
| 48 | `(36,27)` | 255 | `9fdafefbaf98` |
| 64 | `(49,37)` | 204 | `9493271ab54f` |
| 128 | `(98,74)` | 255 | `da1a6ca4d960` |
| 256 | `(197,148)` | 253 | `dcaf4110113d` |

All eight contain visible nose ink, exceed the declared 32/255 tip-alpha floor,
and have containing-cell-center errors ≤0.5 px per axis. This does not test
whether a person experiences accurate clicking after compositor scaling.

## Snapshot identifiers

- `source/svg/help.svg` SHA-256:
  `75a46e080fe59a9965d5eb3bd616cf9e414776ec7d6d26b73f5748d8b04c877d`
- `build/png/help/256/00.png` SHA-256:
  `dcaf4110113de80186d0a03626f9b720f46a74bf981bf4d6f886311b897b9ce2`
- Original reference SHA-256:
  `8105614b3042d5751214d67db4565eb6776c9ad1788233ee38d9953955a49943`

## Remaining limits and release implication

**NOT TESTED:** the other reference/supplemental roles in this fresh session;
Help's 28/36/40/56/72/96 PNGs; other checker phases, pure-white/pure-black or
arbitrary photographic surfaces; monitor/DPI perception; OS/compositor scaling;
native CUR/ANI/Xcursor/cape visual round-trip; target-OS installation/selection;
hardware cursor planes; physical click feel and accuracy.

The parent supplied **37 automated tests PASS across native formats**. That
suite was **not independently rerun here**, and its reported result was not
used as visual approval. The current-source/current-PNG equality and pixel
assertions above were independently checked without writing build artifacts.

**Do not reject Help for the old E1/E2 defects: they are corrected in this
snapshot.** Retain the low-severity backing attachment and small-size padding/
detail limits above. No unconditional release or target-OS certification follows
from this Help-only PASS.

Only `docs/reviews/E-final-help.md` was added to the project. No agents were
spawned, no implementation/tests were edited, and no OS/theme installation ran.
