# Agent A — independent Harmony Cursor reference review

## Outcome and model disclosure

**Reference examination completed; finished cursor fidelity is NOT TESTED.** All 18 reference roles are identifiable. The highest-priority constraints are the compact right-facing pointer, outlined black-interior utility shapes, three gray palm marks, and the cyan hourglass.

- Actual reviewer model: **GPT-6.1 Sol**, provider `agentrouter`, model ID `gpt-6.1-sol`, as declared by this running harness. This is not a V4/V4.1 Flash review.
- Earlier routing attempts, as reported in task messages: initial AgentRouter route failed; the attempted DeepSeek V4.1 Flash Free route failed on quota. These are unsuccessful model attempts, not successful independent reviews or artwork test failures.
- Primary evidence: `reference/harmony-board.png (not redistributed)`, directly opened and sampled with Python/Pillow. Confirmed **1672 × 941, RGB**.
- Secondary evidence: the 18 first-draft files in `source/svg/`, read directly. No other reviewer's findings were used. No source file was edited.

## PASS / FAIL / NOT TESTED scope

| Status | Check | Evidence / limitation |
|---|---|---|
| PASS | Primary reference is readable and has the stated dimensions | Pillow dimension assertion and direct image inspection. |
| PASS | Reference contains 18 distinguishable labeled states | Three hands, five first-row utilities, five activity/move states, five resize/scroll states. |
| PASS | Palette and role bounds sampled from actual screenshot pixels | Coordinates, extraction rule, and crops below. This is not recovery of original vector colors. |
| PASS | 18 SVG drafts exist and parse as XML | Count assertion and `xml.etree.ElementTree.parse` on each file. XML validity alone does not prove SVG rendering or cursor correctness. |
| PASS | Drafts preserve basic role families at source level | Sideways pointer paths, black-fill/light-outline utility paths, ten busy spokes, two cyan sand shapes, and three palm marks are present. |
| FAIL | Exact sampled palette equivalence in drafts | Cyan `#21CAFA` and palm gray `#4C5154` differ from the measured screenshot cores; details below. This is a numerical fidelity failure, not necessarily an unacceptable perceptual result. |
| FAIL | Move-center source geometry agrees with reference | Reference center reads as a small white X/junction; draft explicitly adds a black-centered outlined diamond. No rendered comparison was performed. |
| NOT TESTED | Rendered 18-state draft fidelity / small-size readability | Draft SVGs were not rendered or compared by pixel diff in this review. |
| NOT TESTED | Cursor export, aliases, installation, real applications, hotspot behavior | No cursor binaries, desktop interaction, or platform integration tested. |
| NOT TESTED | Animation direction, timing, frame count, seam continuity | The reference is a single still image. Draft metadata is not proof of playback. |

## Coordinate and measurement method

All rectangles use Pillow's **`(left, top, right, bottom)` with right/bottom exclusive**, in the original 1672 × 941 image. The crop boxes are deliberate inspection regions excluding labels. The tighter boxes are computed inside those regions using `L = 0.2126R + 0.7152G + 0.0722B > 70`, or cyan selection `B > 110 && B > R + 50 && G > R + 20`. They include bright outline/color, not the complete faint shadow. Threshold changes move some boundaries about 1–2 px; these are reproducible screenshot measurements, not exact vector extents.

Outline widths below refer to the bright band rather than shadow/antialiasing. Straight scanlines used `L > 150`; examples: pointer left edge at `y=405`, `x=204..210` = 7 px; text stem at `y=400`, `x=827..831` = 5 px; precision left cap at `y=400`, `x=1088..1092` = 5 px; vertical stem at `y=780`, `x=228..233` = 6 px; horizontal upper stem at `x=541`, `y=765..770` = 6 px; wait upper cap at `x=1128`, `y=542..546` = 5 px; link right palm edge at `y=170`, `x=871..878` = 8 px. Diagonal and curved widths are visual/perpendicular estimates, not exact scanline tests. Percentage is width / **longest visible dimension**, not SVG canvas size.

## Per-role bounds, proportions, and hotspot recommendations

Hotspots are **recommendations in reference-image coordinates**, not extracted metadata. Center roles should remain centered after normalization; click roles require a deliberate tip decision. Do not use these coordinates directly in an exported cursor without subtracting its origin and applying its actual scale.

