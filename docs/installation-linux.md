# Linux installation — user-local

1. Extract the archive. It contains `Harmony-Cursor-Dark/index.theme` and
   `Harmony-Cursor-Dark/cursors/` (retain the relative symbolic links).
2. Copy that **whole directory** to `~/.local/share/icons/`:

   ```sh
   mkdir -p "$HOME/.local/share/icons"
   # Run from the directory where you extracted the release.
   # Refuse to overwrite an existing theme with this name.
   test ! -e "$HOME/.local/share/icons/Harmony-Cursor-Dark" &&
     cp -a Harmony-Cursor-Dark "$HOME/.local/share/icons/"
   ```

3. **KDE Plasma 6:** System Settings → Colors & Themes → Cursors →
   Harmony Cursor — Dark. Choose a size (32 is a good starting point) and Apply.
4. **GNOME:** select the theme in GNOME Tweaks, or explicitly run:

   ```sh
   gsettings get org.gnome.desktop.interface cursor-theme
   gsettings set org.gnome.desktop.interface cursor-theme 'Harmony-Cursor-Dark'
   gsettings set org.gnome.desktop.interface cursor-size 32
   ```

Record your previous theme and size before changing them. Reopen applications
or log out/in if old cursors are cached. Some older programs search only
`~/.icons`; a user-created symlink from that location can help. Sandboxed apps
may need a theme path exposed through their normal sandbox configuration.

## Roles and variants

Standard `wait`/`watch` use the animated Busy spinner; standard `progress` uses
Background (pointer plus ring), because it remains clickable. The reference's
standalone Progress ring, hourglass and Scroll have no universal separate
desktop role; they remain real, manually loadable assets named
`harmony-progress`, `harmony-wait` and `harmony-scroll`.
All 18 reference states and eight supplemental states are included.

## Restore / uninstall

Select your previous cursor theme first (or Breeze on KDE / Adwaita on GNOME).
After apps have switched, remove **only** the `Harmony-Cursor-Dark` directory
you copied. No default theme, global configuration or protected resource needs
to be changed. This project never activates a theme during its build/tests.

## Limitations

Wayland cursor behavior is compositor/application dependent. A custom theme
cannot force apps that draw their own cursors, remote desktops, lock/login
screens, privileged apps or every sandbox to adopt it. The selected nominal
size may be scaled again by the compositor. See compatibility.md and the
QA report for exact tested scope; a loader test is not a whole-desktop test.
