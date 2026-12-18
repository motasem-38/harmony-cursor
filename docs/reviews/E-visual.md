# E — independent rendered visual review

Reviewed 2026-11-21. **Overall: FAIL — Help requires correction before visual sign-off.**

- **FAIL / high:** E1, Help's question dot touches the widened pointer outline instead of remaining detached.
- **FAIL / medium:** E2, Help's white-only question mark loses its identifying detail on light surfaces.
- **PASS:** the other 17 reference states have no major visible identity/geometry defect in the reviewed output. All three animation previews pass the frame-artwork review.
- **NOT TESTED:** physical clicks, hardware cursor planes, target-OS installation/display/playback, and visual decoding of CUR/ANI/Xcursor/cape payloads.

This is an independent comparison of the actual original board and rendered pixels, not an endorsement of the renderer, another reviewer's conclusions, or silhouette IoU/SSIM scores. Artwork and implementation were not edited.

## Evidence and method

Primary reference, opened directly:

`reference/harmony-board.png (not redistributed)` (1672×941).

Project-relative evidence:

- `previews/overview/Harmony-Cursor-Preview.png`
- `previews/comparison/reference-vs-output.png` — viewed; numerical scores ignored for approval. Its reference crops and full output canvases do not have identical visible-icon scale, so apparent size differences there are not by themselves defects.
- `previews/actual-size/16-56-{dark,light,checker}.png`
- `previews/actual-size/{64,72,96,128,256}-checker.png`
- `build/png/{link,grabbing,grab}/{16,32,48,256}/00.png` — all 12 files opened individually as well as independently composited together.
- `build/png/{help,wait,background}/{16,32,48,256}/00.png` — independently composited on dark, light and checker backgrounds.
- `previews/animated/{background,busy,progress}.{png,gif}` — all 20 decoded frames of each file viewed, 120 frames total.

Temporary independent evidence is under `/tmp/opencode/E-visual/`: `geometry-{1,2,3}.png`, `hands-native-and-4x.png`, `{help,wait,background}-details.png`, `native-small-{dark,light,checker}-{1,2,3}.png`, and `{background,busy,progress}-{png,gif}-frames.png`. Reproduction helper: `/tmp/opencode/E-review-visual.py`, using Pillow only. Temporary files are supplementary, not the sole evidence for a finding.

The long native-small sheets are 1170×2098 and were also read as three **unresized** crops each to avoid the image reader's whole-sheet downscaling. Nearest-neighbor 4× views diagnose pixel joins; native pixels, not enlarged smooth interpolation, determine small-size readability. Original/output tight-crop pairs use uniform scaling only to compare geometry, not to establish runtime size.

## Findings

### E1 — FAIL / high: Help dot is attached to the pointer nose

**Evidence:** `source/svg/help.svg:4-6`; `build/png/help/{24,32,48,56,64,72,96,128,256}/00.png`; overview Help; original Help crop `(480,341)–(602,452)`.

- Original: the dot occupies approximately `(569,386)–(577,393)` and has a plainly visible navy gap from the pointer's upper/right rim. At a simple bright-white threshold, the nearest dot/body pixel centers are `(570,392)` and `(563,398)`, 9.22 source pixels apart. The hook, dot and pointer rim are three distinct bright components.
- Output: circle center `(78,37)`, radius `3.2`, beside the pointer's cubic `M69 37 C77.64 41 77.64 49 69 52` with stroke width `4.8`. Contact is near viewBox `(75.6,39.0)`, or raw 256-pixel artwork around **`(193–196,98–101)`**. In the overview, inspect approximately **`(528–533,501–505)`**.
- The dot reads as a bead attached to the nose in the enlarged artwork and as part of its outline at small sizes. This is a genuine change in the reference's separated detail, not just a low similarity score.
- Supporting geometry: minimum dot-center/curve-centerline distance is approximately `5.489` units; the combined circle radius and half-stroke are `3.2 + 2.4 = 5.6`. Thus there is approximately **0.111 units of overlap**, not positive clearance. A bright-white, alpha≥128, 8-connected component check on the 24–256 PNGs finds the dot connected to the pointer rim; the hook remains separate. That check supports the observed join, rather than replacing visual judgment.

