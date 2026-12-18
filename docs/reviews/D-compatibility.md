# Agent D — Cross-platform compatibility review

Date: **2026-11-21**. Model: GPT-6.1 Sol, explicitly authorized after DeepSeek routing/quota failures. **Research only**: primary docs, upstream source, standard-library parsing of the upstream example cape, and read-only inspection of `scripts/build.py`. No new agents, artwork, installations, helpers, or live theme changes. Only the two assigned documentation files were written in the project.

## Critical implementation result

1. **FAIL at inspected `scripts/build.py` snapshot:** cape root uses `CapeIdentifier` and omits `Version`. Change the former to **`Identifier`** and add **`Version: 2.0`**. Mousecape rejects a library lacking Identifier; without Version, its per-cursor version check skips the cursors. `MinimumVersion` alone is insufficient. Parent implementation can change after this review; this is not a claim about subsequently rebuilt files. [M1, M2]
2. **PASS, source schema:** numeric `FrameCount`, `FrameDuration`, `HotSpotX/Y`, `PointsWide/High`, plus `Representations` as an array of plist **data** objects containing image bytes. PNG vertical strips are appropriate. Hotspots and extents are logical points, **per frame**, not scaled pixels or total sheet height. [M2, M3, M4]
3. **PASS, format inspection:** DIB32 CUR embedded in every ANI frame, `AF_ICON | AF_SEQUENCE = 3`, identity `seq `, 20 frames and 50 ms delays is structurally consistent with inspected ANI implementations. **50 ms = 3 jiffies**, not 50 jiffies. Runtime multi-DPI selection/animation on Windows remains NOT TESTED. [W1–W4]
4. **PASS, source schema:** Xcursor little-endian packed **premultiplied ARGB**, nominal size per TOC/image chunk, one chunk per size/frame. Namespaced `harmony-<role>` real files plus standard aliases avoid the arrow-versus-CSS-`pointer` conflict. Native loader and desktop checks remain NOT TESTED. [L1–L5]
5. A valid cape does **not** establish recent macOS support. Prefer documenting optional MaCursor conversion; preserve a static cape fallback, but do not claim that fallback fixes OS/private API problems. [M5–M9]

## 1. Mousecape cape 2.0 — actual schema

Mousecape reads a property-list dictionary from file/URL. Emit XML plist with base64-encoded `<data>` image contents, using plist serialization rather than raw string interpolation. Do not encode Representations as file paths, string data URLs, dictionaries keyed by scale, or individual animation frames. [M2, M3]

### Root dictionary

| Exact key | Type / recommended value | Actual source role |
|---|---|---|
| `Identifier` | string, e.g. `org.harmonycursor.dark` | Theme identity; **required by library parser**. No `CapeIdentifier` key exists. |
| `Version` | number, `2.0` | Format version passed to every cursor parser; it accepts `version >= 2.0`. |
| `MinimumVersion` | number, `2.0` | Reader rejects minimum > its parser version 2.0. |
| `CapeName` | string | Human-readable theme name. |
| `CapeVersion` | number, `1.0` | Theme revision, **not file format version**. |
| `Author` | string | Author metadata. |
| `Cloud` | boolean, `false` | Metadata; no cloud upload operation implied by the schema. |
| `HiDPI` | boolean, `true` | Theme HiDPI metadata. Does not create image representations. |
| `Cursors` | dictionary: exact role identifier → cursor dictionary | Parser sets each cursor's identifier from this dictionary key. |

The complete recommended producer shape, schematic rather than executable:

```text
{
  Identifier: "org.harmonycursor.dark",
  Version: 2.0, MinimumVersion: 2.0,
  CapeName: "Harmony Cursor — Dark", CapeVersion: 1.0,
  Author: "Harmony Cursor contributors", Cloud: false, HiDPI: true,
  Cursors: {
    "com.apple.coregraphics.Arrow": {
      FrameCount: 1, FrameDuration: 1.0,
      HotSpotX: <logical-point x>, HotSpotY: <logical-point y>,
      PointsWide: 32.0, PointsHigh: 32.0,
      Representations: [<PNG bytes at 1x>, <PNG bytes at 2x>, ...]
    }
  }
}
```

Mousecape's writer emits all nine root keys above. Its library parser formally insists on Identifier and rejects excessive MinimumVersion, but weak missing-field handling is **not** a reason to omit other producer keys. [M1–M3]

### Per-cursor geometry, representations and animation

