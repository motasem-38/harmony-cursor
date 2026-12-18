# Changelog

## 0.9.0-rc2 (geometry harmonization) — 2026-11-25

- **Wedge family (`pointer`, `help`, `background`, `location`, `person`,
  `context-menu`, `copy`, `alias`):** Unified all 8 wedge SVGs onto one
  G1-smooth master contour (zero tangent kinks, smooth rounded concave lower
  elbow); rebuilt `background` as an exact `0.88×` uniform scale with unscaled
  `4.8` outline; harmonized supplemental badge clearances (`5.5–5.9u` gap) and
  `help` spacing (`translate(0 15)`, removing 16 px right-edge keyline clip);
  reconciled hotspots to `[17, 15]` (`help` `[17, 30]`) across SVGs and
  `manifest.json`.
- **Hand family (`link`, `grab`, `grabbing`) & optical scaling:** Rebuilt all
  three hands on one G1-smooth local rig (`0.0000°` smooth-wall kinks) with
  full-depth finger dividers and exact mirror-symmetric palm marks; unified
  `grabbing` onto the same `0.86×` scale and frame as `grab` so mouse-down
  curls fingers onto a stationary palm (identical right/bottom palm bounds
  across 16–320 px); hardened `scripts/render.py` and
  `tests/test_visual.py` to compound all ancestor `scale(...)` transforms for
  16–24 px optical outline floors.
- **Utilities & resize family:** Rebuilt `wait` as a single closed hourglass
  contour (removing the double-bar cap seam); calibrated `progress` (`r=31.2`,
  `sw=9.2`, `12.85%` band ratio, IoU `0.3666→0.5548`), `unavailable` (`r=31`,
  `sw=5.8`), and `busy` (3-decimal 36° symmetry); unified all four resize
  cursors onto one G1-rounded arrowhead/shoulder/shaft cross-section with
  optically lengthened 45° diagonals; refined `text`/`vertical-text` (`A4.4`
  caps), `precision` (`A4.6` caps, exact 4-way symmetry, IoU `0.8094→0.8733`),
  `move`, `scroll` (IoU `0.8449→0.9227`), `alternate`, and `handwriting`.
- Mean reference silhouette IoU across the 18 poster states improved
  `0.7991→0.8112` (mean 96 px contour Chamfer `1.3302→1.2563`); all 37
  automated tests pass.

## 0.9.0-rc2 — 2026-11-21

- Re-anchored the wedge family (Pointer, Help, Background and the supplemental
  pointer badges) from the right-facing nose to the wedge's upper-left corner:
  the nose anchor put the glyph on the wrong side of the pointer position and
  teleported it whenever hand and wedge alternated. All pointing states now
  trail down-right like standard cursors, so hand↔arrow switching no longer
  jumps.
- Board-fitted the shared wedge silhouette (apex, lower elbow, tail arc;
  matched-scale IoU 0.66→0.97) and fixed the preview comparator's `fit_mask`
  upscale bias plus body-mask rule that had hidden the true fidelity.
- Normalized visual mass and outlines across roles: hands 0.86× about their
  anchors (grabbing 1.05×), composite badges 0.85× with wedges kept verbatim,
  spinner rings unified at 6.5 (spoke wheel stays 7.2 for alpha 255 through
  rotation at 16 px), body outlines banded at 4.3–4.8; raised the 16 px
  optical floor so hands keep ≥0.85 px outlines after scaling.

## 0.9.0-rc1 — 2026-11-21

- First manual vector reconstruction of all 18 Harmony Dark reference states.
- Eight supplemental platform roles, 14 individually rendered native sizes.
- CUR/ANI, Xcursor and Mousecape-format exports; static animation fallbacks.
- User-local Windows scheme registration and Linux/macOS installation docs.
- Independent forensic, geometry, format, compatibility, visual and release
  review workflow with disclosed routing failures and actual model identities.
- Corrected palette, pointer aspect, Background ring geometry, Move junction,
  resize symmetry, cape root metadata/role keys and Retina hotspot rounding.
- Release candidate designation: no claim of universal target-OS certification.
