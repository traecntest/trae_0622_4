#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
考研数学智错本 - 桌面应用程序入口
基于PySide6的MVC架构桌面应用
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication, QSplashScreen, QMessageBox
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap, QFont, QIcon

from models.database import init_db
from views import LoginDialog, MainWindow
from data.init_data import init_test_data


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("考研数学智错本")
    app.setOrganizationName("KaoyanMath")
    app.setApplicationVersion("1.0.0")

    try:
        app.setFont(QFont("Microsoft YaHei", 10))
    except Exception:
        pass

    try:
        init_db()
        init_test_data()
    except Exception as e:
        QMessageBox.critical(None, "数据库初始化失败", f"数据库初始化出错：\n{str(e)}")
        sys.exit(1)

    splash = QSplashScreen()
    splash.setStyleSheet("""
        QSplashScreen {
            background-color: #3498db;
            color: white;
        }
    """)
    splash_pix = QPixmap(500, 300)
    splash_pix.fill(Qt.transparent)
    splash.setPixmap(splash_pix)
    splash.showMessage(
        "  考研数学智错本 v1.0.0\n\n  正在加载...",
        Qt.AlignCenter | Qt.AlignVCenter,
        Qt.white
    )
    splash.show()
    app.processEvents()

    def show_login():
        splash.finish(None)
        _show_login_dialog(app)

    QTimer.singleShot(800, show_login)

    sys.exit(app.exec())


def _show_login_dialog(app):
    login_dialog = LoginDialog()
    if login_dialog.exec() == LoginDialog.Accepted and login_dialog.current_user:
        main_window = MainWindow(login_dialog.current_user)

        def _on_logout():
            main_window.close()
            QTimer.singleShot(100, lambda: _show_login_dialog(app))

        main_window.logout_requested.connect(_on_logout)
        main_window.show()
    else:
        app.quit()


if __name__ == "__main__":
    main()