| Role | Inspection crop | Measured visible bbox | W × H; W/H | Bright outline or colored band | Recommended hotspot |
|---|---|---|---|---|---|
| Link | `(700,25,895,245)` | `(710,37,881,237)` | 171 × 200; 0.855 | ~7–9 px; 3.5–4.5% | Index fingertip near `(759,41)`; roughly 29% across, 2% down bbox. |
| Grabbing | `(1005,75,1180,245)` | `(1016,88,1169,237)` | 153 × 149; 1.027 | ~7–9 px; 4.6–5.9% | Center near `(1092,162)`. |
| Grab | `(1280,25,1475,245)` | `(1288,36,1463,237)` | 175 × 201; 0.871 | ~7–9 px; 3.5–4.5% | Center near `(1375,136)`; keep same exported anchor as Grabbing. |
| Pointer | `(185,355,290,455)` | `(198,367,276,444)` | 78 × 77; 1.013 | ~7 px; 9.0% | If the visible pointing tip is the anchor: near `(274,407)`, ~97% across / 52% down. See ambiguity below. |
| Help | `(480,340,605,455)` | `(493,349,589,445)` | 96 × 96; 1.000 | Pointer ~7 px; 7.3% of composite, ~9% of pointer alone | Right-facing pointer tip near `(568,407)`; do not anchor on `?`. |
| Text | `(795,350,875,455)` | `(811,360,860,444)` | 49 × 84; 0.583 | ~5 px; 6.0% | I-beam center `(835,402)`. |
| Precision | `(1075,350,1185,455)` | `(1087,359,1175,446)` | 88 × 87; 1.011 | ~5 px; 5.7% | Cross intersection `(1131,402)`. |
| Unavailable | `(1380,350,1485,455)` | `(1391,360,1475,443)` | 84 × 83; 1.012 | Ring ~7–8 px; 8.3–9.5% | Circle center `(1433,401)`. |
| Background | `(185,530,310,645)` | `(194,544,303,639)` | 109 × 95; 1.147 | Pointer ~7 px; 6.4% of composite. Ring ~6 px, ~13% of its ~46 px diameter | Pointer tip near `(268,582)`, not activity ring; preserve Pointer's anchor after normalization. |
| Busy | `(480,525,600,645)` | `(495,538,590,637)` | 95 × 99; 0.960 | No white outline. Colored spoke thickness ~9–10 px; ~9–10% | Spinner center `(542,587)`. |
| Progress | `(780,530,890,645)` | `(788,543,882,635)` | 94 × 92; 1.022 | No white outline. Ring band ~12 px; 12.8% | Ring center `(835,589)`. |
| Wait | `(1080,530,1180,645)` | `(1094,541,1170,634)` | 76 × 93; 0.817 | Caps ~5–7 px; 5.4–7.5%; waist scanline broader due to slope | Waist/center `(1132,588)`. |
| Move | `(1370,525,1500,645)` | `(1379,536,1490,639)` | 111 × 103; 1.078 | ~5–6 px; 4.5–5.4% | Central white junction `(1434,587)`. |
| Vertical | `(205,715,275,835)` | `(216,726,262,825)` | 46 × 99; 0.465 | ~6 px; 6.1% | Shaft midpoint `(239,775)`. |
| Horizontal | `(475,740,610,810)` | `(484,753,598,799)` | 114 × 46; 2.478 | ~6 px; 5.3% | Shaft midpoint `(541,776)`. |
| NW–SE | `(780,720,890,830)` | `(791,731,879,818)` | 88 × 87; 1.011 | ~5–6 px perpendicular, ~7–9 px on horizontal cuts; 5.7–6.8% | Shaft midpoint `(835,774)`. |
| NE–SW | `(1080,720,1190,825)` | `(1089,730,1177,815)` | 88 × 85; 1.035 | ~5–6 px perpendicular; 5.7–6.8% | Shaft midpoint `(1133,773)`. |
| Scroll | `(1400,720,1470,830)` | `(1412,730,1460,820)` | 48 × 90; 0.533 | ~5–6 px perpendicular; 5.6–6.7% | Mid-gap `(1436,775)`. |

The three hands are presented about twice the height of the small utility icons on this board. That is presentation scale, not proof that installed hand cursors should be twice as large. Preserve their internal proportions first. Likewise the reference vertical and horizontal resize silhouettes are **not exact equal-size 90° rotations**: their long dimensions are 99 vs 114 px, at the same ~46 px short dimension.

## Actual sampled palette

These are exact individual screenshot pixels, followed by more stable core-region means. The PNG has shading, antialiasing, and likely processed edges, so no single sampled value establishes the original author's design token.

| Element | Exact coordinate | Screenshot RGB / hex |
|---|---|---|
| Pointer light edge | `(207,405)` | `(239,239,239)` / `#EFEFEF` |
| Text light edge | `(829,400)` | `(251,250,247)` / `#FBFAF7` |
| Pointer black interior | `(240,410)` | `(1,1,0)` / `#010100` |
| Link center palm mark | `(816,170)` | `(90,93,101)` / `#5A5D65` |
| Progress gray band | `(795,588)` | `(126,137,158)` / `#7E899E` |
| Wait upper sand | `(1130,575)` | `(45,200,254)` / `#2DC8FE` |
| Progress cyan band | `(876,588)` | `(52,195,248)` / `#34C3F8` |
| Busy top cyan spoke | `(541,551)` | `(58,191,247)` / `#3ABFF7` |
| Board background | `(500,480)` | `(22,24,40)` / `#161828` |

