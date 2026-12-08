# Installing and Starting Ptyxis on Ubuntu 24.04 over xrdp (MATE)

This guide installs the **Ptyxis** terminal and gets it working on a remote desktop
reached through **xrdp** with a **MATE** session. On this setup Ptyxis does not work
out of the box. It needs two workarounds, described below.

## 1. Target environment

| Item              | Value                                         |
|-------------------|-----------------------------------------------|
| OS                | Ubuntu 24.04 LTS                              |
| Desktop           | MATE (`mate-session` 1.26) over xrdp 0.9.24   |
| Display           | X11, `DISPLAY=:10.0`, software rendering (llvmpipe, no DRI3) |
| Ptyxis            | Flathub `app.devsuite.Ptyxis` (stable)        |

### Why the normal install fails here

1. **`apt install ptyxis` installs nothing.** Ubuntu 24.04 does not package Ptyxis,
   and its VTE library (0.76) is too old for it. Install it from Flathub instead.
2. **The window never appears.** GTK4 chooses the Vulkan renderer. With no GPU
   on the xrdp X server, that renderer never shows the window.
   *Fix:* force the GL renderer (`GSK_RENDERER=gl`).
3. **Every tab shows `Failed to start transient scope unit: Process org.freedesktop.systemd1 exited with status 1`.**
   `/etc/xrdp/startwm.sh` contains:
   ```sh
   unset DBUS_SESSION_BUS_ADDRESS
   unset XDG_RUNTIME_DIR
   ```
   With these lines, `mate-session` starts its own private D-Bus instead of the
   systemd user bus (`/run/user/<uid>/bus`). Ptyxis asks systemd, over D-Bus, to
   start each shell, but systemd isn't on the private bus, so the call fails and
   the shell exits right away. `systemctl --user` fails in the session for the
   same reason.
   *Fix:* start Ptyxis on the systemd user bus with a wrapper script
   (section 4), or fix the session itself (section 7).

---

## 2. Install Flatpak and Flathub

Skip this section if `flatpak remotes` already lists `flathub`.

```bash
sudo apt update
sudo apt install -y flatpak
sudo flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
```

## 3. Install Ptyxis

```bash
sudo flatpak install -y flathub app.devsuite.Ptyxis
```

Force the GL renderer for Ptyxis only. This is a per-user setting:

```bash
flatpak override --user --env=GSK_RENDERER=gl app.devsuite.Ptyxis
flatpak override --user --show app.devsuite.Ptyxis   # should print GSK_RENDERER=gl
```

## 4. Create the `ptyxis` launcher script

The script starts Ptyxis on the systemd user bus. It also copies `DISPLAY` into
the systemd user environment. Without that, `xdg-desktop-portal-gtk` fails to
start and Ptyxis stalls for about 60 seconds at launch.

```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/ptyxis <<'EOF'
#!/bin/sh
# Launch the Ptyxis flatpak on the systemd user bus.
# Workaround: /etc/xrdp/startwm.sh unsets DBUS_SESSION_BUS_ADDRESS, so the xrdp
# desktop runs a private D-Bus that systemd can't reach, and Ptyxis tabs fail with
# "Failed to start transient scope unit".
uid=$(id -u)
if [ -S "/run/user/$uid/bus" ]; then
    export XDG_RUNTIME_DIR="/run/user/$uid"
    export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
    # let portals/services started by systemd reach this X display
    systemctl --user import-environment DISPLAY XAUTHORITY 2>/dev/null
fi
exec flatpak run app.devsuite.Ptyxis "$@"
EOF
chmod +x ~/.local/bin/ptyxis
```

On Ubuntu, `~/.local/bin` is added to `PATH` automatically by `~/.profile`, but
only if the folder exists when you log in. If `which ptyxis` prints nothing, open
a new login shell or run `export PATH="$HOME/.local/bin:$PATH"`.

## 5. Make the menu entry use the launcher

Copy the Flatpak's desktop entry into your home folder and point its `Exec=`
lines at the launcher script:

```bash
mkdir -p ~/.local/share/applications
sed -e "s#^Exec=/usr/bin/flatpak run .* app\.devsuite\.Ptyxis#Exec=$HOME/.local/bin/ptyxis#" \
    -e '/^TryExec=/d' -e '/^X-Flatpak/d' \
    /var/lib/flatpak/exports/share/applications/app.devsuite.Ptyxis.desktop \
    > ~/.local/share/applications/app.devsuite.Ptyxis.desktop

grep '^Exec=' ~/.local/share/applications/app.devsuite.Ptyxis.desktop
# Expected: Exec=/home/<you>/.local/bin/ptyxis   (plus --new-window, --tab, --preferences)
```

The entry appears in the MATE menu (**Applications → System Tools → Ptyxis**)
after your next login.

---

## 6. Start Ptyxis

| How              | Command / action                                  |
|------------------|---------------------------------------------------|
| Terminal         | `ptyxis`                                          |
| New window       | `ptyxis --new-window`                             |
| New tab          | `ptyxis --tab`                                    |
| Menu             | Applications → System Tools → **Ptyxis**          |

> Do **not** run `flatpak run app.devsuite.Ptyxis` directly in this session. That
> skips the launcher script, and every tab fails with the "transient scope unit" error.

### Check that it works

```bash
ptyxis &
sleep 3
pstree -p "$(pgrep -nx ptyxis-agent)"    # should show a bash child process
```

A working window shows a normal `user@host:~$` prompt.

### Harmless warnings

These messages in the terminal you launched from are expected and can be ignored:

```
MESA-EGL: warning: DRI3 error: Could not get DRI3 device
MESA-EGL: warning: Ensure your X server supports DRI3 to get accelerated rendering
Note that the directories '/var/lib/flatpak/exports/share' ... are not in the search path set by XDG_DATA_DIRS
```

The XDG_DATA_DIRS note goes away after you log out and back in, once Flatpak is installed.

---

## 7. Optional: fix the whole session (needs sudo and a re-login)

The launcher script fixes only Ptyxis. To make the whole xrdp session use the
systemd user bus, which also fixes `systemctl --user` and other apps, comment out the two
`unset` lines:

```bash
sudo sed -i.bak \
  -e 's/^unset DBUS_SESSION_BUS_ADDRESS/# &/' \
  -e 's/^unset XDG_RUNTIME_DIR/# &/' \
  /etc/xrdp/startwm.sh
```

Then **log out** of the remote desktop (System → Log Out) and log back in.
Disconnecting is not enough, because xrdp reconnects you to the same session.

After that, `flatpak run app.devsuite.Ptyxis` works directly and the launcher script
is optional.

**Caveat:** those `unset` lines are a common workaround for a black screen when the
same user is logged in at the physical screen and over xrdp at the same time. If
you do that after this change, log out of one session first.
To restore the original file: `sudo mv /etc/xrdp/startwm.sh.bak /etc/xrdp/startwm.sh`.

---

## 8. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Nothing appears; only an invisible 1×1 window is created | Vulkan renderer with no GPU | `flatpak override --user --env=GSK_RENDERER=gl app.devsuite.Ptyxis` |
| Tab shows *Failed to start transient scope unit … exited with status 1* | Ptyxis started on the private xrdp D-Bus | Start with `ptyxis` (launcher script), or apply section 7 |
| Window takes about 60 s to appear | Portal backend can't reach the display | `systemctl --user import-environment DISPLAY` (the launcher script does this) |
| Launch does nothing / opens no new window | A hung earlier instance is still running | `pkill -x ptyxis; pkill -x ptyxis-agent`, then start again |
| `ptyxis: command not found` | `~/.local/bin` not on `PATH` | `export PATH="$HOME/.local/bin:$PATH"` or log in again |

Quick check of the current session's bus:

```bash
echo "$DBUS_SESSION_BUS_ADDRESS"
# unix:path=/tmp/dbus-...      -> private bus (workaround needed)
# unix:path=/run/user/1000/bus -> systemd bus (works directly)
```

## 9. Uninstall

```bash
rm -f ~/.local/bin/ptyxis ~/.local/share/applications/app.devsuite.Ptyxis.desktop
flatpak override --user --reset app.devsuite.Ptyxis
sudo flatpak uninstall -y app.devsuite.Ptyxis
```
