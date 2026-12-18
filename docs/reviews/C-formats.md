# Agent C — Independent binary-format and hotspot audit

**Date:** 2026-11-21. **Actual model:** `agentrouter/gpt-6.1-sol` (GPT-6.1 Sol).

**Result: binary containers and manifest-coordinate encoding PASS; asset/test release validation FAIL.** Three medium-severity findings remain below. No malformed CUR/ANI/Xcursor/cape container, incorrectly encoded hotspot, incorrect Xcursor premultiplication, or broken distribution mapping was found. This is a completed audit of the corrected **existing build**, not a continuation or assumed success of the earlier provider-resource-failed review sessions.

## Scope and independence

- Project: `.`.
- Read `scripts/build.py`, `scripts/render.py`, `manifest.json`, every `tests/*.py`, and `docs/reviews/D-compatibility.md`.
- Parsed actual files under `dist/windows/Harmony-Cursor-Windows/`, `dist/linux/Harmony-Cursor-Dark/`, and `dist/macos/Harmony-Cursor-macOS/`.
- Independent inspector does **not** import the build encoders or project test parsers. It uses `struct`, `plistlib`, direct byte/channel/row decoding, PNG chunk CRC checks, Pillow for PNG decompression, and native libXcursor through `ctypes`. Tiny orientation, premultiplication, jiffy, and RIFF-padding self-checks exercise its assumptions.
- Rendered PNGs were decoded only programmatically as pixel-comparison inputs; no image-reading/display tool was called. Existing targeted project tests were separately run, not treated as the independent inspection.
- No build, installation, theme activation, package installation, source/test changes, other-report edits, or additional agents. Only this report was written in the project; inspection code/evidence is under `/tmp/opencode/harmony-C-formats-20261121/`.
- Environment: Python **3.15.2**, Pillow **12.3.0**, native `libXcursor.so.1`, installed package **libXcursor-1.2.3-5.fc45.x86_64**. No X server or compositor was needed for the filename loaders.

## Coverage and status

Manifest sizes are **14**, not 13: `16,20,24,28,32,36,40,48,56,64,72,96,128,256`.

