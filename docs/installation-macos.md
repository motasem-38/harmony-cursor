# macOS — third-party import, not native system support

The ZIP contains `Harmony-Cursor-Dark.cape`, a static fallback, and named
Background, Progress and Hourglass alternatives for the single busy-role family.
macOS itself has no supported system-wide arbitrary cursor-theme installer.
These are **Mousecape-format import assets**, not a native macOS theme.

1. Obtain Mousecape or a compatible current MaCursor build from its official
   project, after checking your macOS release and CPU support (see
   `compatibility.md` / `tool-research.md`). No third-party app is bundled.
2. Keep your current/default theme available. **MaCursor:** choose **File →
   Convert Theme…**, select the `.cape` (not its ZIP), review mappings, then
   import/apply the resulting `.cursor` theme. **Mousecape:** use Open/Import
   or drag the cape into its list, then apply it. Renaming a cape is not conversion.
3. Start with the default Busy spinner cape. Background/Progress/Hourglass
   capes deliberately replace that same busy family, not a fictitious extra
   OS slot. Apply only the variant you want. If your manager cannot animate
   or displays strips incorrectly, import **only** the static fallback instead.
4. Grant only permissions the official manager documents. Do **not** disable
   SIP, alter sealed/protected system files, or install an unknown helper.

Six raster representations are generated directly from vectors: 32, 64, 128,
160, 256 and 320 px for a 32-point logical cursor (1×/2×/4×/5×/8×/10×).
Animated strips contain twenty
vertically stacked frames, with per-frame logical dimensions/hotspots and
50 ms timing. macOS/app/manager behavior determines whether every role can
be overridden. Unmapped reference variants remain available in the source
and other packages rather than using invented private role identifiers.

## Restore

Use the manager's Restore/Apply Default action first, then remove Harmony from
the manager. Follow the manager's official uninstallation instructions for its
own helper/login item if applicable; this theme installs neither itself.

## Permissions and persistence

MaCursor's official Welcome/Settings flow documents its optional login helper
for persistence after restart/user switches. Accessibility access is used by
features such as cursor-board pasting; other optional capture/gesture features
have their own access requests. Enable only the features and permissions you
actually want—this theme requires none of those extras and installs no helper.
Without the manager's persistence helper you may need to reapply after login.
Keep your existing theme available before any manager reset: MaCursor's broad
Reset Settings action can move its whole theme library to Trash, so it is not
a Harmony-only uninstaller. Use per-theme removal for this pack.

If macOS accessibility pointer-color overrides cause reversion, the official
MaCursor troubleshooting guide recommends Reset Colors before reapplying.
Record your existing accessibility colors first and decide whether to change
them; Harmony's build never resets those settings automatically.

## Important verification limit

The cape is parsed and validated against the investigated schema, but no Mac
is attached to this Linux build machine. Importability, Retina display behavior,
animation playback, and current macOS runtime support are **NOT TESTED ON
TARGET OS**. Do not read format validation as a compatibility guarantee.
