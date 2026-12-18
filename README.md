# Harmony Cursor — Dark Edition

**0.9.0-rc2 — installable release candidate, not universal OS certification.**

Real, editable vector-derived cursor files: **18 reference states + 8
supplemental OS roles**, **14 individually rendered resolutions**, and **3
native animations**. No cropped screenshot symbol is used as a cursor image.
No installer, service or theme activation runs during the build.

![Asset overview](previews/overview/Harmony-Cursor-Preview.png)

## Every shape

All 26 roles, rendered at 256 px from their SVG master.

| ![](previews/individual/pointer/transparent.png) | ![](previews/individual/help/transparent.png) | ![](previews/individual/text/transparent.png) | ![](previews/individual/precision/transparent.png) | ![](previews/individual/unavailable/transparent.png) |
|:-:|:-:|:-:|:-:|:-:|
| **Pointer**<br>`pointer` | **Help**<br>`help` | **Text**<br>`text` | **Precision**<br>`precision` | **Unavailable**<br>`unavailable` |

| ![](previews/individual/background/transparent.png) | ![](previews/individual/busy/transparent.png) | ![](previews/individual/progress/transparent.png) | ![](previews/individual/wait/transparent.png) | ![](previews/individual/move/transparent.png) |
|:-:|:-:|:-:|:-:|:-:|
| **Background**<br>`background` | **Busy**<br>`busy` | **Progress**<br>`progress` | **Wait (hourglass)**<br>`wait` | **Move**<br>`move` |

| ![](previews/individual/vertical-resize/transparent.png) | ![](previews/individual/horizontal-resize/transparent.png) | ![](previews/individual/nw-se-resize/transparent.png) | ![](previews/individual/ne-sw-resize/transparent.png) | ![](previews/individual/scroll/transparent.png) |
|:-:|:-:|:-:|:-:|:-:|
| **Vertical Resize**<br>`vertical-resize` | **Horizontal Resize**<br>`horizontal-resize` | **NW–SE Resize**<br>`nw-se-resize` | **NE–SW Resize**<br>`ne-sw-resize` | **Scroll**<br>`scroll` |

| ![](previews/individual/link/transparent.png) | ![](previews/individual/grabbing/transparent.png) | ![](previews/individual/grab/transparent.png) | ![](previews/individual/alternate/transparent.png) | ![](previews/individual/handwriting/transparent.png) |
|:-:|:-:|:-:|:-:|:-:|
| **Link**<br>`link` | **Grabbing**<br>`grabbing` | **Grab**<br>`grab` | **Alternate Select**<br>`alternate` | **Handwriting**<br>`handwriting` |

| ![](previews/individual/location/transparent.png) | ![](previews/individual/person/transparent.png) | ![](previews/individual/context-menu/transparent.png) | ![](previews/individual/copy/transparent.png) | ![](previews/individual/alias/transparent.png) |
|:-:|:-:|:-:|:-:|:-:|
| **Location Select**<br>`location` | **Person Select**<br>`person` | **Context Menu**<br>`context-menu` | **Copy**<br>`copy` | **Alias**<br>`alias` |

| ![](previews/individual/vertical-text/transparent.png) |
|:-:|
| **Vertical Text**<br>`vertical-text` |

Animated roles (Busy, Background, Progress): 20 frames × 50 ms.

| ![](previews/animated/busy.gif) | ![](previews/animated/background.gif) | ![](previews/animated/progress.gif) |
|:-:|:-:|:-:|
| **Busy**<br>`busy` | **Background**<br>`background` | **Progress**<br>`progress` |

At real size (16–56 px), with hotspot markers per role in
`previews/individual/<role>/hotspot.png`:

![Actual size, dark](previews/actual-size/16-56-dark.png)

## Packages

Prebuilt archives are attached to [Releases](../../releases); they are generated
artifacts and are not committed to Git.

