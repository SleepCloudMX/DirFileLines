# DirFileLines

一个用于统计目录中文件行数的小工具，包含：
- 图形界面：`main.py`（PyQt6）
- 命令行统计：`tree.py`
- 右键菜单注册：`registry.py`

## Demo

先放一个最小示例（你后续可自行补充更多场景）：

1. 配置 `default.toml` 的 `[runtime]`（`python_path` 或 `exe_path`）。
2. 以管理员身份执行：
   - `python registry.py add`
3. 在资源管理器中右键任意文件夹，点击“目录行数 (&2)”。
4. 弹出 GUI 后可直接查看统计结果。

## 环境配置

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

## 用法

### 1) `registry.py`（先看这个）

用于添加/删除“文件夹右键菜单：目录行数”。

- 添加（默认动作是 `add`）：
  - `python registry.py`
  - `python registry.py add`
- 删除：
  - `python registry.py del`

说明：
- 写入 `HKEY_CLASSES_ROOT` 通常需要管理员权限。
- 菜单显示文本与快捷键来自 `default.toml` 的 `[defaults].menu_hotkey`。
- 启动命令优先使用 `[runtime].python_path`，否则使用 `[runtime].exe_path`。
- 若路径不存在，会提示并拒绝写入注册表。

### 2) `main.py`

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

### 3) `tree.py`

命令行统计目录树与行数：

```bash
python tree.py --help
python tree.py .
python tree.py . -d -r -s "{'.py'}" -e "{'.idea'}"
```

参数说明：
- `root`：根目录
- `-d/--display`：显示树详情
- `-r/--recursive`：递归子目录
- `-s/--suffixes`：限制后缀
- `-e/--excluded`：排除项（正则）

## 配置文件

项目根目录 `default.toml`：

- `[defaults]`
  - `suffixes`：GUI 默认后缀（空格分隔）
  - `excluded`：GUI 默认排除规则（空格分隔）
  - `menu_hotkey`：右键菜单快捷键
- `[runtime]`
  - `python_path`：Python 解释器路径（优先）
  - `exe_path`：可执行文件路径（如 `program/dist/main.exe`）
  - `icon_path`：右键菜单图标路径（可留空）

## 打包（可选）

```bash
cd program
pyinstaller ../main.py -F --noconsole
```