**Reproduce:** open the original crop and `build/png/help/256/00.png` side by side on navy; inspect the coordinates above, then `help/16/00.png`, `help/32/00.png` and `help/48/00.png` at 1:1 and nearest-neighbor zoom. In the native-small sheets, Help is the second role row, centered around y=183; 32px is centered at x=672 and 56px at x=1072.

**Recommendation:** reposition/redraw the question badge outward as a unit, keeping the pointer nose and its width intact. A roughly **+7 viewBox-unit horizontal shift** of hook and dot is a reasonable first trial, not a pre-approved fix. Verify an actual background gap, preferably at least one clearly separating pixel at 16–24, and check both hook-to-dot separation and canvas fit. Simply moving it upward risks clipping: the current hook already uses the top pixel row at 16–24. Rebuild all Help-derived images, native exports and previews and obtain a new visual review.

### E2 — FAIL / medium: Help's identifying question mark disappears on light surfaces

**Evidence:** `previews/actual-size/16-56-light.png`, Help row, particularly 16–32px; `build/png/help/256/00.png` composited onto the supplied light color; `source/svg/help.svg:5-6`. Independent detail sheet: `/tmp/opencode/E-visual/help-details.png`, middle row.

The pointer remains a strong black wedge while the question hook/dot have only warm-white pixels and transparent surroundings. At 16–24, Help is effectively indistinguishable from Pointer on the light sheet; at 32–56 the hook is faint. Even at 256 it has little contrast. Outline `#FBFAF7` versus the preview's light background `(248,246,240)` is approximately **1.035:1** before antialiasing. This is not a claim that the original navy-only board showed a black badge border; it is a separate runtime-readability finding.

**Reproduce:** view the supplied light sheet without whole-sheet resizing, or alpha-composite `build/png/help/{16,32,48,256}/00.png` onto `(248,246,240)`; compare with Pointer at the same nominal sizes.

**Recommendation:** preserve the white question's shape but test a thin near-black backing/outer edge around both hook and dot. This would be a deliberate readability adjustment, so re-review the dark version for fidelity and the small versions for separation. If the design must remain white-only, explicitly limit Help readability claims to dark surfaces rather than claiming all-background approval. E1 remains a required fix in either case.

## Every reference state

Coordinates below are inspection crops in the original board, not hotspot locations. PASS means no **major** visible defect in the reviewed appearance; it is not pixel-exact source recovery or a target-OS usability certification.

