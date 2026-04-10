"""
$ cd program
$ pyinstaller ../main.py -F --noconsole
"""
import os
import importlib
import subprocess
import sys
from pathlib import Path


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

from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox

from tree import tree
from ui_main import Ui_MainWindow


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
    app = QApplication(sys.argv)
    initial_dir = ''
    if len(sys.argv) > 1:
        first_arg = sys.argv[1].strip('"')
        if first_arg and os.path.isdir(first_arg):
            initial_dir = first_arg

    window = MainWindow(initial_dir=initial_dir)
    window.show()
    if initial_dir:
        window.on_query()
    app.exec()  # can't use exit in pyinstaller


if __name__ == '__main__':
    main()
