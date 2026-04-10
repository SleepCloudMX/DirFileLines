"""
$ cd program
$ pyinstaller ../main.py -F --noconsole
"""
import sys

from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox

from tree import tree
from ui_main import Ui_MainWindow


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("目录文件行数")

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
    window = MainWindow()
    window.show()
    app.exec()  # can't use exit in pyinstaller


if __name__ == '__main__':
    main()