| State | Result / severity | Original inspection crop | Rendered assessment |
|---|---|---|---|
| Pointer | PASS / none | `(190,356)–(283,452)` | Tilted back, convex top-left, rounded right nose and lower elbow retain identity. Current slightly fuller flat outline/body are acceptable; no sharp nose or broken rim. |
| Help | FAIL / high + medium | `(480,341)–(602,452)` | Pointer identity survives, but detached question dot does not; white badge has the light-background limitation above. |
| Text | PASS / none | `(803,350)–(868,453)` | Continuous outlined, black-filled I-beam; rounded cap ends and balanced stem. Fine black interior is subpixel at the smallest size. |
| Precision | PASS / none | `(1080,348)–(1182,455)` | Continuous symmetric cross with rounded tips; no central hole. At 16–20 the outlined interior is not fully resolved, especially over checker. |
| Unavailable | PASS / none | `(1380,350)–(1485,452)` | Circular dark disk, coherent light rim and strong NW–SE slash; remains identifiable on light and dark. |
| Background | PASS / none | `(185,534)–(313,645)` | Smaller pointer and separate lower-right ring retain the reference arrangement. Current ring placement is close enough, with no overlap or detached/wandering pointer across animation frames. Very tight right-side padding at small sizes is a fit limit, not evidence of gross clipping. |
| Busy | PASS / none | `(485,529)–(600,643)` | Ten rounded spokes, three cyan/seven gray at frame 0; empty center, useful radial spacing and consistent spoke weight. |
| Progress | PASS / none | `(779,530)–(894,644)` | Circular gray ring with cyan sector starting at top and running clockwise; no seam hole, oval distortion or swollen junction. Flat color loses the source's faint shading, intentionally. |
| Wait | PASS / none | `(1085,530)–(1181,643)` | Current curved-sided hourglass and rounded caps retain identity. Two cyan sand islands remain detached across the neck, with a dark gap and no invented stream. Lower apex is somewhat more geometric, not a major mismatch. At 16 the large-scale shape is readable but the internal outline is not fully resolved. |
| Move | PASS / none | `(1370,523)–(1501,648)` | Four balanced heads and consistent outlined shafts; light center junction, not a black diamond. At 16 the junction/head detail compresses into a small cluster. |
| Vertical | PASS / none | `(209,717)–(270,834)` | Rounded opposing arrowheads, narrow vertical stem and reference-like aspect. No broken head/shaft join. |
| Horizontal | PASS / none | `(478,740)–(608,809)` | Wider, low opposing arrows retain the reference's distinct proportions; not an incorrectly tall rotation of Vertical. |
| NW–SE | PASS / none | `(782,721)–(889,828)` | Correct diagonal, two heads, continuous band and rounded corners. Native 16–20 inevitably reduces the outlined diagonal detail. |
| NE–SW | PASS / none | `(1080,720)–(1187,826)` | Correct opposite diagonal; comparable thickness/fit to NW–SE and no missing notch. |
| Scroll | PASS / none | `(1399,722)–(1476,828)` | Two separate dark/light triangles with a visible gap, balanced tips and no connecting stem. |
| Link | PASS / none | `(700,25)–(890,241)` | Tall left-leaning index, descending three short lobes, left thumb notch and rounded uncuffed palm. Continuous outline and rounded fingertip. Three gray, rounded marks correctly placed; outer marks lean inward. |
| Grabbing | PASS / none | `(1005,75)–(1178,241)` | Four compact curled lobes, tucked left thumb and continuous lower palm. No stray cuff or disjoint digit. Three gray marks retain the same visual family and baseline as the extended hands. |
| Grab | PASS / none | `(1280,28)–(1470,241)` | Four extended fingers with middle highest and pinky shortest, pronounced left thumb notch and continuous palm. Gray marks and rounded tips are consistent with Link. |

### Hand-family and stroke consistency

At 256, all three hands have continuous rim geometry through the fingertips, valleys, thumb and palm; no open contour, square fingertip or accidental white spur was found. Their gray marks are dark enough not to compete with the rim and have rounded ends. Link and Grab share palm-mark placement; Grabbing's marks are correspondingly shifted into its shorter palm. Runtime Grabbing is appropriately shorter while its palm baseline remains close to the other two.

At 32 and 48, all three silhouettes are distinct and the three palm marks can be read separately. At 16, the silhouette distinction remains, but the small knuckles and **three separate gray marks are not reliably countable at native size**. Do not describe the 16px hand details as fully preserved. Small-size rim correction is useful and did not introduce an observed gross seam in the hand contour.

Utilities have a stronger normalized outline than hands, consistent with the source board's enlarged hand presentation. After tight-crop uniform fitting, no major unintentional stroke-weight mismatch was found; cap, arrow and hand roundness belong to the same visual family.

## Animations — PASS / frame artwork, NOT TESTED / live playback

All six preview files decode as **128×128, 20 frames, 50ms/frame, infinite loop**. Every decoded APNG and GIF frame was inspected, including the frame 19→0 wrap as consecutive artwork.

| State | Result | Observed frame behavior |
|---|---|---|
| Background | PASS / none | Pointer remains stationary; lower-right ring has fixed center, thickness and extent; activity sector rotates clockwise. No trails, positional jitter, blank frame or visible pointer/ring collision. |
| Busy | PASS / none | Rounded 10-spoke group rotates regularly, with three cyan spokes maintained. Alternate angular positions are expected from the 18° steps, not a missing-spoke defect. No collapsing center or clipped spoke. |
| Progress | PASS / none | Ring remains circular and centered; cyan sector rotates clockwise with stable length and weight. No discontinuity in the gray remainder or missing/duplicated sector. |