- `FrameCount`: positive integer. For animation use the same count across representations; static use 1.
- `FrameDuration`: seconds **per frame**, uniform across all frames/scales. Use `0.05` for 50 ms; for static use `1.0`, matching upstream default/example. An ANI rate/sequence is not preserved as variable cape frame timings without expansion/resampling.
- `PointsWide = W`, `PointsHigh = H`: logical cursor width and height **of one frame**. Non-square extents are allowed by Mousecape's model/example.
- `HotSpotX = hx`, `HotSpotY = hy`: logical-point click coordinates. The expected scaling is pixel hotspot `(hx*s, hy*s)` for representation scale `s`. Keep `0 <= hx < W`, `0 <= hy < H`; one hotspot applies to every animation frame.
- A representation at scale `s` is an entire strip of pixel dimensions **`(W*s) × (H*s*FrameCount)`**. Stack frame 0 at the top and traverse downward. Do not store the full strip height as PointsHigh. A 32-point square, 20-frame, 2× strip is **64 × 1280 pixels**, FrameCount 20, PointsHigh 32.
- Scale is inferred from **`pixelsWide / PointsWide`**, not array index or an explicit scale key. Mousecape's `cursorScaleForScale` truncates scale to an integer before multiplying by 100, so stick to distinct integral scales. Keep representations' dimensions consistent and avoid duplicates at the same inferred scale.
- Original reader accepts image bytes using `NSBitmapImageRep initWithData:`. Its comments/example use PNG, while current source writer uses TIFF/LZW. **PNG is the portable producer choice**, not a restriction that all other bytes are invalid.
- Mousecape's preset editor observes **1×, 2×, 5×, 10×**. With W=H=32 these are **32,64,160,320** pixels. Current Harmony snapshot emits **32,64,128,256**: valid integer scales **1×,2×,4×,8×** at parser level, but 4×/8× are not the named editor preset slots. Do not report that as an invalid plist. If only ≤256 assets are available, 1×/2×/5× can be emitted without a 10× rep; each cursor may have a different rep count. [M3, M4, M6]

**Upstream example check — PASS:** parsed the official `com.maxrudberg.svanslosbluehazard.cape` using Python `plistlib`; read PNG IHDR dimensions with `struct`, without launching Mousecape. Root has Identifier/Version/MinimumVersion = correct keys/2.0. Arrow: PointsWide 20, PointsHigh 24; 20×24,40×48,100×120,200×240 reps = 1×/2×/5×/10×. Wait: PointsWide 28, PointsHigh 40, FrameCount 15, FrameDuration ≈0.03; 28×600,56×1200,280×6000 reps. This directly establishes non-square logical geometry and vertical stacking, not runtime playback. [M4]

### Exact role identifiers

The names below come from original Mousecape `cursorMap()` and current MaCursor definitions. **The dictionary keys are identifiers, not labels such as `Arrow`, `pointer`, or Windows role names.** [M1, M6]

| Harmony semantic role | Exact source-backed key(s) | Caveat |
|---|---|---|
| Normal arrow / Harmony `pointer` artwork | `com.apple.coregraphics.Arrow` | Also provide `com.apple.coregraphics.ArrowS` for macOS 26-family compatibility; current MaCursor synthesizes it. |
| Text | `com.apple.coregraphics.IBeam`, `com.apple.coregraphics.IBeamXOR` | S variant `com.apple.coregraphics.IBeamS`; `com.apple.cursor.26` is horizontal IBeam / vertical-text slot, not ordinary text. |
| Link hand | `com.apple.cursor.13` (Pointing) | Original `.2` is **Link/Alias**, not a synonym that should blindly receive pointing-hand artwork. MaCursor maps `.13` to `com.apple.coregraphics.PointingHand`. |
| Alias / shortcut drag | `com.apple.coregraphics.Alias`, `com.apple.cursor.2` | Distinct from pointing hand. |
| Unavailable | `com.apple.cursor.3` | Forbidden. |
| Busy / progress-family spinner | `com.apple.cursor.4` | Original map labels Busy; MaCursor also aliases it to coregraphics.Wait. |
| Wait | `com.apple.coregraphics.Wait` | Same family as `.4` in modern consumer alias handling; cannot promise two distinct OS slots for busy/wait/progress artwork. |
| Copy drag | `com.apple.coregraphics.Copy`, `com.apple.cursor.5` | Separate from busy/working-in-background. |
| Precision | `com.apple.cursor.7`, `com.apple.cursor.8` | `.20` is **Cell XOR**, not unconditionally the same semantic role. |
| Grab | `com.apple.cursor.12` | Open hand; modern alias `com.apple.coregraphics.OpenHand`. |
| Grabbing | `com.apple.cursor.11` | Closed hand; modern alias `com.apple.coregraphics.ClosedHand`. |
| Move / all-direction resize | `com.apple.coregraphics.Move`, `com.apple.cursor.39` | Original `.39` label Resize Square; current consumer connects the family. |
| Horizontal resize | `com.apple.cursor.19` | Resize W-E; also window family `.28` (Window E-W). |
| Vertical resize | `com.apple.cursor.23` | Resize N-S; also window family `.32` (Window N-S). |
| NE–SW resize | `com.apple.cursor.30` | Window NE-SW. |
| NW–SE resize | `com.apple.cursor.34` | Window NW-SE. |
| Help | `com.apple.cursor.40` | Help; modern alias `com.apple.coregraphics.Help`. |
| Scroll | No separate one-to-one key in original map | Move/all-scroll fallback is a product mapping choice, not a cape format role. |
| Working-in-background / background animation | No distinct general AppStarting key in original map | Choose an explicitly documented fallback; do not appropriate `.5` Copy Drag. |