| Check | Status | Actual evidence |
|---|---|---|
| Windows static CUR containers | **PASS** | All **26 files / 364 directory entries**: reserved/type/count, dimensions, zero-byte 256 encoding, hotspot WORDs, payload lengths and absolute offsets, non-overlap, no trailing bytes. Each file is 462,646 bytes. |
| Windows DIB32 color/alpha/layout | **PASS** | All static and animated entries: 40-byte header, positive width, doubled height, planes 1, 32 bpp, BI_RGB, exact XOR length; bottom-up straight BGRA matches the source RGBA byte-for-byte. |
| AND mask layout and alpha classification | **PASS** | **9,614,112 mask pixels** across **1,204 entries**: bottom-up rows, MSB-first pixels, DWORD row stride, unused padding bits zero, mask bit 1 exactly where alpha is zero. Mask-only XOR transparency has a separate **FAIL**, C1. |
| Windows ANI containers/timing/frames | **PASS** | `background.ani`, `busy.ani`, `progress.ani`: **20 frames each**, each containing all 14 CUR sizes (**840 image entries**). All RIFF/LIST/chunk extents valid, identity `seq ` 0–19, flags 3, header `(36,20,20,0,0,32,1,3,3)`, all rate entries **3 jiffies**, **1-second cycle**. Each file is 9,253,324 bytes; `anih/rate/seq /LIST` begin at 12/56/144/232. Actual chunk payloads are even-sized; odd-padding decoder behavior was separately fixture-tested. |
| Hotspot coordinates against manifest | **PASS** | All **1,204 Windows entries**, **1,162 Xcursor chunks**, and **504 cape frame/representation combinations**. Windows/Linux use half-up integer rounding; all coordinates strictly in bounds and within half a pixel of scaled manifest coordinates. All 20 animation frames checked at all 14 Windows/Linux sizes; no coordinate drift. Click-tip ink coverage separately **FAILS**, C2. |
| Linux Xcursor binary structure | **PASS** | **26 canonical files / 1,162 image chunks**: LE `Xcur`, header 16, file version `0x10000`, TOC type `0xfffd0002`, exact subtype/offset, image header 36/version 1, per-size frame grouping, square dimensions, bounded hotspots, no unreferenced bytes. |
| Linux color/alpha/premultiplication | **PASS** | Every one of **9,278,736 pixels** matches independently calculated packed premultiplied ARGB, LE BGRA, rounding `(C*A+127)//255`. Every RGB channel ≤ alpha; fully transparent pixels become zero even where the straight-alpha source has hidden RGB. |
| Native libXcursor load-all | **PASS** | All **26 canonical files** accepted; all **1,162 native images** checked for version/nominal size/dimensions/hotspots/delay **and full pixel bytes**, not just successful opening. |
| Native libXcursor requested-size selection | **PASS** | Every canonical role at every one of the 14 exact sizes (**364 calls / 1,162 selected images**), plus all **111 manifest names** at 32 px (**301 images**). Total **475 calls / 1,463 images**; native frame order/pixels/hotspots/delays correct. No installation or display calls. |
| Linux mapping graph | **PASS** | **26 real canonical files, 108 relative same-directory symlinks, 3 manifest names already equal to their real canonical filename**. All targets exist, stay in the cursor directory, and match their manifest role; no duplicates/unexpected cursor files. Existing alias test separately **FAILS**, C3. |
| Cape root schema, corrected build | **PASS** | Both capes have `Identifier`, `Version=2.0`, `MinimumVersion=2.0`, `CapeVersion=1.0`, `Cloud=false`, `HiDPI=true`; obsolete `CapeIdentifier` absent. Agent D's old-snapshot blocking schema defects are resolved in these actual artifacts. |
| Cape mappings/PNG strips/hotspots | **PASS** | **44 exact identifiers per cape**, no duplicate mapping keys, **352 embedded representations / 504 cropped frames** across both files. PNG signature/chunk extents/CRC, 8-bit RGBA encoding, full decoded pixels and top-down strip order checked. Dimensions 32/64/128/256 wide × size×FrameCount high; logical PointsWide/High 32 per frame, not sheet height. Scales **1×/2×/4×/8×** are integral and schema-valid. |
| Cape animation/static fallback | **PASS** | Both busy identifiers: animated **20 frames, 0.05 seconds/frame**, static **1 frame, 1.0 seconds**. Other mapped roles are static. Arrow point hotspot is exactly **(24.64,14.08)**, not prematurely rounded. Correct distinction between point hotspots and integer Windows/Linux pixel hotspots. |
| Dist manifests and Windows slot mapping | **PASS** | All three copied manifests equal root manifest. Actual UTF-16LE INF and PowerShell inventories include 26 CUR + 3 ANI files; 17 positional scheme roles match manifest, with animated AppStarting/Wait and correct Hand/Pin/Person. Files were parsed, not installed. |
| Native Windows CUR/ANI loading, playback, DPI choice | **NOT TESTED** | Linux review host; no LoadImage/LoadCursorFromFile, Windows desktop, or installer execution. Multi-size ANI parser correctness is not Windows DPI certification. |
| Mousecape/MaCursor native import/playback | **NOT TESTED** | No macOS host or consumer execution. Valid cape bytes do not establish private-API compatibility, Retina selection, or stationary animation. |
| Linux desktop rendering/fractional scaling/Wayland | **NOT TESTED** | Native filename loading is verified; compositor upload, hardware cursor behavior and desktop/app selection are not. |

Pixel evidence: `busy`, size 32, frame 0, pixel `(14,5)` has straight RGBA **(42,196,249,48)**. CUR and cape retain those straight channels; Xcursor/native bytes are **(47,37,8,48)** BGRA, packed ARGB **`0x3008252f`**. The corpus includes **842,752 semitransparent pixels**; all five manifest palette colors also occur as exact opaque RGB and survive the exports. Antialias blends are not incorrectly required to equal a palette swatch.

### Mapping details

