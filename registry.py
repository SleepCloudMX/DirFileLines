import sys
import importlib
import subprocess
from pathlib import Path

import winreg

def _import_toml_module():
    for name in ('tomllib', 'tomli'):
        try:
            return importlib.import_module(name)
        except ModuleNotFoundError:
            pass

    try:
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', 'tomli'],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return importlib.import_module('tomli')
    except Exception:
        return None


tomllib = _import_toml_module()

MENU_NAME = '目录行数'
MENU_ROOT = rf'Folder\shell\DirFileLines'


def show_message(text: str, title: str = '目录行数') -> None:
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, text, title, 0x40)
    except Exception:
        print(f'[{title}] {text}')


def load_config() -> dict:
    config_path = Path(__file__).resolve().parent / 'default.toml'
    default = {
        'defaults': {
            'menu_hotkey': '2',
        },
        'runtime': {
            'python_path': '',
            'exe_path': '',
            'icon_path': '',
        },
    }
    if tomllib is None or not config_path.exists():
        return default

    try:
        with open(config_path, 'rb') as infile:
            data = tomllib.load(infile)
        if not isinstance(data, dict):
            return default
        defaults = data.get('defaults', {})
        runtime = data.get('runtime', {})
        return {
            'defaults': {
                'menu_hotkey': str(defaults.get('menu_hotkey', default['defaults']['menu_hotkey'])),
            },
            'runtime': {
                'python_path': str(runtime.get('python_path', default['runtime']['python_path'])),
                'exe_path': str(runtime.get('exe_path', default['runtime']['exe_path'])),
                'icon_path': str(runtime.get('icon_path', default['runtime']['icon_path'])),
            },
        }
    except Exception:
        return default


def to_windows_path(path_like) -> str:
    return str(path_like).replace('/', '\\')


def pick_python_launcher(python_file: Path) -> Path:
    if python_file.name.lower() == 'python.exe':
        candidate = python_file.with_name('pythonw.exe')
        if candidate.exists():
            return candidate
    return python_file


def resolve_command(runtime: dict) -> tuple[str, str]:
    base_dir = Path(__file__).resolve().parent
    python_path = runtime.get('python_path', '').strip()
    exe_path = runtime.get('exe_path', '').strip()

    if python_path:
        python_file = Path(to_windows_path(python_path))
        if not python_file.exists():
            return '', f'python_path 不存在：{python_file}'
        python_launcher = pick_python_launcher(python_file)
        main_py = (base_dir / 'main.py').resolve()
        if not main_py.exists():
            return '', f'main.py 不存在：{main_py}'
        return f'"{to_windows_path(python_launcher)}" "{to_windows_path(main_py)}" "%1"', ''

    if exe_path:
        exe_file = Path(to_windows_path(exe_path))
        if not exe_file.is_absolute():
            exe_file = (base_dir / exe_file).resolve()
        if not exe_file.exists():
            return '', f'exe_path 不存在：{exe_file}'
        return f'"{to_windows_path(exe_file)}" "%1"', ''

    return '', 'default.toml 未配置 python_path 或 exe_path'


def set_registry_values(config: dict) -> bool:
    defaults = config.get('defaults', {})
    runtime = config.get('runtime', {})
    hotkey = defaults.get('menu_hotkey', '2').strip() or '2'
    icon_path = runtime.get('icon_path', '').strip()

    command, error = resolve_command(runtime)
    if not command:
        show_message(
            '未添加右键菜单：\n\n'
            f'{error}\n\n'
            '请在 default.toml 的 [runtime] 中配置有效路径：\n'
            '- python_path = "..."（优先，执行 path\\to\\python.exe main.py）\n'
            '- 或 exe_path = "..."（执行 path\\to\\main.exe）\n\n'
            '删除右键菜单：\n'
            'python registry.py del',
            '目录行数 - 配置缺失'
        )
        return False

    with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, MENU_ROOT) as menu_key:
        winreg.SetValueEx(menu_key, '', 0, winreg.REG_SZ, f'目录行数 (&{hotkey})')
        if icon_path:
            icon_file = Path(to_windows_path(icon_path))
            if not icon_file.is_absolute():
                icon_file = (Path(__file__).resolve().parent / icon_file).resolve()
            if not icon_file.exists():
                show_message(f'图标路径不存在，已忽略：{icon_file}', '目录行数 - 图标路径无效')
            else:
                winreg.SetValueEx(menu_key, 'Icon', 0, winreg.REG_SZ, to_windows_path(icon_file))

    with winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, MENU_ROOT + r'\command') as command_key:
        winreg.SetValueEx(command_key, '', 0, winreg.REG_SZ, command)

    return True


def delete_key_tree(root, sub_key: str) -> None:
    with winreg.OpenKey(root, sub_key, 0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
        while True:
            try:
                child = winreg.EnumKey(key, 0)
                delete_key_tree(root, sub_key + '\\' + child)
            except OSError:
                break
    winreg.DeleteKey(root, sub_key)


def delete_registry_values() -> bool:
    try:
        delete_key_tree(winreg.HKEY_CLASSES_ROOT, MENU_ROOT)
        return True
    except FileNotFoundError:
        return True


def main() -> int:
    action = 'add' if len(sys.argv) < 2 else sys.argv[1].strip().lower()
    if action not in {'add', 'del'}:
        print('Usage: python registry.py [add|del]')
        return 2

    try:
        if action == 'add':
            ok = set_registry_values(load_config())
            if ok:
                print('已添加右键菜单。')
            return 0 if ok else 1

        ok = delete_registry_values()
        if ok:
            print('已删除右键菜单。')
        return 0 if ok else 1
    except PermissionError:
        show_message('权限不足，请用管理员身份运行。', '目录行数 - 权限不足')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
