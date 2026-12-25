# SSH into a home Ubuntu PC from anywhere (Android + Termius + Tailscale)

Tested on Ubuntu 26.04 LTS with Tailscale 1.106.6.

## How it works

```
Android phone (anywhere) → internet → Tailscale encrypted network → home PC
```

Tailscale gives the PC a private `100.x.x.x` address that stays the same wherever you connect from. You don't need a static public IP or router port forwarding.

## This setup

| Item | Value |
|---|---|
| PC name | `acdc` |
| Username | `acdc` |
| Tailscale address | `100.93.160.84` |
| SSH port | `22` |

## 1. Set up the SSH server on the PC

```bash
sudo apt update
sudo apt install ssh curl
sudo systemctl enable --now ssh.socket
ss -tln | grep ':22'      # should show LISTEN
```

## 2. Install Tailscale on the PC

```bash
curl -fsSL https://tailscale.com/install.sh -o ~/tailscale-install.sh
sudo sh ~/tailscale-install.sh
sudo tailscale up
```

`tailscale up` prints a login link. Open it and sign in. To copy text from a terminal, use `Ctrl+Shift+C`.

Then get the address:

```bash
tailscale ip -4
```

## 3. Set up the Android phone

1. Install **Tailscale** and **Termius** from Google Play.
2. In Tailscale, sign in with the **same account and login method** as on the PC.
3. Turn Tailscale **on** and allow the VPN connection request.
4. Check that `acdc` appears in the device list.
5. In Termius, choose **Hosts → + → New Host** and enter:
   - Address: `100.93.160.84`
   - Port: `22`
   - Username: `acdc`
   - Password: the PC login password
6. Connect and accept the host key on the first connection.

## 4. Test from outside

Turn off Wi-Fi on the phone and connect over mobile data.

## 5. Keep it reachable

- Keep the PC powered on and connected to the internet.
- Turn off automatic suspend: **Settings → Power**.
- In the [Tailscale admin page](https://login.tailscale.com/admin/machines), open the menu next to `acdc` and choose **Disable key expiry**.
- On Android, set Tailscale's battery use to **Unrestricted**.

## 6. Troubleshooting

| Problem | What to check |
|---|---|
| Termius stays on "Connecting" | Tailscale is on in the phone, and `acdc` is in its list |
| `acdc` not in the phone's list | Both devices use the same account and login method |
| Tailscale won't turn on | Turn off other VPN apps |
| `tailscale: command not found` | The installer didn't run; repeat step 2 |
| "Logged out" on the PC | Run `sudo tailscale up` and sign in |
| Password rejected | Username is `acdc`; use the PC login password |

Useful commands on the PC:

```bash
tailscale status                       # devices in your network
systemctl status tailscaled ssh        # service state
journalctl -u ssh --since "-30min"     # recent SSH log
```

## 7. Optional: log in with a key

1. In Termius, open **Keychain** and generate a key (ED25519).
2. Copy its **public** key.
3. On the PC:
   ```bash
   mkdir -p ~/.ssh && chmod 700 ~/.ssh
   echo 'PASTE_PUBLIC_KEY_HERE' >> ~/.ssh/authorized_keys
   chmod 600 ~/.ssh/authorized_keys
   ```
4. In the Termius host, select that key, and test that it connects.

## Security notes

- Don't forward port 22 on your router; Tailscale doesn't need it.
- SSH also accepts connections from your home network, so use a strong login password.
- Protect your Tailscale account with two-factor authentication.
- If you lose the phone, remove it in the Tailscale admin page.