- Linux `default`/`left_ptr` → `harmony-pointer`; CSS `pointer`/hand aliases → **`harmony-link`**, not the ordinary arrow. `progress` → `harmony-background`; `wait` → `harmony-busy`; `dnd-move` → `harmony-move`. Namespaced hourglass/progress-ring shapes remain distinct.
- Windows scheme: `Arrow=pointer.cur`, `Help=help.cur`, `AppStarting=background.ani`, `Wait=busy.ani`, `Crosshair=precision.cur`, `IBeam=text.cur`, `NWPen=handwriting.cur`, `No=unavailable.cur`, `SizeNS=vertical-resize.cur`, `SizeWE=horizontal-resize.cur`, `SizeNWSE=nw-se-resize.cur`, `SizeNESW=ne-sw-resize.cur`, `SizeAll=move.cur`, `UpArrow=alternate.cur`, `Hand=link.cur`, `Pin=location.cur`, `Person=person.cur`.
- macOS pointing hand remains `.13`/PointingHand, alias `.2`/Alias, copy `.5`/Copy, busy `.4`/Wait; ArrowS and IBeamXOR/IBeamS are present. **Eight intentionally unmapped roles** are exactly `background, progress, wait, scroll, alternate, handwriting, location, person`. Their absence is manifest-consistent, not a missing cape frame or a format error. The cape does **not** expose three distinct OS spinner roles.

## Findings requiring correction

### C1 — FAIL, medium (P2): zero-alpha RGB is not normalized, breaking the legacy AND/XOR no-op invariant

**Exact locations:** shared raster output `scripts/render.py:59–61`; straight DIB copy `scripts/build.py:13–24`; `tests/test_visual.py:42–45`; actual `dist/windows/Harmony-Cursor-Windows/pointer.cur`; all three `dist/windows/Harmony-Cursor-Windows/{background,busy,progress}.ani`; affected cape example below.

**Evidence:** **2,987 zero-alpha/nonzero-RGB pixels in 760 of 1,162 distinct source frames**. The Windows static CURs retain **371** such XOR pixels; ANI frames retain **2,751** (frame-0 duplication explains the different corpus totals). Exact example: `pointer.cur`, size 16, `(1,6)`, absolute pixel offset **850** = BGRA **`01 01 01 00`**, AND byte offset **1330**, corresponding AND bit **1**. This is formally transparent for an alpha-aware consumer, but for the documented mask-only raster operation `(screen AND mask) XOR color`, `(100,150,200)` becomes `(101,151,201)` rather than remaining unchanged. That compatibility invariant failure is proven by bytes/arithmetic; actual legacy Windows rendering was **NOT TESTED**.

The same hidden straight RGB is preserved in both capes: Arrow 64 px, `(8,27)` = RGBA **(1,0,1,0)**. This is **legal straight-alpha PNG**, not a malformed cape; no macOS alpha-aware rendering failure is claimed. Linux correctly premultiplies these fully transparent pixels to zero and **passes**.