| Release | Contents |
|---|---|
| `Harmony-Cursor-Windows.zip` | 26 multi-resolution CURs, 3 ANIs, user-local scheme registration, INF and instructions |
| `Harmony-Cursor-Linux.tar.gz` | Xcursor theme, standard CSS/X11/Qt aliases, index.theme and instructions |
| `Harmony-Cursor-macOS.zip` | Five Mousecape capes (activity alternatives + static fallback), six-scale PNG artwork, third-party manager instructions |
| `Harmony-Cursor-Source.zip` | All SVG masters, manifest, renderer, encoders, tests, audits and previews |
| `Harmony-Cursor-Preview.png` | Rendered overview of all 26 states |
| `Harmony-Cursor-QA-Report.md` | Evidence, findings and target-OS limitations |

Each release ships `SHA256SUMS.txt`; `release-manifest.json` records exact byte
lengths and SHA-256 values. See the QA report for the final build's test
outcomes.

## Install

- [Windows 10/11](docs/installation-windows.md): register the scheme as your
  normal user, then explicitly select it in Mouse Properties.
- [Linux](docs/installation-linux.md): copy the whole theme to
  `~/.local/share/icons/`, then select it in KDE/GNOME settings.
- [macOS](docs/installation-macos.md): import with Mousecape or **File → Convert
  Theme…** in a compatible MaCursor release. No native macOS system-theme
  support is claimed. A manager and its documented permissions are required.

Restore your previous theme **before** deleting Harmony's files. The build
never changes your active cursor scheme or installs a third-party helper.

## Artwork and engineering

The supplied Harmony board defines the appearance: compact right-facing wedge,
rounded near-black/light-outline utilities, ten-spoke activity wheel, distinct
cyan ring sectors, cyan hourglass, and three related hand poses. Palette samples
and limits are recorded in [design-specification.md](design-specification.md).

Native sizes: **16, 20, 24, 28, 32, 36, 40, 48, 56, 64, 72, 96, 128, 256**.
56 px supplements the requested sizes for a 32 px cursor at 175% scale. All
come from their target-size SVG render; 16–24 px have documented minimum-outline
optical corrections. OS accessibility sliders/compositors may still rescale.
Mac additionally has native 160/320 px renders: six integral representations
32/64/128/160/256/320 for a 32-point cursor, including the 5×/10× editor presets.

`manifest.json` is the role/hotspot/animation source of truth; each SVG also
contains matching metadata. Busy, Background and Progress loop over 20 frames
at 50 ms; Windows timing is exactly 3 jiffies/frame. All have static fallbacks.
Original Wait remains a static hourglass. Standard busy uses Busy; standalone
ring/hourglass/Scroll remain selectable real variants where no distinct OS
role exists. Supplemental designs are explicitly labeled.

## Rebuild (Linux build host)

Requires Python 3.10+, Pillow, PyGObject, librsvg and its Rsvg/GdkPixbuf
introspection bindings. The reviewed build uses the already installed system
packages—no downloaded third-party script or vendored cursor engine.
Inter fonts improve preview typography; without them a basic font is used.
Native libXcursor and GTK4 are optional for Linux-specific smoke tests.

From the project root:

```sh
python3 scripts/build.py
python3 scripts/previews.py
python3 scripts/validate.py
python3 scripts/package.py
```

For the private screenshot comparison, add
`--reference /path/to/the/original.png` to the preview command. The original
image is deliberately not included in archives; comparison crops are QA-only
and never used as binary cursor sources.

Optional, on a graphical Linux desktop (each opens a brief isolated window):

```sh
python3 scripts/smoke_linux.py --backend wayland
python3 scripts/smoke_linux.py --backend x11
```

These tests allocate native cursor objects and compare theme settings before
and after; they do not activate Harmony. Physical clicking/hardware-DPI and
whole-desktop behavior require separate target testing.

Archive timestamps, ordering, permissions and gzip header are fixed.
Byte-for-byte regeneration is tested using the same installed renderer/font/
Python/Pillow stack; different renderer versions can change antialiasing.
See [compatibility.md](docs/compatibility.md), [tool research](docs/tool-research.md),
[QA report](docs/qa-report.md) and [independent reviews](docs/agent-reviews.md).

## License / publication caveat

New contributions are MIT-licensed. The reference's ownership/license was not
provided; this does **not** grant rights in somebody else's underlying artwork.
Confirm permission before public/commercial redistribution. No third-party
theme artwork, Mousecape/MaCursor executable or helper is bundled.