| Core region, right/bottom exclusive | Mean RGB / hex | Interpretation |
|---|---|---|
| Link mark `(813,160,819,185)` | `(90,93,100)` / `#5A5D64` | Palm marks are dark, cool gray, not the pale spinner gray. |
| Upper sand `(1125,568,1138,580)` | `(46,200,253)` / `#2EC8FD` | Strong cyan; useful closest flat-color starting point. |
| Progress left band `(791,579,800,598)` | `(126,138,158)` / `#7E8A9E` | Activity gray is substantially lighter and bluer than palm gray. |
| Pointer edge `(204,402,209,408)` | `(241,240,238)` / `#F1F0EE` | Edge average includes shading; brightest white samples elsewhere reach `#FFFFFF`. |

**Recommended minimal palette:** near-black `#020303` or `#000000`; light warm white roughly `#F7F7F0`–`#FFFFFF`; palm gray near `#5A5D64`; activity gray near `#7E8A9E`; cyan near `#2EC8FD`. Keep the navy board/decorative blue outside exported cursor artwork. Do not flatten both gray families into one token.

Draft observations: black `#020303` is consistent with the near-black reference. Activity gray `#7D8A9E` is close to the measured core. Palm gray `#4C5154` is darker and notably less blue than `#5A5D64`. Draft cyan `#21CAFA` is `(33,202,250)` versus upper-sand mean `(46,200,253)`; it is greener/more saturated in channel balance. Draft white `#F4F4EB` is plausible warm white but cannot be certified as the original color. Soft dark edge/shadow and slight internal highlights are visible in the reference; their exact opacity/blur cannot be recovered from this flattened image.

## Distinctive geometry that must survive reconstruction

### Pointer family

- A **compact sideways/right-facing rounded triangular pointer**, approximately square in its own visible bounds. It is not a conventional macOS/Windows arrow pointing northwest, and has no long narrow diagonal stem or rectangular tail.
- Near-vertical left side tilts slightly right toward the bottom. The top-left corner and lower-left lobe are broadly rounded. The right nose is rounded around `y=407`; a lower inward elbow returns toward the lower-left lobe.
- Help repeats that silhouette with a separate solid light `?` above-right and a separate round dot. The question-mark hook occupies approximately `(559,349,590,382)`; dot is lower, around `y=390`.
- Background repeats the pointer with a separate lower-right activity ring. Ring bounds are approximately `(257,594,303,639)`; it is ~46 × 45 px, ~59% of the pointer's ~77 px dimension. Cyan dominates; the short gray sector lies at roughly 3–4:30 o'clock. Ring center shows board/background, not black fill.

### Outlined utilities and resize shapes

- Text is a single outlined I silhouette with capsule-like top/bottom bars, a black inner stem, and ~49:84 overall width:height. It is not a plain solid-white line glyph.
- Precision is a continuous four-arm cross with rounded outer caps and a black interior channel, surrounded by a light ~5 px band. Not four detached strokes, a bullseye, or a thin unoutlined crosshair.
- Unavailable is a black disk with a light ring and NW-to-SE light slash. The slash is visually as strong as the ring.
- Resize arrows have **black interiors inside light rounded outlines**; “hollow” here means outlined black-interior appearance, not proof of transparent fill. Both opposing heads are broad triangular forms with short shoulders and a narrow connecting shaft. The diagonals are approximately 45°, with rounded tips.
- Move consists of four outlined black-interior arrow arms meeting at a small light X/junction. Enlarging the reference center reveals no intentional black diamond hole. The draft's added diamond should not be assumed faithful.
- Scroll consists of two separate outlined black-interior triangles, up and down, no connecting shaft. Upper component approximately `y=730..769`, lower `y=781..819`; dark/background gap ~11–12 px, ~12–13% of total height. Each triangle is ~48 px wide.

### Hands and gray details

