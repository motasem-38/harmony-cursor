# Design specification — Harmony Cursor, Dark Edition

## Authority and uncertainty

The user-supplied 1672×941 RGB board was inspected directly by the designer and
independent Agent A. It shows **18** labeled states; all were manually rebuilt
as editable vector paths. It is not a source SVG and contains no alpha channel,
hotspots, animation timing, intended runtime padding or original palette tokens.
No screenshot crops enter the cursor renderer/exporter. Crops only enter QA.
For measured per-role boxes, scanlines and proportions see
`docs/reviews/A-reference.md`. Rendered review evidence is separate from that
reference-only analysis.

## Shared system

- ViewBox: `0 0 100 100`; transparent background, no board/decorative artwork.
- Near-black body `#020303`; warm-light outline `#FBFAF7`.
- Activity cyan `#2EC8FD`, activity gray `#7E8A9E`, palm gray `#5A5D64`.
- These are reproducible, reference-sampled flat tokens, not a claim to recover
  the source artist's original colors. Cyan/palm/activity gray derive from core
  regions; outline from `(829,400)` = `#FBFAF7`. Body retains an essentially
  black token; source `(240,410)` = `#010100`. See `source/palette/palette.json`.
- Rounded joins/caps where present. No gradient, cast shadow or ambient glow.
  The board has faint shading that cannot be uniquely separated from its navy
  backdrop; it is deliberately not baked into transparent cursor edges.
- White outline families after normalization: body outlines 4.3–4.8 units
  (hands 12.2×`.42`×0.86 ≈ 4.41; Unavailable rim/slash 5.8), spinner line-art
  6.5–9.2 (Background ring 6.5, Busy 10-spoke wheel 7.2 so every animation frame
  holds alpha 255 at 16 px, Progress ring 9.2 at r=31.2 to match the reference's
  12.8% band-to-diameter ratio), inner detail marks 3.0–3.8. Hands are enlarged
  in the source poster, so its absolute pixel band is not a runtime stroke rule.
- Visual mass is normalized across roles: all three hands (`link`, `grab`,
  `grabbing`) share one `0.86×` scale about their rig so `grab <-> grabbing`
  curls fingers onto a stationary palm; composite badges use harmonized
  `5.5–5.9` unit clearances (Background spinner 0.96×) with every wedge kept
  verbatim, so each composite arrow matches the plain pointer. Non-directional
  solid glyphs land within 0.99–1.14× pointer ink height; directional glyphs
  keep their semantic elongation.
- 16–24 px use declarative minimum-outline corrections in `source/optical.json`
  (compounding all ancestor `scale(...)` transforms on grouped hand paths).
  Every native resolution is rendered anew with 4× supersampling/downsampling,
  not upscaled from a small bitmap. Derived small-size SVGs remain in
  `build/optical-svg/` for inspection.

## Distinctive geometry

Pointer is a compact G1-smooth rounded wedge (zero tangent kinks at every
cubic-to-line join) with a tilted near-vertical back, convex upper-left corner,
rounded right-facing nose and smooth rounded concave lower elbow. Help keeps the
same master wedge shifted down `15` units with a detached above-right question
mark; Background uses an exact `0.88×` uniform scale of that master wedge with
unscaled `4.8` outline and a close lower-right ring centered `(80,69)` (radius
15.2, ~54° gray sector). Supplemental pointer badges (`location`, `person`,
`context-menu`, `copy`, `alias`) share the identical master wedge with uniform
`5.5–5.9` unit badge clearance so badges never touch the wedge or clip at
64–256 px.

Text and Vertical Text are an exact 90° rotation pair of a single outlined black
I-beam with true semicircular `A4.4` capsule ends. Precision is an exact 4-way
symmetric outlined cross with semicircular `A4.6` caps. Unavailable is a black
disk (`r=31`) with balanced `5.8` rim and 45° NW–SE slash. Move has four exact
4-way symmetric G1-rounded arrowheads (`4.3` outline) and a crisp single-weight
`3.8` center white junction. All four resize cursors share one unified
arrowhead/shoulder/shaft cross-section (`4.4` outline) with G1-rounded tips and
exact mirror symmetry; the 45° diagonals (`nw-se-resize`, `ne-sw-resize`) are
optically lengthened (`68.8×68.8` units) so they match cardinal/Move mass at
32 px while staying strictly inside `1..size-1` at `>=64` px. Scroll is two
mirror-symmetric G1-rounded triangles. Alternate Select is a G1-rounded upward
arrow; Handwriting is a 45°-symmetric pencil with semicircular eraser cap and
internal ferrule bands behind an unbroken light outline.

