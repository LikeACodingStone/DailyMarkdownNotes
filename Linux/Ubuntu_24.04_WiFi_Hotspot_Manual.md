# Ubuntu 24.04 Wi-Fi Hotspot Configuration, Startup & Debugging Manual

**Environment:** Ubuntu 24.04 LTS, MATE + XRDP, Netplan + systemd-networkd + NetworkManager  
**Hardware:** MediaTek MT7922 Wi-Fi 6E (`mt7921e`), Wi-Fi interface `wlp4s0`, Ethernet bridge `br0`

## 1. Existing network configuration

The Ethernet bridge is managed by `systemd-networkd`. Keep the existing Netplan configuration unchanged; NetworkManager manages Wi-Fi only.

`/etc/netplan/01-network-manager-all.yaml`:

```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    enp5s0:
      dhcp4: no
  bridges:
    br0:
      interfaces:
        - enp5s0
      dhcp4: no
      addresses:
        - 172.30.2.223/24
      routes:
        - to: default
          via: 172.30.2.1
      nameservers:
        addresses:
          - 8.8.8.8
          - 8.8.4.4
```

## 2. Verify Wi-Fi hardware and AP capability

```bash
sudo apt update
sudo apt install iw wireless-tools
iw dev
iw list | grep -A 15 "Supported interface modes"
sudo lshw -C network
```

Confirm interface `wlp4s0`, adapter MediaTek MT7922, driver `mt7921e`, and supported mode `AP`.

## 3. Check NetworkManager and radio state

```bash
systemctl status NetworkManager --no-pager
nmcli device status
nmcli radio all
sudo rfkill list all
```

If Wi-Fi is blocked:

```bash
sudo rfkill unblock wifi
sudo nmcli radio wifi on
```

`br0` and `enp5s0` showing unmanaged is expected because systemd-networkd manages Ethernet.

## 4. Diagnose an unavailable Wi-Fi interface

```bash
ip link show wlp4s0
cat /etc/NetworkManager/NetworkManager.conf
sudo journalctl -u NetworkManager -b --no-pager | grep -iE 'wlp4s0|wifi|supplicant' | tail -40
sudo journalctl -k -b | grep -iE 'mt7921|mt7922|wlp4s0|firmware' | tail -30
```

The decisive error in this case was:

```text
Couldn't initialize supplicant interface:
Failed to D-Bus activate wpa_supplicant service
```

## 5. Fix masked wpa_supplicant

```bash
dpkg -l | grep wpasupplicant
sudo systemctl status wpa_supplicant --no-pager

sudo systemctl unmask wpa_supplicant
sudo systemctl start wpa_supplicant
sudo systemctl status wpa_supplicant --no-pager
```

Verify `Active: active (running)`.

## 6. Restart NetworkManager and verify recovery

```bash
sudo systemctl restart NetworkManager
nmcli device status
```

The key change is `wlp4s0` from `unavailable` to `disconnected`. `disconnected` is normal before a connection is activated.

## 7. Create the hotspot profile (first time)

Replace the example password with your own strong password:

```bash
sudo nmcli device wifi hotspot \
  ifname wlp4s0 \
  con-name DPC-Hotspot \
  ssid DPC-Hotspot \
  password 'REPLACE_WITH_A_STRONG_PASSWORD'
```

This creates and activates a saved NetworkManager profile named `DPC-Hotspot`, normally using AP mode, WPA2, DHCP and NAT/shared IPv4.

## 8. Start and stop hotspot from the command line

**Start an existing hotspot profile:**

```bash
sudo nmcli connection up DPC-Hotspot
```

**Stop the hotspot:**

```bash
sudo nmcli connection down DPC-Hotspot
```

**Check whether it is active:**

```bash
nmcli connection show --active
nmcli device status
iw dev
```

**If Wi-Fi radio was disabled:**

```bash
sudo rfkill unblock wifi
sudo nmcli radio wifi on
sudo ip link set wlp4s0 up
sudo nmcli connection up DPC-Hotspot
```

The normal command for subsequent manual startup is `sudo nmcli connection up DPC-Hotspot`. Do not rerun the creation command every time.

## 9. Optional: start automatically at boot

```bash
sudo nmcli connection modify DPC-Hotspot connection.autoconnect yes
nmcli -f connection.id,connection.autoconnect connection show DPC-Hotspot
```

This asks NetworkManager to automatically activate the saved profile when the Wi-Fi device is available. For manual startup, use the command in section 8.

## 10. Verify hotspot and Internet sharing

```bash
nmcli connection show --active
nmcli connection show DPC-Hotspot
ip addr show wlp4s0
iw dev
nmcli -f 802-11-wireless.mode,ipv4.method connection show DPC-Hotspot
```

Expected profile values include `mode ap` and `ipv4.method shared`. NetworkManager commonly uses `10.42.0.1/24` for shared mode; verify the actual address.

Connect a phone or laptop and verify that it receives an IP address and can access the Internet. Confirm `br0` retains `172.30.2.223/24` and SSH/XRDP remain accessible. Client Internet connectivity should be tested separately.

## 11. Change hotspot settings

```bash
# Change SSID
sudo nmcli connection modify DPC-Hotspot 802-11-wireless.ssid New-DPC-Hotspot

# Change password
sudo nmcli connection modify DPC-Hotspot 802-11-wireless-security.psk 'NEW_STRONG_PASSWORD'

# Apply changes
sudo nmcli connection down DPC-Hotspot
sudo nmcli connection up DPC-Hotspot
```

## 12. Quick command reference

| Task | Command |
|---|---|
| Create profile (first time) | `sudo nmcli device wifi hotspot ifname wlp4s0 con-name DPC-Hotspot ssid DPC-Hotspot password 'YOUR_PASSWORD'` |
| Start saved hotspot | `sudo nmcli connection up DPC-Hotspot` |
| Stop hotspot | `sudo nmcli connection down DPC-Hotspot` |
| Show active connections | `nmcli connection show --active` |
| Enable Wi-Fi radio | `sudo nmcli radio wifi on` |
| Unblock Wi-Fi | `sudo rfkill unblock wifi` |
| Enable boot autoconnect | `sudo nmcli connection modify DPC-Hotspot connection.autoconnect yes` |
| Delete hotspot profile | `sudo nmcli connection delete DPC-Hotspot` |

## 13. Quick recovery sequence

```bash
sudo systemctl status wpa_supplicant --no-pager
nmcli device status

# If the service is masked:
sudo systemctl unmask wpa_supplicant

sudo systemctl start wpa_supplicant
sudo systemctl restart NetworkManager
nmcli device status
sudo nmcli connection up DPC-Hotspot
```

Check current state first; do not restart services unnecessarily if they are already running correctly.

## 14. Final diagnosis

Root cause: `wpa_supplicant.service` was masked. Although installed, NetworkManager could not activate it over D-Bus, leaving `wlp4s0` unavailable.

Fix:

```bash
sudo systemctl unmask wpa_supplicant
sudo systemctl start wpa_supplicant
sudo systemctl restart NetworkManager
```

Afterward, `wlp4s0` changed from `unavailable` to `disconnected`, allowing the hotspot profile to be created and activated. The existing Netplan Ethernet bridge configuration did not need modification.

```
sudo nmcli device wifi hotspot ifname wlp4s0 con-name BeYourDog ssid BeYourDog password 'deadline2026'
```
