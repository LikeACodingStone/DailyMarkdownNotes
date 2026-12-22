# 加密 Sean 文件夹

修改 `Sean/` 里的文件后，用 Execute Code 点击 **Run**。弹出的窗口里输入一次密码（回车确认），就会重新生成 `private.html`。然后像平常一样提交并推送。

这里输入的密码就是网页上要输入的密码。不要把密码写进本笔记（仓库是公开的）。

```python
print("START: Encrypting Sean...", flush=True)
from pathlib import Path
import importlib.util
import runpy
import subprocess
import sys

try:
    if importlib.util.find_spec("cryptography") is None:
        print("Installing cryptography (first run only)...", flush=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "cryptography"],
                       check=True, stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
    script = Path(@vault_path) / "scripts" / "lock_private.py"
    runpy.run_path(str(script))["lock"]()
except SystemExit as error:
    print(f"STOPPED: {error}", flush=True)
except Exception as error:
    print(f"FAILURE: {type(error).__name__}: {error}", flush=True)
```