GIF is an **opaque navy-background preview**, not a transparent cursor deliverable; this is visible in the decoded frames and is not an alpha bug in the APNG. Palette quantization/edge antialiasing differs slightly from APNG but produces no major visible defect in the reviewed dark composite. The still reference does not establish animation direction, cadence or historical authenticity.

## Readability and fit: 16–256 scope

| Sizes | Viewed coverage | Scope/result |
|---|---|---|
| 16, 20, 24 | All 26 roles on native dark/light/checker sheets; additional 16px raw hands and Help/Wait/Background | Core silhouettes generally recognizable, but not full-detail approval. Help fails as above; fine hand marks, cross interiors, small arrow notches and supplemental badge internals have substantial pixel-budget limits. |
| 28, 32, 36, 40, 48, 56 | All 26 roles on native dark/light/checker sheets; raw 32/48 hands and sampled detail composites | Stronger role separation and coherent contours. Help dot join persists; Help light badge remains weak. No other major visible defect found. |
| 64, 72, 96, 128 | All 26 roles on native checker sheets; 128 animation frames on navy | Shapes/details are clear enough for this artwork review, except Help findings. **Not all roles were independently viewed on solid dark and light at every one of these sizes.** |
| 256 | All 26 roles on checker; raw 256 hands on navy; independent Help/Wait/Background composites on all three backgrounds | Large-scale contour/identity review passes except Help. Other roles' 256px solid-light/solid-dark individual panels were not all reviewed. |

The eight supplemental roles were inspected for family consistency and rendering/fit on these sheets, **not** claimed to match unseen reference artwork. Their tiny 16–20 badges are less reliably distinguishable than at 32+. No evidence supports an all-role/all-background/all-size physical readability guarantee.

A supplementary read-only scan opened all **1,162** build PNGs (26 roles × 14 sizes, plus the additional animation frames), confirmed expected canvas dimensions and nonempty strong-alpha bounds. Help touches the top pixel row at 16–24; Background touches the right pixel column in several small sizes. Border contact alone does not prove vector clipping, and no gross flat-cut contour was visually confirmed. This scan is not a substitute for examining every animation frame at every native size.

## Scope limits and release recommendation

**Reject unconditional visual sign-off until E1 is corrected.** Treat E2 as a separate medium-priority readability correction or explicitly documented surface limitation. The remaining reference-state artwork and the reviewed animation frames do not need speculative redesign based on their similarity scores.

**NOT TESTED:** hardware rendering; physical click accuracy; hotspot feel; Windows/macOS/X11/Wayland installation and actual runtime selection/scaling; target-OS animation smoothness; browser/OS live APNG/GIF playback; every native animation frame's visual appearance at sizes other than the 128px preview; independent visual round-trip of final CUR/ANI/Xcursor/cape data. Generated format availability and semantic OS mapping are not validated by this visual report.

Reviewed snapshot identifiers:

- `source/svg/help.svg`: SHA-256 `4cdec5c6df603d90dc7a118e0a968ce4cd1ded3c7c0c94076cab73328f710514`
- `source/svg/wait.svg`: SHA-256 `95a5358e8f0b1a8e8ba3850f228c5b2744bebaca96f9d7562d48abb1d7c389d1`
- `build/png/help/256/00.png`: SHA-256 `a89bf39b90dcafeb1ae0eb9e6b9d09d9ea4e7dc676ab7c033b2aa21f506463b7`
- `previews/overview/Harmony-Cursor-Preview.png`: SHA-256 `e21285676e2328a36d3f648317e3660cc9161153d82a46521fba9e3cc1343371`

No artwork/code changes were made. Target-OS and hardware checks were deliberately left unclaimed; those remain release risks even after the Help artwork is corrected.
