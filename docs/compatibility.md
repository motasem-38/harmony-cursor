# Compatibility and validation scope

Theme formats and runtime compatibility are separate claims.

| Target | Delivered format | Validation / limit |
|---|---|---|
| Windows 10/11 | DIB32 CUR, multi-resolution RIFF ANI, INF + user-local scheme script | Portable structure/pixel/mask/timing/hotspot tests; native Windows installation, animation and DPI behavior NOT TESTED ON TARGET OS |
| Fedora 45 KDE Plasma 6 Wayland | Standard Xcursor theme | Build host matches target. Native libXcursor parser and isolated native smoke tests are recorded separately; no active-theme replacement or whole-Plasma interaction certification |
| Linux X11 / Xwayland | Same Xcursor theme | Xcursor API/server smoke test where available; a server-created cursor is not physical click or whole-desktop coverage |
| GNOME / other KDE releases | Same Xcursor theme, modern + legacy aliases | Standards/source-backed integration; actual GNOME session and other distribution/version runtime NOT TESTED |
| Recent macOS | Mousecape cape 2.0; MaCursor cape conversion; static fallback | Plist/schema/PNG-strips/Retina representations validated; actual import and runtime NOT TESTED ON TARGET OS |

## Linux

Build/test environment is Fedora 45 KDE Plasma, Wayland, with Xwayland :0.
Native tests do not change KDE/GNOME theme settings. GTK4's explicit custom
texture cursors test client-supplied cursors; they do not prove every compositor-
selected shape adopts Harmony. Lock/login screens, Flatpak/Snap theme exposure,
Electron/browser-drawn cursors, games, remote desktop, mixed-DPI hardware and
all compositor pathways may need separate testing.

Raster inspection covers the nominal 100/125/150/175/200% size equivalents;
actual display scaling and physical click calibration on multiple monitors
are NOT TESTED. A new screen size or OS slider can trigger compositor resampling.

## macOS managers

- [MaCursor](https://github.com/writronic/MaCursor): investigated source
  `597574c…` (2026-11-20); release [v2.8.5](https://github.com/writronic/MaCursor/releases/tag/v2.8.5).
  Maintainer claims macOS 13+ and Intel/Apple Silicon, including 26/27 support.
  These are upstream claims, not our verified runtime matrix. Use **File →
  Convert Theme…** for `.cape`, then apply the converted theme. Do not rename
  a cape to `.cursor` as a substitute for conversion. Current converter emits
  up to 24 frames; Harmony's 20-frame loops fit.
- [Mousecape](https://github.com/alexzielenski/Mousecape): authoritative cape
  parser; release 1813 is from 2020, source updates from 2024. The project has
  recent macOS 26/26.1 and ARM64 animation issue reports. A static cape cannot
  fix private-API compatibility regressions. Its custom noncommercial engine
  license is a further reason not to bundle it.
- No consumer or helper is installed by Harmony. Use only the permissions and
  restoration procedures of the version you select; never disable SIP or edit
  protected/sealed resources to make this theme work.

macOS has no distinct general AppStarting slot and no universal separate poster
Scroll/hourglass/progress-ring slot. Busy is used consistently for both verified
busy-family identifiers. Named Background/Progress/Hourglass alternative capes
explicitly replace that family; they do not claim additional OS roles. All other
original variants are included as loose images rather than mapped to unrelated
roles. Six integral cape scales 1×/2×/4×/5×/8×/10× are valid under the parser;
native 160/320 renders cover the editor's 5×/10× presets without raster upscaling.
Actual Retina/hardware display is untested.

## Release gate

This is an installable **release candidate**, not a "production-ready on every
OS" claim. See `qa-report.md`, `agent-reviews.md`, and the named review files for
the exact tested snapshot, unresolved findings and independent approval scope.