**Reproduce:** from the project `tests/` directory:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest -v test_visual.VisualIntegrityTests.test_no_rgb_in_fully_transparent_pixels
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /tmp/opencode/harmony-C-formats-20261121/witness.py
```

The existing test fails at line 45; its first 32-px failing role is `background`, including `(28,20)` = **(1,0,0,0)**.

**Smallest complete fix:** normalize RGB to zero **only where the final raster alpha is zero**, in the shared post-resize render output, then rerender/rebuild. Preserve every nonzero-alpha straight color; do **not** premultiply Windows/cape PNGs. Keep Xcursor's existing premultiplication. Check this invariant across all 14 sizes and 20 animation frames, not only the existing test's size-32/frame-0 sample.

### C2 — FAIL, medium (P2): correct encoded click-tip hotspots land on transparent ink at specific sizes/frames

**Exact files:** `manifest.json:9–10,14,31–32`; `tests/test_hotspots.py:25–31`; Windows `pointer.cur`, `help.cur`, `context-menu.cur`, `copy.cur`, `background.cur`, `background.ani` in `dist/windows/Harmony-Cursor-Windows/`; corresponding Linux canonical `harmony-pointer`, `harmony-help`, `harmony-context-menu`, `harmony-copy`, `harmony-background` in `dist/linux/Harmony-Cursor-Dark/cursors/`. Raster references are under `build/png/<role>/<size>/<frame>.png`.

**Evidence:** independent tip-alpha scan found **47 role/size/frame combinations** with alpha zero:

| Role | Size | Frames | Manifest-derived hotspot |
|---|---:|---|---|
| pointer, help, context-menu, copy | 28 | 0 for each role | (22,12) |
| background | 16 | 11,12,13 | (11,7) |
| background | 40 | all 0–19 | (28,17) |
| background | 56 | all 0–19 | (39,24) |

Direct binary witness: `pointer.cur` size 28 has BGRA **`00 00 00 00`** at its encoded hotspot `(22,12)`, absolute pixel offset **7326**. `harmony-pointer` has the same transparent pixel at absolute offset **6688**. The adjacent raster pixel `(21,12)` has alpha **204**. This is **not** coordinate drift or a format scaling error: all platforms faithfully export the manifest, but the rounded click point misses the rendered tip at these samples. Only integer Windows/Linux cases are demonstrated; macOS fractional-point hit placement is NOT TESTED.

**Reproduce:** from `tests/`:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest -v test_hotspots.HotspotTests.test_clicking_tip_hotspots_on_visible_ink
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /tmp/opencode/harmony-C-formats-20261121/hotspot-witness.py
```

Existing test's first failure: `('pointer',28,22,12)`, alpha 0. Full evidence: `hotspot-witness.json` in the temporary evidence directory.

**Fix:** correct the shared arrow-tip/optical raster geometry so the intended half-up-rounded click point remains on visible ink at every required size/frame; rerender and rebuild all affected variants. If the design owner instead redefines the logical tip, update the manifest and matching SVG metadata together and revalidate all exports. Do not independently shift a Windows or Linux writer's hotspot; their manifest scaling already passes.

### C3 — FAIL, medium (P2), tests only: valid same-name canonical files are rejected as non-symlink aliases

**Exact files:** `tests/test_linux.py:52–58`; intended producer behavior `scripts/build.py:111–116`; actual `dist/linux/Harmony-Cursor-Dark/cursors/harmony-scroll`, `.../harmony-location`, `.../harmony-person`.

**Evidence:** these three manifest Linux names already equal their own `harmony-<role>` canonical filename. The builder correctly keeps the real Xcursor file and skips creating a self-referential symlink. The test unconditionally requires `is_symlink()` and fails at line **56**, first on `harmony-scroll`. All three start with `Xcur`, load through native libXcursor, and match the intended pixels/hotspots. The independent graph audit passes all **108 real symlink aliases plus these 3 canonical-name entries**.

**Reproduce:** from `tests/`:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest -v test_linux.LinuxTests.test_aliases_unique_safe_and_semantic
```

**Fix:** in the test, treat `alias == target.name` as a regular canonical file; require the existing relative symlink/target assertions for every other alias. Do not change these artifacts into symlinks or remove their manifest names.

## Reproduction, test results, and snapshot identity

Independent full inspector, from any directory:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /tmp/opencode/harmony-C-formats-20261121/audit.py
```

Its final result is **`format_status: PASS`**, **`transparent_rgb_hygiene: FAIL`**, no parser/coordinate/premultiplication/mapping failures, with explicit complete-coverage assertions. A separate hotspot witness records C2. The inspector exit code only covers container/coordinate/pixel-export assertions; use the hygiene field and this report, not exit zero alone, as the release decision.

Existing tests executed independently:

- `test_windows` + `test_macos`: **10/10 PASS**.
- `test_linux`: **5 PASS / 1 FAIL**, C3; native loader, every-pixel premultiplication, layout and half-alpha fixture all pass.
- `test_hotspots`: **3 PASS / 1 FAIL**, C2; manifest/SVG metadata, range/half-pixel accuracy and encoded animation hotspot stability pass.
- Targeted zero-transparent-RGB test: **FAIL**, C1.
- Independent animation digest check: all **42 role/size groups** (3 animations × 14 sizes) contain **20 distinct RGBA frames**. No visual seam or actual playback certification is inferred.