Additional exact directional window keys: `.27` E, `.29` NE, `.31` N, `.33` NW, `.35` SE, `.36` S, `.37` SW, `.38` W. One-sided resize keys: `.17` W, `.18` E, `.21` N, `.22` S. `.24` context menu, `.25` Poof, `.41` Cell, `.42/.43` zoom in/out. Use the full prefix `com.apple.cursor.` on every numeric key. [M1]

Correction to the initial quick message: `.2` is source-labeled **Link**, but is paired with **Alias** by current MaCursor; `.13` is the actual Pointing Hand key. Use `.13` for Harmony's link-select artwork and preserve that semantic distinction. [M6]

## 2. MaCursor conversion and current macOS support

**PASS, source inspection:** `.cape` is accepted by **File → Convert Theme…**, not merely by pretending it is MaCursor's native format. `ThemeImporter` reads Cursors, CapeName/ThemeName/Identifier and Author/Creator, crops top-down frames and scales point hotspots. It accepts up to **128 imported frames**, but `CursorThemeWriter` emits at most **24**, resampling excess frames. Writer normalizes output to **32/64/160/320** sizes, adds missing S variants in `ThemeConversion`, and writes a **different root**:

```text
ThemeName: string, ThemeVersion: number, Creator: string,
Identifier: string, UUID: string, HiDPI: bool, Cursors: dictionary
```

Per-cursor fields remain FrameCount/Duration, HotSpotX/Y, PointsWide/High, Representations. Current writer standardizes point size to 32 and square strips. A correct 20×50 ms cape fits the current output frame limit. Non-square inputs and nonstandard representations can be normalized; distinct per-frame hotspots cannot survive as independent macOS hotspots. [M5, M6]

**NOT TESTED, runtime:** MaCursor README advertises macOS **13+**, Intel + Apple Silicon universal releases, signing/notarization, and macOS **26/27** support. Do not promote these project claims into our verified OS matrix. Current source has explicit 26+ handling and S aliases; inspect the chosen published release too before claiming its converter matches current HEAD. [M7]

**Known limitations, source/report evidence (not reproduced):**

