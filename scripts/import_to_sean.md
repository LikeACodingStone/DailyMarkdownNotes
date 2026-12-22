# 导入电影列表和书签到 Sean

用 Execute Code 点击 **Run**：

- 把 `FOLDER` 里（含子文件夹）的 `movies_details` 复制到 `Sean/movies_details`
- 把 `FreeDark_0004_All_Weblinks/bookmarks` 里最新的书签复制到 `Sean/bookmarks`，并生成 `Sean/bookmarks.md`

每次运行都会覆盖这些副本，请修改原文件，不要改副本。然后运行 [[lock_private]] 更新网页。

默认扫描仓库上两级的 `github` 文件夹。如果找不到，把 `FOLDER` 改成实际路径，例如 `FOLDER = r"Z:\github"`。

```python
print("START: Importing into Sean...", flush=True)
from pathlib import Path
import runpy

FOLDER = Path(@vault_path).parent.parent

try:
    script = Path(@vault_path) / "scripts" / "import_to_sean.py"
    runpy.run_path(str(script))["main"](FOLDER)
except SystemExit as error:
    print(f"STOPPED: {error}", flush=True)
except Exception as error:
    print(f"FAILURE: {type(error).__name__}: {error}", flush=True)
```
