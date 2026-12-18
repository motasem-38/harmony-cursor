# Windows 10 / 11

## Recommended: user-local registration

1. Extract the ZIP to a normal local folder. Review `Register-Scheme.ps1`.
2. Open PowerShell **as your normal user**, in the extracted folder, and run:

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Register-Scheme.ps1
   ```

   This is a one-process policy override, not a persistent security-policy
   change. If your managed computer forbids scripts, use manual setup below
   instead. No administrator rights or security disablement is required.
   The script refuses an existing destination/scheme, copies only the known
   CUR/ANI files into `%LOCALAPPDATA%\Harmony-Cursor-Dark`, and registers one
   scheme under your own `HKCU\Control Panel\Cursors\Schemes` key. It does
   **not** activate it or change current cursor-role settings.
3. Open Mouse Properties (`main.cpl`) → Pointers. Save your existing scheme
   first. Select **Harmony Cursor — Dark**, then Apply.

## INF alternative

`install.inf` is supplied for the standard INF installation workflow. Right
click → Show more options → Install. It copies to the actual Local AppData folder
and registers (but does not activate) the scheme. Windows may request elevation
for the INF handler even for user-local destinations. Prefer the normal-user
PowerShell method; installing with a different administrator account can
register the scheme for that account rather than you. Use a fresh destination:
if `%LOCALAPPDATA%\Harmony-Cursor-Dark` already exists, restore/remove your
previous owned Harmony files first or use manual setup. INF no-overwrite flags
preserve existing files; they cannot guarantee a consistent update when old
files are present. Never change protected
Windows cursor resources manually.

## Manual setup (no scripts)

Keep the extracted folder permanently (moving it later breaks saved paths).
Open `main.cpl` → Pointers and browse to these files, then Save As a new scheme:

| Windows role | File |
|---|---|
| Normal Select | pointer.cur |
| Help Select | help.cur |
| Working in Background | background.ani |
| Busy | busy.ani |
| Precision Select | precision.cur |
| Text Select | text.cur |
| Handwriting | handwriting.cur |
| Unavailable | unavailable.cur |
| Vertical Resize | vertical-resize.cur |
| Horizontal Resize | horizontal-resize.cur |
| Diagonal Resize 1 (NW–SE) | nw-se-resize.cur |
| Diagonal Resize 2 (NE–SW) | ne-sw-resize.cur |
| Move | move.cur |
| Alternate Select | alternate.cur |
| Link Select | link.cur |
| Location Select | location.cur |
| Person Select | person.cur |

Location/Person roles are available only where that Windows version/application
uses them. The remaining reference states are included as selectable CUR/ANI
files, not silently substituted for unrelated roles. Every animated role also
has a `.cur` first-frame fallback. `wait.cur` is the original cyan hourglass;
`progress.ani` is the standalone ring. All files contain individually rendered
16–256 px representations. Actual selection/scaling is controlled by Windows;
the Accessibility size slider may resize them rather than choosing a native
representation. Hardware cursor-size limits vary.

## Restore / uninstall

In Mouse Properties select your saved scheme or Windows Default and Apply.
Select Harmony in the scheme dropdown and Delete that scheme entry. Only then
remove `%LOCALAPPDATA%\Harmony-Cursor-Dark` (or your manual folder). No other
theme or setting should be removed. No uninstaller/background service exists.

If script registration fails, its catch block removes only assets this invocation
successfully copied into the directory it just created, then removes that
directory only if empty. It preserves unrelated files and every pre-existing
registry key/value. If cleanup reports a warning, inspect the directory and
remove only those failed-install assets; preserve anything else before retrying.
An interrupted copy may leave an incomplete file; it is deliberately left for
inspection rather than deleting a file whose ownership cannot be confirmed.

Windows target-OS installation/runtime testing is not available in this Linux
build environment. Binary structure and lossless image decoding are tested;
see the QA report rather than treating this as an on-Windows certification.
