# WSL 2 — Ubuntu 24.04 安装到 D 盘

> 目标：在 Windows 11 上安装 Ubuntu 24.04，并把 WSL 的 Ubuntu 虚拟磁盘最终放到 `D:`，避免长期占用 C 盘。
>
> **核心思路：先正常安装并初始化 Ubuntu → 导出到 D → 注销 C 盘实例 → 从 D 导入。**

---

## 1. 前置条件

### Windows

- 已经正常安装并进入 Windows 11。
- 使用 **PowerShell / Windows Terminal（管理员）**。

### BIOS

确认 CPU 虚拟化已经开启：

- Intel：`Intel Virtualization Technology / VT-x`
- 设置为：`Enabled`

---

## 2. 安装 Ubuntu 24.04

以管理员身份打开 PowerShell：

```powershell
wsl --install -d Ubuntu-24.04
```

安装过程中如果要求重启，重启 Windows。

---

## 3. 第一次启动 Ubuntu

安装完成后打开 Ubuntu，完成初始化：

```text
Enter new UNIX username:
```

输入自己的 Linux 用户名，例如：

```text
acdc
```

然后设置密码。

> Linux 输入密码时**不会显示字符或 `*`**，这是正常现象。输入完成直接按 Enter。

看到类似：

```text
acdc@PC:~$
```

说明 Ubuntu 已经完成初始化。

---

## 4. 确认 WSL 名称和版本

回到 PowerShell：

```powershell
wsl --list --verbose
```

或：

```powershell
wsl -l -v
```

正常情况下应该看到类似：

```text
NAME            STATE           VERSION
Ubuntu-24.04    Stopped         2
```

### 如果显示没有已安装的发行版

例如：

```text
Windows Subsystem for Linux has no installed distributions.
```

说明 Ubuntu 还没有成功安装/初始化。

重新执行：

```powershell
wsl --install -d Ubuntu-24.04
```

并完成第一次 Ubuntu 初始化。

---

# 5. 迁移 Ubuntu 到 D 盘

假设：

- WSL 名称：`Ubuntu-24.04`
- D 盘目标目录：`D:\WSL\Ubuntu`
- 临时备份：`D:\ubuntu_backup.tar`

## 5.1 关闭 WSL

```powershell
wsl --shutdown
```

---

## 5.2 导出 Ubuntu 到 D 盘

```powershell
wsl --export Ubuntu-24.04 D:\ubuntu_backup.tar
```

等待导出完成。

完成后应该存在：

```text
D:\ubuntu_backup.tar
```

---

## 5.3 注销原来的 Ubuntu

⚠️ **这一步会删除当前注册的 Ubuntu 实例。**

确认导出成功后执行：

```powershell
wsl --unregister Ubuntu-24.04
```

这样原来占用 C 盘的 WSL Ubuntu 实例就被删除。

> 不要在确认 `ubuntu_backup.tar` 已成功生成之前执行 `--unregister`。

---

## 5.4 在 D 盘导入 Ubuntu

先创建目录：

```powershell
mkdir D:\WSL\Ubuntu
```

然后执行：

```powershell
wsl --import Ubuntu-24.04 D:\WSL\Ubuntu D:\ubuntu_backup.tar --version 2
```

这里三个关键参数分别是：

```text
Ubuntu-24.04       → WSL 发行版名称
D:\WSL\Ubuntu      → Ubuntu 实际存放位置
D:\ubuntu_backup.tar → 刚才导出的备份文件
```

导入成功后：

```text
D:\WSL\Ubuntu\
```

里面会出现：

```text
ext4.vhdx
```

这个 `ext4.vhdx` 就是 Ubuntu 的主要虚拟磁盘。

---

## 6. 删除临时备份

确认 Ubuntu 可以正常启动以后，才删除：

```text
D:\ubuntu_backup.tar
```

因为真正运行的 Ubuntu 已经位于：

```text
D:\WSL\Ubuntu\ext4.vhdx
```

---

# 7. 导入后恢复默认用户

`wsl --import` 后可能默认进入 `root`。

先查看原来的用户名。

如果之前创建的是：

```text
acdc
```

可以先测试：

```powershell
wsl -d Ubuntu-24.04 -u acdc
```

如果能够进入：

```text
acdc@PC:~$
```

说明用户正常存在。

如果需要设置默认用户，可根据安装器/发行版提供的启动命令进行配置。

---

# 8. 检查 Ubuntu 是否真的在 D 盘

PowerShell：

```powershell
wsl --list --verbose
```

确认：

```text
Ubuntu-24.04    Running/Stopped    2
```

然后检查：

```text
D:\WSL\Ubuntu\ext4.vhdx
```

只要这个文件位于 D 盘，Ubuntu 的主要 WSL 数据就在 D 盘。

---

# 9. 快速启动 Ubuntu

### PowerShell / CMD

```powershell
wsl -d Ubuntu-24.04
```

### Windows Terminal

打开 Windows Terminal，在标签页菜单中选择：

```text
Ubuntu-24.04
```

### 桌面快捷方式

快捷方式目标：

```text
wsl -d Ubuntu-24.04
```

---

# 10. 常用 WSL 命令

### 查看发行版

```powershell
wsl --list --verbose
```

### 关闭所有 WSL

```powershell
wsl --shutdown
```

### 启动指定 Ubuntu

```powershell
wsl -d Ubuntu-24.04
```

### 进入 root

```powershell
wsl -d Ubuntu-24.04 -u root
```

### 查看当前运行状态

```powershell
wsl --list --running
```

---

# 11. Windows 磁盘在 Ubuntu 中的位置

Windows 磁盘会自动挂载到：

```text
/mnt/
```

例如：

```text
C: → /mnt/c/
D: → /mnt/d/
```

所以 Ubuntu 中可以访问：

```bash
cd /mnt/d
```

---

# 12. 可选：限制 WSL 资源

如果电脑内存比较紧张，或者以后使用 WSL 编译大型 C++ 项目，可以在：

```text
C:\Users\<你的Windows用户名>\.wslconfig
```

设置：

```ini
[wsl2]
memory=8GB
processors=4
```

修改后执行：

```powershell
wsl --shutdown
```

再次启动 Ubuntu 后生效。

---

# 最简操作清单

如果前面的步骤都正常，实际操作就是：

```powershell
# 1. 安装
wsl --install -d Ubuntu-24.04

# 2. 完成 Ubuntu 第一次启动、用户名和密码设置

# 3. 确认名称
wsl --list --verbose

# 4. 关闭 WSL
wsl --shutdown

# 5. 导出到 D
wsl --export Ubuntu-24.04 D:\ubuntu_backup.tar

# 6. 删除原来的 C 盘实例
wsl --unregister Ubuntu-24.04

# 7. 在 D 盘创建正式目录
mkdir D:\WSL\Ubuntu

# 8. 从 D 盘备份导入到 D 盘
wsl --import Ubuntu-24.04 D:\WSL\Ubuntu D:\ubuntu_backup.tar --version 2

# 9. 检查
wsl --list --verbose

# 10. 启动
wsl -d Ubuntu-24.04
```

---

## ⚠️ 最重要的三个注意事项

1. **不要在第一次初始化 Ubuntu 之前做 `export`。**
2. **不要在确认 `D:\ubuntu_backup.tar` 导出成功之前执行 `wsl --unregister`。**
3. **确认 `D:\WSL\Ubuntu\ext4.vhdx` 可以正常启动后，再删除 `D:\ubuntu_backup.tar`。**