- Black palm with a continuous warm-white outer contour, rounded fingertips, a left projecting thumb, and a broad rounded bottom without an extended wrist/cuff. Do not replace with generic glove/emoji hand anatomy.
- Link: one long index finger, leaning slightly left as it rises; three shorter rounded knuckle/finger humps descending toward the right; thumb makes a clear inward notch against the index/palm side. Overall 171:200.
- Grab: four extended fingers; middle finger highest, index and ring lower, pinky shortest at right. Thumb projects left and up. Overall 175:201.
- Grabbing: squat fist/open-knuckle silhouette, four short rounded top humps, center-left hump highest, tucked thumb at left. Overall 153:149; do not merely vertically squash Grab's fingers.
- Each hand has **three separate gray rounded palm marks**. Link measured bounds: left `(785,154)..(798,194)`, middle `(811,151)..(820,194)`, right `(833,154)..(847,194)`, inclusive here. Middle is vertical; left leans inward/right downward; right leans inward/left downward. Length ~41–44 px, perpendicular thickness ~9–10 px. These are palm marks, not white finger-separation lines or a fourth finger.
- Grab and Grabbing repeat the same three-mark fan pattern, with ~41–43 px mark lengths at board scale. Gray is intentionally darker than the activity indicators.

### Cyan activity and hourglass

- Busy has **10** discrete rounded radial spokes, at approximately 36° intervals, not 8 or 12. Three consecutive cyan spokes span top through upper-right; seven are pale blue-gray. Spokes are ~25–27 px long including their caps, ~9–10 px thick, around an empty center. Reference is a single phase only.
- Progress has a gray ring with cyan from roughly 12 o'clock clockwise to 4:30. Cyan angular selection occupies about `-4°..136°` including the rounded boundary, consistent with an underlying ~135° sector. Do not substitute the Background ring's mostly-cyan distribution.
- Wait is an upright hourglass, width:height ~0.817, two long rounded light cap bars and inward-curving sides. A dark waist gap separates the cyan sand shapes; do not draw a cyan stream unless intentionally departing from this still.
- Upper cyan sand bounds `(1112,561,1152,586)` = 40 × 25; flat top, curved taper ending in a downward point. Lower bounds `(1111,600,1152,622)` = 41 × 22; upper central mound/apex, sloping sides, and flat base. Upper and lower tips are separated by about 14 px of non-cyan image area. Sand spans ~53–54% of total hourglass width.
- Hourglass cavity above the sand and around the waist looks dark/navy in the flattened board, not uniformly pure black. A dark edging around cyan and light outline is visible. Whether this originated from transparency, black shading, or compositing is unresolved; do not claim the reference establishes alpha.

## First-draft checks to hand back to the parent

1. **Palette:** source-level mismatch for palm gray and cyan as above; source activity gray is already close. Avoid treating numeric drift alone as a rendered rejection threshold without choosing a tolerance.
2. **Move:** remove/reconsider the explicitly added black-centered diamond if matching the reference junction is the objective. This is the clearest source-level geometric disagreement.
3. **Hotspots:** Pointer, Help, Background currently declare `[15,16]`, near the upper-left of the SVG, while the visible pointer faces right. Reference has no hotspot metadata. Decide between conventional upper-left click semantics and visual-nose semantics before shipping; do not silently present either as recovered reference truth. Link `[30,9]` appears intended for its fingertip; verify against a real rasterized boundary. Grab/Grabbing should retain a stable transition anchor despite different silhouettes.
4. **Proportions:** all resize drafts share one path rotated. Reference vertical is 99 × 46 while horizontal is 114 × 46, so equal-size rotations cannot reproduce both normalized board silhouettes exactly. Link/Grab's draft stroke is 7 units inside `scale(.42)` = 2.94 final SVG units; check it relative to the occupied hand, not the 100-unit canvas.
5. **Hourglass:** confirm cavity fill and spacing at actual cursor size. Source `fill="#020303"` on the body may make a more uniformly black cavity than the board. No rendered failure asserted here.
6. **Shading:** simple flat fills are legitimate first drafts, but are not proof of reproducing the subtle reference highlights/edge shading. Rendering and small-size QA remain the next checks.

## Exact unresolved ambiguities / limits

- Original vector paths, alpha channel, intended cursor canvas size, margins, and original color tokens are unavailable in this RGB board.
- No hotspot is shown. The sideways nose is visible, but its actual click anchor is not. Recommended coordinates are design choices.
- Hand-versus-utility display scale may be illustration layout, not runtime cursor scale. Do not bake a 2× hand size into exports solely from the poster.
- Animation timing/direction/frame count is absent. `20` frames / `50 ms` in draft metadata is an implementation choice, not reference evidence.
- Background and Progress show different cyan/gray sector ratios; their stills do not establish whether these ratios stay fixed while rotating or change over time.
- Bounds depend on the stated threshold and omit faint shadow. Small asymmetries may be rendering/resampling rather than intentional design.
- “Hollow” utility shapes visibly contain black; transparency cannot be inferred from that term. Hourglass dark/navy cavities and ring centers need separate decisions.
- No installed-cursor runtime or rendered-draft fidelity test was performed, and no source/artwork correction was made by Agent A.
