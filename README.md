# DirFileLines

一个用于统计目录中文件行数的小工具，包含：
- 图形界面：`main.py`（PyQt6）
- 命令行统计：`tree.py`
- **右键菜单注册**：`registry.py`

<img src="assets/demo.png" alt="demo" style="zoom:50%;" />

> 为什么要写这份代码？
>
> 1. 直观体现**项目规模**：快速判断是小脚本、小工具还是完整项目。例如一千行的 clip 官方代码虽短小精悍，却未开源训练代码。
> 2. 直观展现**目录结构**：便于快速了解<u>项目构成</u>、大部分代码/工作<u>集中在哪些模块</u>。
> 3. 大致反映投入工作量。
> 4. 统计自己写过的所有代码，作为学习的一种量化指标（最次要）。
>
> AI 时代用代码量衡量工作量往往是不合理的。但是代码量仍能<u>为项目规模和重心提供直观感受</u>。

### 环境配置

**（1）默认推荐**

```bash
conda create -n py312pyqt6 python=3.12 -y
conda activate py312pyqt6
pip install pyqt6
```

**（2）Python 3.11 之前**

- `tomllib` 是 Python 3.11+ 标准库。
- 若低于 3.11，需要安装 `tomli`：

```bash
pip install tomli
```

> 当前代码已实现自动回退：优先 `tomllib`，其次 `tomli`，若缺失会尝试自动安装 `tomli`，再失败才使用默认配置。

**（3）常见报错：QtGui DLL 加载失败**

若出现：`ImportError: DLL load failed while importing QtGui: 找不到指定的程序。`

按以下顺序处理：
1. 卸载后重装 PyQt6：
   - `pip uninstall pyqt6 -y`
   - `pip install pyqt6`
2. 仍失败则尝试安装 6.4 版本：
   - `pip uninstall pyqt6 -y`
   - `pip install pyqt6==6.4.*`
3. 仍失败：新建一个干净环境重新安装（推荐）。
   - 建议保留一个平时不改动的“工具专用环境”，专门运行这类小工具，避免依赖被污染。

### 主要用法：`registry.py`

用于给文件夹添加右键菜单，之后可以**直接在资源管理器里对文件夹右键**，并按菜单**快捷键**打开。

> 这里会修改注册表，把“目录行数”加入到文件夹右键菜单中，并把启动命令写入 `HKEY_CLASSES_ROOT\Folder\shell\DirFileLines\command`。若以后不想保留这些修改，可以通过 `del` 参数删除注册表项，恢复原状。

- 添加（默认动作是 `add`）：
  - `python registry.py`
  - `python registry.py add`
- 删除：
  - `python registry.py del`

说明：
- 写入 `HKEY_CLASSES_ROOT` 通常需要**管理员权限**。
- 菜单显示文本与快捷键来自 `default.toml` 的 `[defaults].menu_hotkey`。
- 启动命令优先使用 `[runtime].python_path`，否则使用 `[runtime].exe_path`。
- 若路径不存在，会提示并拒绝写入注册表。

### 其他用法

#### （1）`main.py`

启动图形界面：

```bash
python main.py
```

也可附带目录参数（用于右键传参或命令行快速打开）：

```bash
python main.py "D:/Project"
```

GUI 特性：
- 支持拖拽文件夹到窗口。
- 支持回车触发查询。
- 默认后缀与排除规则读取自 `default.toml`。

#### （2）`tree.py`

命令行统计目录树与行数：

```bash
python tree.py --help
python tree.py .
python tree.py . -dr -s "{'.py'}" -e "{'.idea'}"
```

参数说明：
- `root`：根目录
- `-d/--display`：显示树详情
- `-r/--recursive`：递归子目录
- `-s/--suffixes`：限制后缀
- `-e/--excluded`：排除项（正则）

除了直接运行，`tree.py` 也可以在代码里直接导入使用：

```python
from tree import tree
```

这样 `main.py` 里就能直接复用同一套统计逻辑。

### 配置文件

项目根目录 `default.toml`：

- `[defaults]`
  - `suffixes`：GUI 默认后缀（空格分隔）
  - `excluded`：GUI 默认排除规则（空格分隔）
  - `menu_hotkey`：右键菜单快捷键
- `[runtime]`
  - `python_path`：Python 解释器路径（优先）
  - `exe_path`：可执行文件路径（如 `program/dist/main.exe`）
  - `icon_path`：右键菜单图标路径（可留空）

### 打包（可选）

```bash
cd program
pyinstaller ../main.py -F --noconsole
```

打包后可以直接使用 `program/dist/main.exe` 运行，适合在没有 Python 解释器的系统上使用。

不过在一般情况下不太建议优先使用打包版，因为体积更大，而且你本机已经有 Python 环境时，直接运行源码更轻便。

> ### AI 使用说明
>
> - `ui_main.ui` 和 `ui_main.py` 利用 pyqt designer 实现。
> - `tree.py` 和 `main.py` 古法手写而得（main 中 toml 的部分由 AI 实现）。
> - `registry.py` 完全由 AI 实现（除了一个 bug 笨蛋 ai 没查出来，古法调试）。
>
> 使用 AI：copilot 的 GPT 5.3 codex。

