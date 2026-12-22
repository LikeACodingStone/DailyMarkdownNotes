# 导入电影列表和书签到 Sean

用 Execute Code 点击 **Run**：

- 把输入文件夹里（含子文件夹）的 `movies_details` 复制到 `Sean/movies_details`
- 把 `FreeDark_0004_All_Weblinks/bookmarks` 里最新的书签复制到 `Sean/bookmarks`，并生成 `Sean/bookmarks.md`

每次运行都会覆盖这些副本，请修改原文件，不要改副本。然后运行 [[lock_private]] 更新网页。

默认扫描 `github` 文件夹下的 `FreeDark_0004_All_Weblinks/bookmarks` 和 `FreeDark_0002_Movies`。如果找不到，把 `GITHUB` 改成实际路径，例如 `GITHUB = Path(r"Z:\github")`。

```python
print("START: Importing into Sean...", flush=True)
from pathlib import Path
import runpy

GITHUB = Path(@vault_path).parent.parent
FOLDERS = [GITHUB / "FreeDark_0004_All_Weblinks" / "bookmarks", GITHUB / "FreeDark_0002_Movies"]

try:
    script = Path(@vault_path) / "scripts" / "import_to_sean.py"
    main = runpy.run_path(str(script))["main"]
    for folder in FOLDERS:
        main(folder)
except SystemExit as error:
    print(f"STOPPED: {error}", flush=True)
except Exception as error:
    print(f"FAILURE: {type(error).__name__}: {error}", flush=True)
```
