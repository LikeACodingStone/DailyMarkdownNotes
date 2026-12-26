---
tags: [ubuntu, linux, gnome, input-method, ibus, mozc, pinyin, ptyxis, wayland]
updated: 2026-12-26
---
# Ubuntu 26.04 Japanese & Chinese Input

> [!summary] Summary
> Ubuntu 26.04.1, GNOME Shell 50.1, Wayland. English / Chinese (Pinyin) / Japanese (Mozc) with IBus, **Win+Space** cycling all three in a fixed order. Ptyxis needs `GTK_IM_MODULE=ibus`, otherwise Win+Space stops working there in Japanese mode.

See also [[Ubuntu Chinese Locale & Input]]. The system language stays English.

---

## 1. Install

```bash
sudo apt-get update
sudo apt-get install ibus-mozc ibus-libpinyin fonts-noto-cjk
```

`fonts-noto-cjk` was already installed here. Log out and back in afterwards so GNOME loads the new engines.

## 2. Add the input sources

```bash
gsettings set org.gnome.desktop.input-sources sources "[('xkb', 'us'), ('ibus', 'libpinyin'), ('ibus', 'mozc-jp')]"
```

Make Mozc start in hiragana instead of direct input. In `~/.config/mozc/ibus_config.textproto` (it already existed after installing):

```text
active_on_launch: True
```

## 3. Shortcut

First set to Ctrl+Space, then changed back to GNOME's Win+Space, which also leaves Ctrl+Space free for editor autocomplete:

```bash
gsettings set org.gnome.desktop.wm.keybindings switch-input-source "['<Super>space', 'XF86Keyboard']"
gsettings set org.gnome.desktop.wm.keybindings switch-input-source-backward "['<Shift><Super>space', '<Shift>XF86Keyboard']"
```

---

## 4. Problem: Win+Space only toggles two sources

**Cause:** GNOME switches in *most recently used* order, so quick presses bounce between the last two. Holding Win and tapping Space twice reaches the third.

**Fix:** a small GNOME Shell extension that steps through the list in order.

`~/.local/share/gnome-shell/extensions/cycle-input@local/metadata.json`

```json
{
  "uuid": "cycle-input@local",
  "name": "Cycle Input Sources in Order",
  "description": "Super+Space steps through all input sources in list order",
  "shell-version": ["50"]
}
```

`~/.local/share/gnome-shell/extensions/cycle-input@local/extension.js`

```js
import Gio from 'gi://Gio';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import {getInputSourceManager} from 'resource:///org/gnome/shell/ui/status/keyboard.js';

const BINDINGS = [
    ['switch-input-source', Meta.KeyBindingFlags.NONE, 1, '_keybindingAction'],
    ['switch-input-source-backward', Meta.KeyBindingFlags.IS_REVERSED, -1, '_keybindingActionBackward'],
];

export default class CycleInputExtension extends Extension {
    enable() {
        const manager = getInputSourceManager();
        this._replace(manager, step => () => {
            const sources = Object.values(manager.inputSources);
            if (sources.length < 2)
                return;
            const current = sources.indexOf(manager.currentSource);
            const next = (current + step + sources.length) % sources.length;
            console.log(`cycle-input: ${manager.currentSource?.id} -> ${sources[next].id}`);
            sources[next].activate(true);
        });
    }

    disable() {
        const manager = getInputSourceManager();
        // Restore GNOME's own most-recently-used switching
        this._replace(manager, () => manager._switchInputSource.bind(manager));
    }

    _replace(manager, makeHandler) {
        const settings = new Gio.Settings({schema_id: 'org.gnome.desktop.wm.keybindings'});
        for (const [name, flags, step, actionField] of BINDINGS) {
            Main.wm.removeKeybinding(name);
            manager[actionField] = Main.wm.addKeybinding(
                name, settings, flags | Meta.KeyBindingFlags.IGNORE_AUTOREPEAT,
                Shell.ActionMode.ALL, makeHandler(step));
        }
    }
}
```

Enable it, then log out and back in (Wayland only loads new or changed extensions at login):

```bash
gsettings set org.gnome.shell enabled-extensions "['cycle-input@local']"   # replaces the list; it was empty here
gnome-extensions info cycle-input@local                                    # State: ACTIVE
```

Undo: `gnome-extensions disable cycle-input@local`. The extension declares GNOME 50 only, so a major upgrade may need an update.

---

## 5. Problem: stuck on Japanese

Symptom: going from Japanese to English, the top-bar indicator stayed on Japanese.

### Analysis

| Step | Check | Result |
|---|---|---|
| 1 | Extension state and journal | `ACTIVE`, no errors logged |
| 2 | GNOME's switching code (`gresource extract` from `libshell-18.so`) | No obvious delay or keymap reload for this switch |
| 3 | `gsettings monitor org.gnome.desktop.input-sources mru-sources` | Two switches 33 ms apart: key auto-repeat skipping a source |
| 4 | Added `IGNORE_AUTOREPEAT` and a log line per press | Double switch addressed, **still stuck** |
| 5 | `journalctl --user -b \| grep cycle-input` | us → pinyin → mozc logged, **nothing** after Japanese became active |
| 6 | Where does it happen? | Only in the terminal (Ptyxis 50.1) |
| 7 | New window: `GTK_IM_MODULE=ibus ptyxis --standalone` | Works |

**Conclusion:** the press never reached GNOME's shortcut handler while typing Japanese in Ptyxis over the Wayland input route. Using the IBus GTK module instead avoids it. The underlying bug is **not identified**. Step 4 fixed a real but separate problem.

### Fix: always start Ptyxis with the IBus module

User-level overrides only:

```bash
mkdir -p ~/.local/share/applications ~/.local/share/dbus-1/services

sed -e 's/^Exec=ptyxis/Exec=env GTK_IM_MODULE=ibus ptyxis/' \
    -e 's/^DBusActivatable=true/DBusActivatable=false/' \
    /usr/share/applications/org.gnome.Ptyxis.desktop \
    > ~/.local/share/applications/org.gnome.Ptyxis.desktop

printf '[D-BUS Service]\nName=org.gnome.Ptyxis\nExec=/usr/bin/env GTK_IM_MODULE=ibus /usr/bin/ptyxis --gapplication-service\n' \
    > ~/.local/share/dbus-1/services/org.gnome.Ptyxis.service
```

Log out and back in, so no old Ptyxis process is reused.

> [!warning] Not yet verified after re-login
> The test window worked. The permanent override above had not been tested after logging in again when this note was written.

> [!note] Side effect and undo
> Programs started from the terminal inherit `GTK_IM_MODULE=ibus`. To undo, delete the two files created above. The desktop file is a copy, so it won't pick up changes from Ptyxis package updates.

---

## Usage

| Key | Action |
|---|---|
| Win+Space | English → Chinese → Japanese → English |
| Shift+Win+Space | Reverse |
| Shift (in Pinyin) | Toggle Chinese / English |
| Space, then Enter (in Mozc) | Convert to kanji, then confirm |