Evidence files: `audit.py`, `audit.log`, `results.json`, `sha256.json`, `witness.py`, `witness.log`, `hotspot-witness.py`, `hotspot-witness.json`, `hotspot-witness.log`, `windows-macos-tests.log`, `targeted-failures.log`, `hotspot-tests.log`, all under `/tmp/opencode/harmony-C-formats-20261121/`. `results.json` enumerates the exact 760 hidden-RGB source-frame cases; `sha256.json` contains **72 inspected artifact/source/test hashes**, rechecked unchanged at the end of the exhaustive inspection. Temporary evidence is not part of the distribution and may not survive cleanup.

Selected SHA-256 snapshot IDs:

| File | SHA-256 |
|---|---|
| `manifest.json` | `d4e342f7f00e6db586ad9c7e0ce7bbd2f20552efcff5efaef7ffe37b1c6a2c5a` |
| `scripts/build.py` | `024e65e14c150e37333c1db8ca6709679950e1fbbd9a2eade69e996f6ccefaf6` |
| `dist/windows/Harmony-Cursor-Windows/pointer.cur` | `25949c2a4a36ca3a73426f522fe8393942d416d7dac6c7a5fe85f6db188462c5` |
| `dist/windows/Harmony-Cursor-Windows/busy.ani` | `f87322d16f86b307a5b4edc66b18758a787366508e1048a79316943323592e1b` |
| `dist/linux/Harmony-Cursor-Dark/cursors/harmony-busy` | `b22db0c42d32000b2dc804af099c16f1aaa857c7898c046c25b2dafb92e9d961` |
| `dist/macos/Harmony-Cursor-macOS/Harmony-Cursor-Dark.cape` | `9937eadf47aac8283e9c1c6d6617c4bbd04753dd5b6b2003ed680b29319fbb51` |
| `dist/macos/Harmony-Cursor-macOS/Harmony-Cursor-Dark-Static.cape` | `529fc16eed07a19d980c86ff05a1526ab487c3e2be0beb6635129c5ee53a3ddf` |

**Skipped / risk:** no implementation fixes, full visual/preview suite, fresh upstream research, installation, Windows/macOS native consumers, or live compositor testing. Container/native-libXcursor PASS is not runtime cross-platform certification; the two asset defects and one test defect above remain unfixed.

---

## Final completed-build reinspection — PASS (2026-11-21)

**Actual model:** `agentrouter/gpt-6.1-sol`. **This section supersedes the earlier C1–C3 FAIL statuses and old hotspot-rounding conclusions for the current build.** The initial audit remains unchanged as historical evidence. This is an actual artifact/native-loader reinspection after the parent explicitly announced `scripts/build.py` complete, not a source-only approval or a pending rebuild check.

### Current hotspot convention and source identity

- Source coordinates are continuous SVG positions. Windows/Linux hotspot **indices select the containing pixel cell**: `floor(position * size / 100)`. Accuracy is measured against the cell center **`index + 0.5`**, which is within half a pixel of the source point. The earlier nearest-integer/half-up formula is not used in this reinspection.
- Current logical points: **pointer (77,44)**, **Help (77,58)**, **background (67,43)**. All 26 SVG metadata records match the current manifest. Independent source math checks cover **364 role/size combinations / 728 coordinate cells**.
- The exact expected source-PNG inventory is **1,162 files**, covering all 14 sizes and all 20 frames for each of the three animations; no missing or extra PNGs were found under `build/png/`.
- Current manifest SHA-256: **`61bacee40980444d32b8f0ee79ce127be0e8db3de03688738bbf24d7d88f88eb`**. All three distribution manifest copies match it.

### Exhaustive actual binary and native results

