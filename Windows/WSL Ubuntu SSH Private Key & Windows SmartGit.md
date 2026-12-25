# WSL Ubuntu SSH Private Key & Windows SmartGit

> Purpose: Find, verify, and use an SSH private key created inside WSL Ubuntu from Windows applications such as SmartGit.

---

## 1. Check SSH keys inside WSL

Open Ubuntu/WSL and run:

```bash
ls -la ~/.ssh
```

Typical output:

```text
-rw------- 1 acdc acdc  411 Aug 30 17:02 id_ed25519
-rw-r--r-- 1 acdc acdc  102 Aug 30 17:02 id_ed25519.pub
-rw------- 1 acdc acdc  978 Aug 30 17:04 known_hosts
```

### Important files

| File | Purpose |
|---|---|
| `id_ed25519` | 🔴 Private key — keep secret |
| `id_ed25519.pub` | 🟢 Public key — can be uploaded to GitHub |
| `known_hosts` | SSH server fingerprints |
| `known_hosts.old` | Backup of previous `known_hosts` |

The private key is:

```bash
~/.ssh/id_ed25519
```

For example:

```text
/home/acdc/.ssh/id_ed25519
```

---

## 2. Find the WSL SSH key from Windows

WSL's Linux filesystem can be accessed from Windows using:

```text
\\wsl$\Ubuntu-24.04\home\acdc\.ssh\
```

Open **File Explorer** and enter:

```text
\\wsl$\Ubuntu-24.04\home\acdc\.ssh
```

You should see:

```text
id_ed25519
id_ed25519.pub
known_hosts
```

### Key point

The Windows path:

```text
\\wsl$\Ubuntu-24.04\home\acdc\.ssh\id_ed25519
```

refers to the same private key as:

```text
/home/acdc/.ssh/id_ed25519
```

inside WSL.

---

## 3. Recommended: copy the private key to Windows

For Windows applications such as SmartGit, it is generally simpler to keep a Windows copy of the SSH key.

Windows SSH directory:

```text
C:\Users\<WindowsUser>\.ssh\
```

For example:

```text
C:\Users\acdc\.ssh\
```

From WSL, you can copy the key to Windows:

```bash
mkdir -p /mnt/c/Users/acdc/.ssh

cp ~/.ssh/id_ed25519 /mnt/c/Users/acdc/.ssh/
cp ~/.ssh/id_ed25519.pub /mnt/c/Users/acdc/.ssh/
```

After that:

```text
C:\Users\acdc\.ssh\
├── id_ed25519
└── id_ed25519.pub
```

SmartGit can then use:

```text
C:\Users\acdc\.ssh\id_ed25519
```

---

## 4. ⚠️ Private key security

### Never share this file

```text
id_ed25519
```

It is the **private key**.

Do NOT upload it to:

- GitHub repositories
- GitLab repositories
- Google Drive
- Public file sharing
- Chat messages
- Screenshots

### Public key is different

This file is safe to provide to services such as GitHub:

```text
id_ed25519.pub
```

For example, its content looks like:

```text
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI... user@computer
```

---

## 5. Check the key fingerprint

Inside WSL:

```bash
ssh-keygen -lf ~/.ssh/id_ed25519.pub
```

Example:

```text
256 SHA256:xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx acdc@DESKTOP
```

This fingerprint can be used to identify which SSH key you are using.

---

## 6. Test the key with GitHub

If the key has already been added to GitHub:

```bash
ssh -T git@github.com
```

A successful authentication normally gives a message similar to:

```text
Hi username! You've successfully authenticated...
```

If you see:

```text
Permission denied (publickey).
```

the key is not being accepted by GitHub.

---

## 7. Windows-side SSH test

If the key has been copied to:

```text
C:\Users\acdc\.ssh\id_ed25519
```

open **PowerShell** and run:

```powershell
ssh -i "$env:USERPROFILE\.ssh\id_ed25519" -T git@github.com
```

This tests the Windows SSH client using that specific private key.

---

## 8. SmartGit configuration

For SmartGit, the important file is:

```text
C:\Users\acdc\.ssh\id_ed25519
```

In SmartGit's SSH configuration, select the appropriate SSH client/key configuration and point the private-key field to:

```text
C:\Users\acdc\.ssh\id_ed25519
```

Do **not** select:

```text
id_ed25519.pub
```

The `.pub` file is the public key and is not the private-key file SmartGit needs for authentication.

---

## 9. WSL path ↔ Windows path conversion

Useful reference:

| WSL | Windows |
|---|---|
| `/home/acdc/.ssh/` | `\\wsl$\Ubuntu-24.04\home\acdc\.ssh\` |
| `/home/acdc/.ssh/id_ed25519` | `\\wsl$\Ubuntu-24.04\home\acdc\.ssh\id_ed25519` |
| `/mnt/c/Users/acdc/.ssh/` | `C:\Users\acdc\.ssh\` |

---

## 10. Quick reference

### Find private key in WSL

```bash
ls -la ~/.ssh
```

Private key:

```text
~/.ssh/id_ed25519
```

### Open WSL `.ssh` folder from Windows

```text
\\wsl$\Ubuntu-24.04\home\acdc\.ssh
```

### Copy key to Windows

```bash
mkdir -p /mnt/c/Users/acdc/.ssh
cp ~/.ssh/id_ed25519 /mnt/c/Users/acdc/.ssh/
cp ~/.ssh/id_ed25519.pub /mnt/c/Users/acdc/.ssh/
```

### Windows private key location

```text
C:\Users\acdc\.ssh\id_ed25519
```

### Test GitHub

WSL:

```bash
ssh -T git@github.com
```

Windows PowerShell:

```powershell
ssh -i "$env:USERPROFILE\.ssh\id_ed25519" -T git@github.com
```

---

## 11. Recommended setup

For a setup involving:

```text
WSL Ubuntu
      │
      ├── Git
      │
      └── SSH
           
Windows
      │
      └── SmartGit
              │
              └── GitHub
```

A simple approach is:

```text
WSL SSH key
    ↓
Copy to
    ↓
C:\Users\acdc\.ssh\id_ed25519
    ↓
SmartGit
    ↓
GitHub
```

This keeps the Windows-side GUI tools independent from the WSL filesystem and makes troubleshooting easier.