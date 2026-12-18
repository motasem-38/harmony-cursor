# Third-party notices

No artwork from another cursor pack and no third-party executable is bundled.
SVG paths and binary encoders were authored for this project from the supplied
reference. The reference's ownership/license is unknown; see LICENSE before
public redistribution. Fonts are rasterized only in preview images.

Build-time dependencies (installed separately):

| Component | License | Use |
|---|---|---|
| Python | PSF | Build, encoders, tests, packaging |
| Pillow | HPND | Image buffers, previews and validation |
| PyGObject | LGPL-2.1-or-later | Access to the system renderer |
| librsvg | LGPL-2.1-or-later | SVG rendering |
| Cairo / GLib / GdkPixbuf | LGPL/MPL, as distributed upstream | librsvg dependencies |
| libXcursor | MIT/X11 | Optional independent native decoder test |
| GTK 4 | LGPL-2.1-or-later | Optional isolated Wayland smoke test |
| Inter fonts | SIL Open Font License 1.1 | Preview labels only |

CursorCreate, cursor-creator, win2xcur, apple-cursor-schemes, Mousecape and
MaCursor are researched integrations, not vendored dependencies. Format
compatibility does not imply upstream endorsement. See docs/tool-research.md
for primary sources and tool-specific licensing observations.