| Reinspection | Final status | Actual completed-build evidence |
|---|---|---|
| **C1: transparent RGB / Windows fallback invariant** | **PASS — resolved** | All **1,162 source PNGs / 9,278,736 pixels** checked; **zero** alpha-zero/nonzero-RGB pixels remain. Every exported CUR/ANI pixel and every decoded cape frame matches its current straight-RGBA input. All **1,162 Xcursor chunks** and native-decoded pixels match independently calculated premultiplied ARGB, with fully transparent pixels zero. **Zero** offending XOR pixels in the **364 static CUR + 840 ANI entries**. |
| **C2: tip alpha at current containing-cell hotspots** | **PASS — resolved** | All **420 distinct tip role/size/frame samples** meet **alpha ≥32**, including all 20 background frames at all 14 sizes, not just frame 0. Direct decoded CUR/ANI tip checks: **434** samples including static frame-0 duplication; Xcursor: **420**; native load-all: **420**; requested-size/alias native loads: **571**. Global minimum is **92**, safely above 32. |
| **C3: canonical/alias graph and corrected test** | **PASS — resolved** | All **26 canonical files, 108 relative symlinks, 3 same-name canonical entries** verified. `harmony-scroll`, `harmony-location`, `harmony-person` remain real files; the updated project test now passes. Every one of the **111 manifest Linux names** is also accepted by native libXcursor at size 32 and maps to the correct pixels/metadata. |
| CUR/ANI headers, image dimensions, masks and offsets | **PASS** | Reparsed all **26 CUR files / 364 entries** and all **3 ANI files / 60 frames / 840 entries**. Full DIB headers, absolute offsets, payload extents, bottom-up straight BGRA, **9,614,112 AND-mask pixels**, MSB order and zero padding checked again. No missing payload, overlap, trailing bytes, orientation or channel-order defect. |
| Animation timing and per-frame placement | **PASS** | Every size/frame representation compared byte-for-byte with the corresponding current PNG, preserving bitmap origin, extent and frame order. ANI identity sequence 0–19, flags 3, **3 jiffies/frame**; Xcursor **20 frames per nominal size, 50 ms/frame**. All 20 encoded hotspots are stable at all 14 sizes. |
| Xcursor binary/pixel inspection | **PASS** | All **26 files / 1,162 chunks / 9,278,736 pixels**, including dimensions, TOC/image subtype, offsets, chunk version, delays, premultiplication and hotspot cells, independently checked. |
| Native libXcursor load-all | **PASS** | **26 successful calls / 1,162 native images**. Every image's version, nominal size, dimensions, hotspot, delay and complete pixel bytes verified. No skipped native checks or desktop/theme changes. |
| Native requested-size selection and aliases | **PASS** | **364 canonical requested-size calls** (26 roles × 14 exact sizes), plus **111 alias/name calls**, total **475 calls / 1,463 images**. Native size selection, frame order, premultiplication, hotspot indices and delays all match. |
| Both current capes | **PASS** | Correct Identifier/Version/MinimumVersion schema, **44 exact role keys per cape**, **352 representations / 504 extracted frame samples**. PNG dimensions/chunk CRCs, RGBA pixels, strip order, per-frame 32-point extents, integer representation scales and animation/static durations all checked. Current file sizes: animated **2,884,009 bytes**, static **1,328,253 bytes**. |
| Fractional cape hotspots | **PASS — no early rounding** | Arrow **(24.64,14.08)** logical points; Help **(24.64,18.56)**, in **both** capes. Every mapped cursor's hotspot equals manifest×32/100 exactly; every representation's point-to-pixel-cell-center comparison passes. Background remains intentionally unmapped on macOS. |
| Current Windows INF/PowerShell asset mappings | **PASS, parsed only** | Both inventories include exactly **26 CUR + 3 ANI**; both scheme strings have the correct **17 manifest-ordered slots**. INF `CursorFiles` records with `0x00000010` copy flags and the indented PowerShell `$roles` array were parsed from the new files. No installation or activation was executed. |

Minimum tip alpha over **every required size/frame**, measured from current decoded pixels:

| Tip role | Minimum alpha | Tip role | Minimum alpha |
|---|---:|---|---:|
| pointer | 110 | help | 124 |
| background | 166 | link | 113 |
| alternate | 99 | handwriting | 160 |
| location | 92 | person | 97 |
| context-menu | 113 | copy | 106 |
| alias | 95 | | |

Exact regression witnesses from the new binaries:

