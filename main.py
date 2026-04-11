"""
$ cd program
$ pyinstaller ../main.py -F --noconsole
"""
import os
import sys
from pathlib import Path
from typing import Optional

from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QIcon
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox

from tree import tree
from ui_main import Ui_MainWindow
from utils import tomllib


def _config_path() -> Path:
    if getattr(sys, 'frozen', False):
        base_dir = Path(sys.executable).resolve().parent
    else:
        base_dir = Path(__file__).resolve().parent
    return base_dir / 'default.toml'


def _load_default_texts() -> tuple[str, str]:
    default_suffixes = 'py ipynb c h cpp m'
    default_excluded = r'\.idea cmake-build-debug \.vs.*'
    config_path = _config_path()
    if tomllib is None or not config_path.exists():
        return default_suffixes, default_excluded
    try:
        with open(config_path, 'rb') as infile:
            data = tomllib.load(infile)
        defaults = data.get('defaults', {}) if isinstance(data, dict) else {}
        suffixes = defaults.get('suffixes', default_suffixes)
        excluded = defaults.get('excluded', default_excluded)
        return str(suffixes), str(excluded)
    except Exception:
        return default_suffixes, default_excluded


def _load_icon_path() -> str:
    config_path = _config_path()
    if tomllib is None or not config_path.exists():
        return ''
    try:
        with open(config_path, 'rb') as infile:
            data = tomllib.load(infile)
        runtime = data.get('runtime', {}) if isinstance(data, dict) else {}
        return str(runtime.get('icon_path', '')).strip()
    except Exception:
        return ''


def _resolve_icon_file(icon_path: str) -> Optional[Path]:
    if not icon_path:
        return None
    icon_file = Path(icon_path)
    if not icon_file.is_absolute():
        icon_file = _config_path().parent / icon_file
    icon_file = icon_file.resolve()
    if not icon_file.exists():
        return None
    return icon_file


def _set_app_user_model_id() -> None:
    if os.name != 'nt':
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('DirFileLines.App')
    except Exception:
        pass


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, initial_dir: str = ''):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("目录文件行数")

        suffixes_text, excluded_text = _load_default_texts()
        self.le_suffixes.setText(suffixes_text)
        self.le_excluded.setText(excluded_text)
        if initial_dir:
            self.le_dirpath.setText(initial_dir)

        self.btn_query.clicked.connect(self.on_query)
        self.le_dirpath.returnPressed.connect(self.on_query)
        self.setAcceptDrops(True)

    def on_query(self):
        try:
            self.te_result.setText(tree(
                self.le_dirpath.text().strip("'" '"'),
                recursive=self.cb_recursive.isChecked(),
                display=self.cb_show_details.isChecked(),
                suffixes=self.le_suffixes.text().split(),
                excluded=self.le_excluded.text().split()
            ))
        except Exception as e:
            QMessageBox.critical(self, '错误', '查询失败: ' + str(e))

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():  # typically contains urls
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            event.accept()
            urls = event.mimeData().urls()
            if len(urls) > 1:
                QMessageBox.warning(self, '警告', f'只能拖入一个文件夹, 但是拖入了 {len(urls)} 个文件/文件夹')
            else:
                self.le_dirpath.setText(urls[0].toLocalFile())
                self.on_query()
        else:
            super().dropEvent(event)


def main():
    _set_app_user_model_id()
    app = QApplication(sys.argv)
    icon_path = _load_icon_path()
    icon_file = _resolve_icon_file(icon_path)
    app_icon = QIcon(str(icon_file)) if icon_file is not None else QIcon()
    if not app_icon.isNull():
        app.setWindowIcon(app_icon)

    initial_dir = ''
    if len(sys.argv) > 1:
        first_arg = sys.argv[1].strip('"')
        if first_arg and os.path.isdir(first_arg):
            initial_dir = first_arg

    window = MainWindow(initial_dir=initial_dir)
    if not app_icon.isNull():
        window.setWindowIcon(app_icon)
    window.show()
    if initial_dir:
        window.on_query()
    app.exec()  # can't use exit in pyinstaller


if __name__ == '__main__':
    main()
