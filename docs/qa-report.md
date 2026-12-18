# Harmony Cursor — final QA report

**Release status: COMPLETED as a release candidate.** The deliverables are
real generated files, not SVG-only prototypes. This report does not claim that
Windows or macOS target runtime testing occurred.

## Build and artifact evidence

- Reference: directly inspected the supplied board, 1672×941 RGB (not
  redistributed; see LICENSE and THIRD_PARTY_NOTICES.md).
- Source: 26 SVG masters, 18 reference-derived states plus 8 explicitly marked
  supplemental roles.
- Windows/Linux: 14 vector-rendered nominal sizes: 16, 20, 24, 28, 32, 36,
  40, 48, 56, 64, 72, 96, 128 and 256 px.
- macOS: six vector-rendered representations: 32, 64, 128, 160, 256 and
  320 px (1×/2×/4×/5×/8×/10×), including Busy, Static, Background, Progress
  and Hourglass cape alternatives.
- Animations: Busy, Background and Progress; 20 frames × 50 ms, stable
  hotspots; Wait remains the reference static hourglass.
- Reproducibility: two complete builds produced identical fingerprints for
  source, tests, validation code, PNGs, CUR/ANI, Xcursor, capes, aliases and
  staged platform files on the recorded Fedora build stack.

## Automated and native checks

| Check | Result |
|---|---:|
| Portable test cases | **37 passed, 0 failed, 0 errors, 0 skipped** |
| SVG/manifest role and metadata coverage | 26/26 |
| PNG renders checked | 1,162 current PNG/frame outputs, including animation frames |
| CUR entries | 364 static role/size records |
| ANI frame entries | 840 frame/size records |
| Xcursor chunks | 1,162 |
| Native libXcursor decode | All current files, aliases, sizes and animation delays |
| Mousecape plist/cape schema | Five capes, six representations, fractional logical hotspots |
| APNG/GIF preview frames | 120 frames independently reviewed by visual audit |
| Linux GTK4 Wayland smoke | PASS (rc1 baseline; not re-run in 2026-11-25 geometry pass) |
| Linux GTK4 X11 smoke | PASS (rc1 baseline; not re-run in 2026-11-25 geometry pass) |
| X11/Xwayland native cursor server | PASS (rc1 baseline; not re-run in 2026-11-25 geometry pass) |
| Windows runtime | **NOT TESTED ON TARGET OS** |
| macOS manager/runtime | **NOT TESTED ON TARGET OS** |
| Physical click/hardware/DPI behavior | **NOT TESTED** |

Portable tests independently parse DIB32 CUR masks/offsets and pixels, RIFF
ANI rates/sequence/padding, premultiplied Xcursor ARGB, aliases, cape strips,
logical hotspots, transparency and archive guards. Release packaging refuses
failed reports, stale fingerprints, unsafe members and optimized Python mode.

## Visual QA

Agent A sampled the actual reference palette: outline `#FBFAF7`, body near-black,
cyan `#2EC8FD`, activity gray `#7E8A9E`, palm gray `#5A5D64`. Agent B corrected
the Background ring geometry, pointer width, resize symmetry and Help spacing.
Agent E independently reviewed every reference state: 17 passed initially;
Help's dot overlap and light-surface loss were corrected and a fresh Help-only
review passed the major/medium gates. All hand silhouettes, three palm marks,
Wait sand gap, Move white junction and animation frame artwork passed their
scoped reviews.

One **low-severity intentional visual caveat** remains: Help's near-black
readability backing joins the hook to its dot, although the white glyph and
whole badge remain detached from the pointer. This differs slightly from the
reference's white-only badge to preserve light-background readability and is
documented in `docs/reviews/E-final-help.md`.

### 2026-11-25 geometry harmonization pass

A targeted multi-family geometry harmonization rebuilt all 26 SVGs for G1 curve
continuity, consistent visual mass, symmetric cross-sections, and stationary
state transitions:

- **Wedges (8 roles):** Unified G1-smooth master arrow (`0.0000°` join kinks),
  exact `0.88×` `background` wedge with unscaled `4.8` outline, harmonized
  `5.5–5.9u` supplemental badge clearance, unclipped 16 px `help` spacing, and
  reconciled `[17, 15]` (`help` `[17, 30]`) hotspots.
- **Hands (3 roles) & renderer:** Shared G1-smooth poster rig, exact
  mirror-symmetric palm marks, unified `0.86×` scale across `link`/`grab`/
  `grabbing` (identical right/bottom palm bounds across 16–320 px for stationary
  `grab <-> grabbing` transitions), and cumulative `scale(...)` optical outline
  enforcement in `scripts/render.py` and `tests/test_visual.py`.
- **Utilities & resize (15 roles):** Single closed `wait` hourglass contour
  (eliminating the double-bar cap seam), reference-calibrated `progress`
  (`r=31.2`, `sw=9.2`, IoU `0.3666→0.5548`) and `unavailable` (`r=31`,
  `sw=5.8`), unified G1-rounded resize family with optically lengthened 45°
  diagonals, semicircular capsule ends on `text`/`vertical-text`/`precision`
  (IoU `0.8094→0.8733`), and mirror-symmetric `scroll` (IoU `0.8449→0.9227`).
- **Diagnostic poster metrics (18 reference states):** Mean silhouette IoU
  `0.7991→0.8112`; mean 96 px symmetric contour Chamfer `1.3302→1.2563`. All 37
  portable and native `libXcursor` tests pass (`build/validation.json`).

At 16 px, hand palm marks, resize interiors and supplemental badge details are
not reliably fully resolved; native-size readability is an explicit limit, not
a hidden pass. Reference comparison metrics are diagnostic only and never the
sole visual acceptance criterion.

## Security and installation audit

Agent F found and the implementation corrected: destructive registry-key force
creation, INF file overwrites, partial-copy retry handling, relocated Local
AppData path mismatch, optimized-Python assertion guards, and incomplete
fingerprint coverage. The Windows script now registers only a named HKCU
scheme, never activates it, never deletes unrelated files/values, copies with
no-overwrite semantics and cleans only successfully copied files from its new
destination. INF uses Local AppData DIRID 16412 and no-overwrite flags.

The reference image's redistribution rights were not supplied. MIT licensing
covers newly authored project material only; the release does not include the
reference board and does not claim rights clearance for the derivative design.
Resolve `.scratch/harmony-cursor/issues/02-reference-rights.md` before public
or commercial redistribution.

## Agent ledger

See `docs/agent-reviews.md` for actual model/session disclosures, failed DeepSeek
routes, independent findings and scope. Successful independent reviews used
GPT-6.1 Sol because the requested DeepSeek routes were unavailable/quota-limited.

## Final limitations

No Windows host, Mac host, Mousecape/MaCursor runtime, Windows installer,
physical pointer click, hardware cursor plane, mixed-DPI monitor, GNOME/KDE
whole-desktop selection or app-by-app compositor test was available. Fedora
45 Wayland/X11 parsing and isolated GTK/native Xcursor tests passed, but they
do not certify every application or desktop pathway. The Mac cape is an
import/conversion asset and requires a third-party manager; it is not native
macOS system cursor support.