- **C1:** `dist/windows/Harmony-Cursor-Windows/pointer.cur`, size 16, `(1,6)`, absolute XOR pixel offset **850** is now **`00 00 00 00`**. The alpha-zero/AND-one pixel is therefore a no-op in the legacy AND/XOR arithmetic, unlike the old `01 01 01 00` bytes.
- **C2:** `pointer.cur`, size 28, current hotspot **(21,12)** selects RGBA **(255,255,255,204)**. Its pixel-cell center **(21.5,12.5)** correctly represents the continuous source point **(21.56,12.32)**; the old transparent nearest-integer cell (22,12) is no longer selected. Linux/native representations use the same containing-cell index.
- Semitransparent color remains correct: `busy/32/frame0/(14,5)` is straight RGBA **(42,196,249,48)**, native/Xcursor BGRA **(47,37,8,48)**, packed **`0x3008252f`**. The **843,476 current semitransparent pixels** are preserved and exported correctly; transparent cleanup did not turn Windows/cape data into premultiplied images.

### Commands, evidence, and final snapshot

Independent inspection completed successfully, with **`format_status: PASS`**, **`transparent_rgb_hygiene: PASS`**, **no failures**, and explicit exhaustive-coverage/tip-alpha assertions:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 /tmp/opencode/harmony-C-formats-final-20261121/audit.py
```

The three original regression tests were rerun separately from `tests/`; **3/3 PASS**:

```bash
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest -v \
  test_visual.VisualIntegrityTests.test_no_rgb_in_fully_transparent_pixels \
  test_hotspots.HotspotTests.test_clicking_tip_hotspots_on_visible_ink \
  test_linux.LinuxTests.test_aliases_unique_safe_and_semantic
```

Evidence directory: `/tmp/opencode/harmony-C-formats-final-20261121/`, containing `audit.py`, `audit.log`, `results.json`, `sha256.json`, `corrections-tests.log`, `source-math-check.py`, `source-math-check.log`, and `source-math-results.json`. All **73 hashed artifact/source/test files** were checked unchanged at the end of the exhaustive run; the hash ledger records the current snapshot, separately from the old audit. The source math checker does not open build PNGs or distribution binaries. Inspector artifacts are temporary, not distribution additions or archives.

Selected current SHA-256 values:

| File | SHA-256 |
|---|---|
| `scripts/render.py` | `f1d6dbba81392a8d18d66c865da16bb84b1c7ee36563a3763fb63fa3373e51d6` |
| `dist/windows/Harmony-Cursor-Windows/pointer.cur` | `6ce17e47cff2fb46b4fc2de9df611d4b5b31e60d1d19c7c158fa4b7f4c554f23` |
| `dist/windows/Harmony-Cursor-Windows/help.cur` | `1a386317d0ffd92270f110ecf642a7407f6de163c346cd0b4c81ea0ab1ab2233` |
| `dist/windows/Harmony-Cursor-Windows/background.ani` | `f5da5907d7ed7c270c1ca6980eb2cb15896a21f52b2bce3775da071c8a5a681a` |
| `dist/linux/Harmony-Cursor-Dark/cursors/harmony-background` | `dc3d0bd890d2ac4aba8bebf448f1b7f215e123983a24381287e3220135aa0495` |
| `dist/macos/Harmony-Cursor-macOS/Harmony-Cursor-Dark.cape` | `7a2fbbd00def8faff4e9c7d7e22ceef89aebfbba1a1a27959fb2140279a5cf5c` |
| `dist/macos/Harmony-Cursor-macOS/Harmony-Cursor-Dark-Static.cape` | `c7953e4b4104197ba4b46330942977b734e1c4d8b048a99414de76de63aa094f` |

**Final scoped outcome: PASS; C1, C2 and C3 resolved, no remaining severity finding in this binary/hotspot/alias audit.** The parent's full-suite result is not substituted for the native/pixel evidence above and is not claimed as independently rerun by C.

**Not tested / risk:** no Windows or macOS native import/playback/DPI certification, live compositor/physical click test, installer execution, archive inspection, or full visual/reference approval. No implementation/tests/other reports were edited, no agents spawned, and no archive was created; only this report was appended in the project.