- Mousecape README still says 10.8+ but latest GitHub release is 1813 (2020), with later source changes in 2024. Reports [#287](https://github.com/alexzielenski/Mousecape/issues/287), [#283](https://github.com/alexzielenski/Mousecape/issues/283), [#272](https://github.com/alexzielenski/Mousecape/issues/272) describe macOS 26 missing aliases, partial replacement and 26.1 reset. [#225](https://github.com/alexzielenski/Mousecape/issues/225) reports native ARM64 animation vs Rosetta differences. These reports do not prove all hosts fail, or that all hosts are fixed by aliases. [M8]
- MaCursor troubleshooting documents pointer fill/outline accessibility color overrides, custom CSS/artwork/game cursors that are not system theme cursors, and secure surfaces with system cursors. Treat those as consumer-documented limits, not tests conducted here. IBeamXOR matters for dark editor text cursors. [M9]
- Persistence across login/user switches uses an external consumer's helper. **Harmony must not install or start it**. Deliver capes, optional-consumer instructions, and honest test status; no bundled services. A static cape only avoids animation as a variable, not private API/replacement regressions.

## 3. Windows CUR, ANI and installation safety

### CUR byte layout

Actual on-disk CUR sources agree on little-endian header **`<HHH>` = reserved 0, type 2, image count**, then that many **16-byte `<BBBBHHII>` directory entries**: width byte, height byte, palette count, reserved byte, hotspot x WORD, hotspot y WORD, payload byte length DWORD, absolute payload offset DWORD. Width/height byte zero means **256**, not zero pixels. Validate dimensions 1..256, hotspots strictly inside each image, directory count equal to payload count, and every offset/range inside the file. Unlike ICO, the two WORDs are **hotspots**, not planes/bpp. [W3, W4]

Microsoft documents DIB XOR pixels followed by a 1-bit AND mask, and says PNG-compressed RT_ICON/RT_CURSOR resources are supported since **Vista**. This is not proof of uniform PNG-in-ANI behavior across APIs/apps. [W1]

For Harmony's conservative DIB32 payload:

- No 14-byte BMP file header. Begin at 40-byte `BITMAPINFOHEADER` (`BI_RGB`, planes 1, bit count 32, width W, height **2H** for XOR+AND).
- Write XOR rows bottom-up in BGRA order; retain **straight RGBA color values** in this file representation rather than applying the Linux premultiplication step.
- Then AND rows bottom-up, padded to DWORD width: **`((W+31)//32)*4` bytes/row**. Most-significant bit is the leftmost pixel; bit 1 for fully transparent pixels, 0 for visible pixels. Include a real AND mask rather than assuming all consumers ignore it with alpha.
- All 13 resolution variants ≤256 can reside in each CUR. Their directory entry hotspots are independently pixel-scaled. Container validity does not prove Windows chooses a particular representation at a given desktop setting.

Source checks on Harmony snapshot: `dib()` flips rows, emits doubled DIB height and padded AND rows; `cur()` emits multi-image directory/hotspots. **PASS for inspected structure**, not a native LoadImage test. [W1, W3, local snapshot]

### ANI byte layout and 20×50 ms plan

Microsoft establishes ANI = RIFF and defines chunk-size/padding rules. The detailed ANI fields below come from corroborated actual source implementations; a complete current Microsoft-published ANI field spec was **not located**. [W1–W4]

```text
RIFF <DWORD file_length_minus_8> ACON
  anih <DWORD 36>
    <9 DWORDs: cbSizeOf=36, cFrames, cSteps, cx, cy,
               cBitCount, cPlanes, JifRate, flags>
  rate <DWORD 4*cSteps> <cSteps DWORD jiffy delays>       [optional]
  seq␠ <DWORD 4*cSteps> <cSteps DWORD frame indices>     [when AF_SEQUENCE]
  LIST <DWORD payload_length> fram
    icon <DWORD CUR_length> <complete CUR file> [word pad]
    ... one icon chunk for each stored frame
```

- `AF_ICON=1`: icon/CUR container frames; `AF_SEQUENCE=2`: sequence indices present. For flags **3**, emit `seq ` with trailing space in its FOURCC; identity order `0..19` is fine.
- For no sequence flag, stored-frame order is used; cFrames/cSteps must then describe a coherent sequence. With reused frames, cSteps need not equal cFrames and every seq index must be in range.
- `cx=cy=0` delegates dimensions to CUR images. Inspected writers vary between 0 and 32/1 for cBitCount/cPlanes; Harmony's 32/1 matches win2xcur output.
- Jiffy is **1/60 second**. 50 ms = exactly **3 jiffies**. cFrames=cSteps=20, JifRate=3, optional `rate` entries all 3 → nominal cycle **1 second**. Never write millisecond values directly into these DWORDs.
- A frame's `icon` payload can be a **multi-image CUR**, not necessarily a single bitmap/image. Both win2xcur and the inspected browser tool preserve multiple CUR images per frame; MaCursor also parses CUR directories. This is corroborated container/parser support, not Windows DPI/runtime certification.
- Every odd chunk payload gets a pad byte that is **not included in that chunk's size**. LIST/RIFF sizes include their form FOURCC and contained chunks (including child pads); RIFF size excludes its own first 8 bytes. Optional unknown chunks must be skipped with the same padding rules.

**PNG risk:** win2xcur and the browser writer emit PNG into ANI's CUR payloads, while CursorCreate deliberately avoids it for compatibility. Neither observation is a substitute for Windows tests. DIB32 is the conservative choice here; do not state “Windows cannot use PNG CUR” or “all PNG ANI always work.” [W3, W4, W5]

### User-safe scheme registration, not activation

**PASS, documented safety design; installation NOT TESTED.** Cursor assets are not drivers; no service, driver, startup entry, executable download, `RunPreSetupCommands`, or immediate `SPI_SETCURSORS` is needed.

- INF `[DefaultInstall]` should only reference **CopyFiles** and **AddReg**. `[DestinationDirs]` numeric DIRID **10** means Windows/SystemRoot, so copying to `10,"Cursors\\Harmony-Cursor"` may require elevation. Do not label classic Explorer Install “no-admin”. **HKCU registration does not make system-directory copying unprivileged.**
- Add **only a uniquely named value** under `HKCU,"Control Panel\Cursors\Schemes"` (or explicitly documented machine-wide scheme catalogue under HKLM), using a **REG_SZ** comma-separated role list. Flags omitted/`0x00000000` mean REG_SZ. **`0x00010000` is REG_MULTI_SZ** and is the wrong choice for that single scheme string.
- Fixed slot order: **Arrow, Help, AppStarting, Wait, Crosshair, IBeam, NWPen, No, SizeNS, SizeWE, SizeNWSE, SizeNESW, SizeAll, UpArrow, Hand, Pin, Person**. Last two extend the historical 15-role list. Preserve empty positions for missing roles; never append nonstandard grab/pan/zoom entries into this positional string. Slot order is corroborated actual theme/parser sources, not a located Microsoft normative registry-schema document.
- Do **not** overwrite `HKCU\Control Panel\Cursors` active role values, its default value, CursorBaseSize, accessibility configuration, or call SPI_SETCURSORS. Users choose the new named scheme through Mouse Properties when they wish.
- Per-user alternative: manually copy to the user's LocalAppData and register only the named scheme, without activation. win2xcur's user INF demonstrates DIRID **16410 = 0x4000 + CSIDL_APPDATA(0x1a)**, roaming AppData; it is **not** LocalAppData. This does not guarantee elevation-free Explorer installation. If a genuinely no-admin path is required, avoid promising it for right-click INF; document manual per-user placement/selection instead.
- Keep theme name/path characters fixed or validate/escape INF quotes, commas, percent substitution and traversal. Do not delete stock files or existing user schemes; uninstall should target only Harmony's owned files/named value, and warn if it is still selected.
- Elevated installation under alternate credentials can refer to a different HKCU. Do not imply per-user scheme registration necessarily applies to the original non-admin user in that scenario.

[W6–W10]. rbagas's live installer is explicitly outside this scope; no installer was run here.

## 4. Linux Xcursor, aliases and desktop/Wayland compatibility

### Binary model

All scalar fields are little-endian CARD32. Header **16 bytes**: magic bytes **`Xcur`** (`0x72756358` packed LE), header length 16, file version **0x00010000**, number of TOC entries. Each TOC is **12 bytes**: type, subtype, absolute offset. Image type **0xfffd0002**, subtype = nominal size. Each image chunk is **36-byte `<9I>`**: header length, type, subtype, image version 1, pixel width, height, xhot, yhot, delay milliseconds, followed by width×height CARD32 pixels. [L1]

- Pixels are **premultiplied packed ARGB**: `A<<24 | Rpremul<<16 | Gpremul<<8 | Bpremul`. Little-endian byte order is BGRA. For straight input channel C use rounded **`(C*A+127)//255`**; transparent RGB becomes zero. Never write straight BGRA merely because channel order matches. xcursorgen's actual `premultiply_data` and Mutter's `COGL_PIXEL_FORMAT_BGRA_8888_PRE` establish this. [L2, L4]
- Width and height can differ; keep dimensions positive and ≤0x7fff. Choose hotspot strictly **inside** the image, despite old manual wording “less than or equal”: Render requires a point within source. Do not bake CursorCreate's square-header bug into a validator.
- Nominal size is selection metadata and need not equal actual bitmap width. For Harmony square images using nominal size equal to edge size is coherent; do not indiscriminately apply CursorCreate's 3/4 factor.
- Multiple chunks at one nominal size are the animation sequence, in TOC order, with per-frame millisecond delays. Different nominal sizes are alternative representations, **not animation frames of a single mixed-size sequence**. Group by nominal size in tests.
- xcursorgen config line is **`<nominal-size> <xhot> <yhot> <PNG-file> [<ms-delay>]`**; repeat the same nominal size with all frame PNGs to animate. It converts PNG straight alpha to the required premultiplication. A native libXcursor parse is a useful independent validation even when a custom exporter is retained. [L1, L2]

### Files, names and alias collision

Place files under `<theme>/cursors/` and an `index.theme` with `[Icon Theme]`, Name/Comment and optional Inherits/Example. Inherit Breeze/Adwaita for unmapped shapes; inherited availability is distribution-specific, not guaranteed. Legacy `~/.icons` is in Xcursor documentation; modern per-user XDG icon directories are used by desktop tooling. Do not change `~/.icons/default`, environment or desktop settings during build/review. [L1, L3]

Use **`harmony-<role>` canonical filenames** and **relative same-directory symlinks** for aliases. In particular, Linux/CSS **`pointer` means pointing/link hand**, while Harmony's artwork ID `pointer` means ordinary arrow. Do not create the ordinary arrow as real `cursors/pointer` and then attempt to alias `pointer` to link: it can be wrong or clobber another asset. Typical alias groups:

| Semantic role | CSS / modern aliases | Legacy X11/Qt aliases worth preserving |
|---|---|---|
| Arrow | `default` | `left_ptr`, `arrow`, `top_left_arrow` |
| Link hand | **`pointer`** | `hand`, `hand1`, `hand2`, `pointing_hand` |
| Text | `text` | `xterm`, `ibeam` |
| Help | `help` | `question_arrow`, `left_ptr_help`, `whats_this` |
| Progress | `progress` | `left_ptr_watch`, `half-busy` |
| Wait | `wait` | `watch` |
| Unavailable | `not-allowed`, `no-drop` | `crossed_circle`, `crossed-circle`, `forbidden`, `dnd-none` |
| Precision | `crosshair` | `cross`, `tcross` |
| Grab / grabbing | `grab` / `grabbing` | `openhand` / `closedhand` |
| Move / scroll | `move`, `all-scroll` | `fleur`, `size_all`, `dnd-move` |
| Horizontal | `ew-resize`, `col-resize`, `e-resize`, `w-resize` | `size_hor`, `h_double_arrow`, `sb_h_double_arrow`, `split_h` |
| Vertical | `ns-resize`, `row-resize`, `n-resize`, `s-resize` | `size_ver`, `v_double_arrow`, `sb_v_double_arrow`, `split_v` |
| NE–SW | `nesw-resize`, `ne-resize`, `sw-resize` | `size_bdiag`, `fd_double_arrow`, `bottom_left_corner`, `top_right_corner` |
| NW–SE | `nwse-resize`, `nw-resize`, `se-resize` | `size_fdiag`, `bd_double_arrow`, `bottom_right_corner`, `top_left_corner` |

Legacy toolkit naming is inconsistent; verify diagonal geometry rather than inferring from the label alone. KDE's source explicitly lists nonstandard Qt names and bitmap-hash alternatives; include those aliases when intended, without mapping one alias to two real files. Mutter tries modern role name first and legacy fallback second, so a wrong modern `pointer` file wins over correct hand aliases. [L3, L4]

### KDE, GNOME, Wayland

- **PASS, source inspection:** KDE cursor-theme code reads index.theme metadata, enumerates sizes from **left_ptr**, and knows Qt/bitmap aliases. GNOME owns gsettings `org.gnome.desktop.interface` cursor-theme/cursor-size; its schema's historic X-server description alone is not proof that it cannot work on Wayland. Mutter's actual current Xcursor loader demonstrates compositor-side theme loading, scaled size selection, premultiplied upload and animated-frame timing. [L3, L4]
- Wayland is **not a universal cursor-theme installer**. The cursor-shape protocol lets a client request enum shapes; `pointer` is a link/interactive hand and `default` is the ordinary cursor. Compositors resolve that request. Other clients can still supply their own surface via wl_pointer.set_cursor, so not every client obeys the same theme/configuration. [L5]
- Fractional scaling, mixed-DPI monitors, hardware-cursor limits/fallbacks, Xwayland, Electron and sandboxed app visibility need actual desktop tests. A correct Xcursor file and 13 sizes do not certify all these environments. No global environment files or compositor reloads are justified by this research-only task.

## 5. Honest validation matrix / next test gates

| Check | Agent D status | Evidence / required next step |
|---|---|---|
| Original cape root/per-cursor schema | **PASS** | Read original parser/constants/writer and parsed official sample plist/PNG IHDR. |
| Harmony cape root at `build.py` read snapshot | **FAIL** | CapeIdentifier vs Identifier; missing Version. Parent must fix and rebuild; later state is not certified here. |
| 1×/2×/4×/8× PNG strips | **PASS (parser geometry)** | Integral-scale decoder accepts them; preset editor portability caveat, not a binary invalidity. |
| MaCursor cape conversion/24-frame writer | **PASS (source)** | Explicit converter, metadata/strip decoder and output writer inspected. |
| Windows DIB CUR/ANI planned structure | **PASS (source)** | Local writer inspected against independent format implementations and Microsoft DIB/RIFF docs. |
| Multi-image ANI DPI selection / 20×50 ms native playback | **NOT TESTED** | LoadImage/LoadCursorFromFile and visual playback on intended Windows 10/11 releases, including >100% DPI and selected scheme. |
| INF syntax/type/scope design | **PASS (source rules), runtime NOT TESTED** | REG_SZ, positional list, copy+named registration only; inspect generated INF independently before a user installs it. |
| Linux packed premultiplication / chunk layout plan | **PASS (source)** | Local writer and xcursorgen/Mutter format match inspected. |
| Generated Linux native loader validation | **NOT TESTED by D** | Parent's planned native libXcursor test must record actual file sizes/counts/hotspots/delays; do not inherit PASS without its output. |
| Linux alias collision prevention | **PASS (design only)** | Namespaced canonicals avoid arrow/hand conflict; generated alias graph still needs uniqueness, target and no-escape checks. |
| GNOME/KDE X11/Wayland, fractional scale | **NOT TESTED** | Real desktop sessions required; source confirms mechanisms, not this theme on every desktop. |
| Mousecape / MaCursor on macOS 13/14/15/26/27, Intel/ARM64 | **NOT TESTED** | Import, role coverage, strip order, animation while stationary, Retina/non-Retina and reset behavior on actual intended versions. |
| Helper/install/persistence | **NOT TESTED / intentionally not run** | No helper/service was installed; no settings changed. |

Asset-only tests should reject invalid hotspot ranges, mismatched rep dimensions, duplicate scale keys/aliases, corrupt offsets/padding, and wrong premultiplication (include a semi-transparent colored pixel). For the 20-frame plan, assert 20 frames **per nominal size**, 50 ms Linux delay, 3-jiffy Windows delay, 0.05-second cape duration and 1-second cycle. A self-written parser round trip alone cannot detect the same bug in writer and reader; use native loaders or independent implementations as a second check.

## Primary source references

### macOS implementation owners

- **M1:** [Mousecape MCDefs.m constants and role map](https://github.com/alexzielenski/Mousecape/blob/184f87b5d8ba52e0529f0ca8a7bd15b25b101358/Mousecape/mousecloak/MCDefs.m).
- **M2:** [Mousecape MCCursorLibrary.m root parser/writer](https://github.com/alexzielenski/Mousecape/blob/184f87b5d8ba52e0529f0ca8a7bd15b25b101358/Mousecape/Mousecape/src/models/MCCursorLibrary.m).
- **M3:** [Mousecape MCCursor.m cursor parser, representation scale, compose frames](https://github.com/alexzielenski/Mousecape/blob/184f87b5d8ba52e0529f0ca8a7bd15b25b101358/Mousecape/Mousecape/src/models/MCCursor.m); [README vertical animation instructions](https://github.com/alexzielenski/Mousecape/blob/184f87b5d8ba52e0529f0ca8a7bd15b25b101358/README.md).
- **M4:** [Mousecape official example cape](https://github.com/alexzielenski/Mousecape/blob/184f87b5d8ba52e0529f0ca8a7bd15b25b101358/Mousecape/com.maxrudberg.svanslosbluehazard.cape).
- **M5:** [MaCursor ThemeImporter](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/MaCursor/SwiftUI/Services/ThemeImporter.swift); [ThemeConversion S-variant synthesis](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/MaCursor/SwiftUI/Services/ThemeConversion.swift).
- **M6:** [MaCursor MACCursorDefinitions role map/limits/aliases](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/CursorEngine/MACCursorDefinitions.swift); [RoleMapper's distinct pointing-hand and alias mapping](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/MaCursor/SwiftUI/Services/RoleMapper.swift); [CursorThemeWriter sizes/schema/frame cap](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/MaCursor/SwiftUI/Services/CursorThemeWriter.swift).
- **M7:** [MaCursor requirements and claimed support](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/README.md); [v2.8.5 release](https://github.com/writronic/MaCursor/releases/tag/v2.8.5).
- **M8:** Mousecape [1813 release](https://github.com/alexzielenski/Mousecape/releases/tag/1813), [26 regression report](https://github.com/alexzielenski/Mousecape/issues/287), [26.1 reset report](https://github.com/alexzielenski/Mousecape/issues/283), [Tahoe report](https://github.com/alexzielenski/Mousecape/issues/272), [ARM64 animation report](https://github.com/alexzielenski/Mousecape/issues/225).
- **M9:** [MaCursor troubleshooting / documented exclusions](https://github.com/writronic/MaCursor/blob/597574c53fce66caf032b8417306513a85f93842/docs/troubleshooting.md).

### Microsoft docs and actual CUR/ANI implementations

- **W1:** Microsoft [Resource File Formats](https://learn.microsoft.com/en-us/windows/win32/menurc/resource-file-formats) and [CURSOR resource](https://learn.microsoft.com/en-us/windows/win32/menurc/cursor-resource); [historical icon/DIB structure](https://learn.microsoft.com/en-us/previous-versions/ms997538(v=msdn.10)).
- **W2:** Microsoft [RIFF sizes and word padding](https://learn.microsoft.com/en-us/windows/win32/xaudio2/resource-interchange-file-format--riff-).
- **W3:** win2xcur [CUR parser](https://github.com/quantum5/win2xcur/blob/a4c5b475e977b69e45d3908f76f32bfc503f1214/win2xcur/parser/cur.py), [ANI parser](https://github.com/quantum5/win2xcur/blob/a4c5b475e977b69e45d3908f76f32bfc503f1214/win2xcur/parser/ani.py), [Windows writer](https://github.com/quantum5/win2xcur/blob/a4c5b475e977b69e45d3908f76f32bfc503f1214/win2xcur/writer/windows.py).
- **W4:** cursor-creator [CUR writer](https://github.com/pyrefyre64/cursor-creator/blob/2ad301d1a9cde2dab0620bcd853b349da0e1880c/src/lib/writers/curWriter.js), [ANI writer](https://github.com/pyrefyre64/cursor-creator/blob/2ad301d1a9cde2dab0620bcd853b349da0e1880c/src/lib/writers/aniWriter.js).
- **W5:** [CursorCreate DIB encoder and ANI compatibility rationale](https://github.com/isaacrobinson2000/CursorCreate/blob/248a0863a4ef69cf32d608a661f1d97cd59afe32/CursorCreate/lib/cur_format.py).
- **W6:** Microsoft [DefaultInstall](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-defaultinstall-section), [CopyFiles](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-copyfiles-directive).
- **W7:** Microsoft [AddReg types and operations](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-addreg-directive).
- **W8:** Microsoft [DestinationDirs](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-destinationdirs-section), [DIRID rules](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/using-dirids).
- **W9:** [win2xcur INF producer](https://github.com/quantum5/win2xcur/blob/a4c5b475e977b69e45d3908f76f32bfc503f1214/win2xcur/writer/inf.py), [17-role ordering](https://github.com/quantum5/win2xcur/blob/a4c5b475e977b69e45d3908f76f32bfc503f1214/win2xcur/theme.py), [INF parser](https://github.com/quantum5/win2xcur/blob/a4c5b475e977b69e45d3908f76f32bfc503f1214/win2xcur/parser/inf.py).
- **W10:** [cursor-creator INF type defect](https://github.com/pyrefyre64/cursor-creator/blob/2ad301d1a9cde2dab0620bcd853b349da0e1880c/src/lib/exporters/windowsExporter.js); [rbagas installer live SPI_SETCURSORS behavior](https://github.com/rbagas/apple-cursor-schemes/blob/e47a2af02086d4e3b6cf7efbae6087407ae75af4/install.ps1).

### Linux/Wayland owners

- **L1:** X.Org [Xcursor binary schema, nominal-size/animation/theme behavior](https://www.x.org/releases/X11R7.7/doc/man/man3/Xcursor.3.xhtml); [libXcursor file.c](https://gitlab.freedesktop.org/xorg/lib/libxcursor/-/blob/master/src/file.c).
- **L2:** [xcursorgen manual](https://www.x.org/releases/X11R7.7/doc/man/man1/xcursorgen.1.xhtml), [current premultiply_data source](https://gitlab.freedesktop.org/xorg/app/xcursorgen/-/blob/master/xcursorgen.c); [Render cursor hotspot requirement](https://www.x.org/releases/X11R7.7/doc/renderproto/renderproto.txt).
- **L3:** KDE [theme metadata, left_ptr sizing, Qt/bitmap aliases](https://invent.kde.org/plasma/plasma-workspace/-/blob/master/kcms/cursortheme/xcursor/xcursortheme.cpp); [cursor-theme settings schema](https://invent.kde.org/plasma/plasma-workspace/-/blob/master/kcms/cursortheme/cursorthemesettings.kcfg).
- **L4:** GNOME [desktop schema](https://github.com/GNOME/gsettings-desktop-schemas/blob/master/schemas/org.gnome.desktop.interface.gschema.xml.in), [Mutter actual loader / BGRA_PRE / animation](https://github.com/GNOME/mutter/blob/main/src/backends/meta-cursor-xcursor.c).
- **L5:** Wayland [cursor-shape protocol XML](https://gitlab.freedesktop.org/wayland/wayland-protocols/-/blob/main/staging/cursor-shape/cursor-shape-v1.xml), read through [official file API](https://gitlab.freedesktop.org/api/v4/projects/2891/repository/files/staging%2Fcursor-shape%2Fcursor-shape-v1.xml/raw?ref=main) when raw webpage was blocked.

Licenses and maintenance evidence for all six candidates: [../tool-research.md](../tool-research.md).

**Skipped / risk:** no generated-asset, native OS, compositor or installer execution by Agent D. Private macOS API behavior, Windows PNG-in-ANI/DPI behavior, consumer-release parity and real Linux desktop rendering remain unverified; do not publish a runtime PASS from these source checks.
