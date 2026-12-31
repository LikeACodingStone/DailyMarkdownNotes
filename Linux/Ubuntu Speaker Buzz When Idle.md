---
tags: [ubuntu, linux, audio, alsa, pipewire, snd-hda-intel, power-save, realtek]
updated: 2026-12-31
---
# Ubuntu Speaker Buzz When Idle

> [!summary] Summary
> Speakers make a "滋滋滋" buzz about once per second while nothing is playing. The onboard sound chip (Realtek ALC887-VD) goes to sleep after 1 second of silence, and the buzz is heard while it sleeps. Fix: `snd_hda_intel power_save=0`.

Seen on a desktop PC with kernel 7.0, PipeWire 1.6.2 and the `snd_hda_intel` driver.

---

## 1. Quick test

Play 20 seconds of pure silence, which keeps the sound chip awake:

```bash
timeout 20 aplay -f cd /dev/zero
```

| Result | Meaning |
|---|---|
| Buzz stops | Power saving is the trigger, go to section 2 |
| Buzz continues | Probably electrical, go to section 4 |

`Aborted by signal Terminated` at the end is normal: `timeout` stopped the command.

## 2. Fix

```bash
# Permanent: applied when the driver loads at boot
echo 'options snd_hda_intel power_save=0' | sudo tee /etc/modprobe.d/audio-disable-powersave.conf

# Right now, no reboot needed
echo 0 | sudo tee /sys/module/snd_hda_intel/parameters/power_save
```

The cost is slightly higher power use, negligible on a desktop.

> [!warning] Not yet verified after a reboot
> The buzz stopped immediately. The permanent setting had not been tested with a reboot when this note was written.

> [!note] Undo
> Delete `/etc/modprobe.d/audio-disable-powersave.conf` and reboot.

## 3. Verify

```bash
cat /sys/module/snd_hda_intel/parameters/power_save            # should be 0
cat /sys/bus/hdaudio/devices/hdaudioC1D0/power/runtime_status  # should stay active when idle
```

`C1D0` means card 1, codec 0. Find your card number with `cat /proc/asound/cards`.

---

## 4. How it was diagnosed

| Check | Command | Result |
|---|---|---|
| Is an app playing sound? | `wpctl status` | No streams |
| Is the output open? | `cat /proc/asound/card*/pcm*p/sub*/status` | All `closed` |
| Driver errors? | `journalctl -k -b \| grep -i snd` | None |
| Mic / line-in leaking through? | `amixer -c 1 scontents` | Muted for playback |
| Power saving? | `cat /sys/module/snd_hda_intel/parameters/power_save` | `1` (sleep after 1 second) |
| Is the chip asleep? | `runtime_status`, see section 3 | `suspended` the whole time |

> [!tip] The 1-second rhythm was misleading
> It looked like the chip was switching on and off every second, but it stayed asleep for the whole 15-second check. The silence test is what confirmed the cause.

**If the silence test doesn't help**, unplug the audio cable from the PC and leave the speakers on:

- **Still buzzing:** the speakers, their power supply, the cable, or interference from a nearby phone / Wi-Fi device
- **Quiet:** the noise comes from the PC. Try the rear green Line Out instead of the front headphone jack, or a USB sound adapter