Link, Grab and Grabbing share one poster-derived G1-smooth local rig (`0.0000°`
smooth-wall kinks), full-depth inter-finger dividers, and exact mirror-symmetric
three-mark gray palm fans on a common baseline (`y=153` local). Link has a tall,
left-leaning index finger, three descending shorter lobes, left thumb notch and
rounded uncuffed palm. Grab has four extended fingers, middle highest and pinky
shortest. Grabbing curls those four lobes onto the same `0.86×` palm frame with
a tucked left thumb, keeping identical right/bottom palm bounds with Grab across
all 16–320 px sizes. Paths are hand-constructed curves, not raster tracing or
borrowed theme hands.

Busy uses 10 radial spokes at exact 36° increments (three cyan, seven gray in
frame 0). Progress has a gray ring (`r=31.2`, `sw=9.2`) and 135° cyan sector.
Wait is a single closed hourglass contour centered `(50,50)` with integrated
stadium end-caps (no double-bar cap seam), C1-smooth curved waist, two symmetric
cyan sand islands and deliberate dark waist/base gaps—no stream or new animation.

## Intentional hotspots

Pointer, Background and all five supplemental pointer badges (`location`,
`person`, `context-menu`, `copy`, `alias`) anchor at the wedge's rounded
upper-left apex `(17,15)`. Help shifts the identical master wedge down `15`
units and anchors at `(17,30)` so `pointer <-> help` subpixel drift stays
`<=0.40 px` across all 14 sizes (`0.20 px` at 32 px), while `pointer <->
background` and supplemental badge transitions have zero arrow jump. Help's
near-black badge keyline is a deliberate all-background readability adjustment,
not an assertion that the navy-only reference establishes that extra edge; at
16–24 px the keyline keeps a half-pixel minimum. The board provides no hotspot
indicators. An earlier build anchored the right-facing nose `(77,44)`, which put
the wedge body on the far side of the pointer position and teleported the glyph
on hand↔wedge switches; every wedge state now trails down-right like Link's
fingertip `(30,9)`. Centered utilities/resize/Move/Grab/Grabbing use `(50,50)`.
Alternate uses its upward tip `(50,15)`; Handwriting uses its pencil tip
`(22,78)`. Exact values live in the manifest.

Pixel hotspots use the pixel cell containing the source coordinate: floor
after scaling, because pixel centers lie at integer + 0.5. Blind half-up
rounding landed on transparent pixels at certain sizes; this correction is
checked at every native size. Anchored tips must have alpha at least 32/255.
Animated frames share one fixed hotspot. Cape hotspots are unrounded logical
points (`source coordinate ×32/100`), so Retina scale does not add an avoidable
one-to-three pixel offset from rounding a 1× representation first.

## Animation decisions (not established by the still reference)

Busy, Background and Progress rotate their activity groups clockwise over
20 frames, 50 ms each, one-second loop. Background's pointer stays stationary.
Windows uses valid ANI with complete multi-image CURs and 3-jiffy rates; Linux
uses 20 frames **per nominal size**, premultiplied pixels and 50 ms delays.
Cape strips are vertical, with per-frame point geometry and 0.05-second delay.
Mac has native 32/64/128/160/256/320 representations. Separate named capes
select Background, Progress or the original static hourglass for its busy family.
Static first-frame versions are supplied. macOS playback depends on its manager.

## Supplemental roles and role limits

Eight supplemental states: Alternate Select, Handwriting, Location, Person,
Context Menu, Copy, Alias, Vertical Text. They are newly drawn matching designs,
not claimed to appear in the reference. Windows receives its 17 standard scheme
slots. Linux receives named semantic aliases and legacy toolkit names. macOS
uses only source-verified identifiers; no invented identifiers for poster-only
variants. The macOS package includes loose Retina PNG artwork for all 26 roles.

## Acceptance

XML parsing and silhouette/color scores alone are not visual approval. Review
rendered hands, outline consistency and tip markers at enlarged and native
sizes on dark/light/checkerboard backgrounds. Record all missing target-OS,
hardware, physical-click and private macOS-manager evidence as NOT TESTED.
