from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QStackedWidget, QFrame, QMessageBox, QApplication, QStatusBar, QMenu
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon, QAction, QFont
from utils import AppTheme
from views.practice_center import PracticeCenter
from views.wrong_book import WrongBook
from views.statistics_page import StatisticsPage
from views.settings_page import SettingsPage


class NavButton(QPushButton):
    def __init__(self, text: str, icon_text: str = ""):
        super().__init__()
        self._icon_text = icon_text
        self._text = text
        self._is_active = False
        self.setMinimumHeight(52)
        self.setCursor(Qt.PointingHandCursor)
        self._update_style()

    def set_active(self, active: bool):
        self._is_active = active
        self._update_style()

    def _update_style(self):
        if self._is_active:
            self.setStyleSheet(f"""
                NavButton {{
                    background-color: {AppTheme.NAV_ACTIVE};
                    color: white;
                    border: none;
                    border-left: 4px solid white;
                    padding: 10px 20px;
                    text-align: left;
                    font-size: 14px;
                    font-weight: 500;
                }}
                NavButton:hover {{
                    background-color: {AppTheme.NAV_ACTIVE};
                }}
            """)
        else:
            self.setStyleSheet(f"""
                NavButton {{
                    background-color: transparent;
                    color: {AppTheme.NAV_TEXT};
                    border: none;
                    border-left: 4px solid transparent;
                    padding: 10px 20px;
                    text-align: left;
                    font-size: 14px;
                }}
                NavButton:hover {{
                    background-color: #34495e;
                    color: white;
                }}
            """)

        if self._icon_text:
            self.setText(f"  {self._icon_text}    {self._text}")
        else:
            self.setText(f"  {self._text}")


class MainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self._init_ui()
        self._create_menu_bar()
        self._create_status_bar()
        self._switch_page(0)

    def _init_ui(self):
        self.setWindowTitle("考研数学智错本 - 高效备考助手")
        self.setMinimumSize(1200, 780)
        self.resize(1366, 868)
        self.setStyleSheet(AppTheme.get_stylesheet())

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        nav_panel = QFrame()
        nav_panel.setFixedWidth(220)
        nav_panel.setStyleSheet(f"background-color: {AppTheme.NAV_BG};")

        nav_layout = QVBoxLayout(nav_panel)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(2)

        logo_area = QWidget()
        logo_layout = QVBoxLayout(logo_area)
        logo_layout.setContentsMargins(20, 25, 20, 20)

        app_name = QLabel("考研数学智错本")
        app_name.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        app_name.setStyleSheet(f"color: white;")

        app_subtitle = QLabel("Math Error Notebook")
        app_subtitle.setStyleSheet("color: #95a5a6; font-size: 11px;")

        logo_layout.addWidget(app_name)
        logo_layout.addWidget(app_subtitle)
        nav_layout.addWidget(logo_area)

        nav_line = QFrame()
        nav_line.setFrameShape(QFrame.HLine)
        nav_line.setStyleSheet(f"background-color: #34495e; max-height: 1px;")
        nav_layout.addWidget(nav_line)

        user_area = QWidget()
        user_layout = QVBoxLayout(user_area)
        user_layout.setContentsMargins(20, 15, 20, 15)

        user_name = QLabel(f"👤  {self.current_user.username}")
        user_name.setStyleSheet("color: #ecf0f1; font-size: 13px; font-weight: 500;")

        user_status = QLabel("已登录")
        user_status.setStyleSheet("color: #27ae60; font-size: 11px;")

        user_layout.addWidget(user_name)
        user_layout.addWidget(user_status)
        nav_layout.addWidget(user_area)

        nav_line2 = QFrame()
        nav_line2.setFrameShape(QFrame.HLine)
        nav_line2.setStyleSheet(f"background-color: #34495e; max-height: 1px;")
        nav_layout.addWidget(nav_line2)

        nav_buttons_area = QWidget()
        nav_buttons_layout = QVBoxLayout(nav_buttons_area)
        nav_buttons_layout.setContentsMargins(0, 10, 0, 10)
        nav_buttons_layout.setSpacing(2)

        self.nav_buttons = []

        self.btn_practice = NavButton("刷题中心", "📝")
        self.btn_practice.clicked.connect(lambda: self._switch_page(0))
        self.nav_buttons.append(self.btn_practice)

        self.btn_wrong = NavButton("我的错题本", "📕")
        self.btn_wrong.clicked.connect(lambda: self._switch_page(1))
        self.nav_buttons.append(self.btn_wrong)

        self.btn_stats = NavButton("数据统计", "📊")
        self.btn_stats.clicked.connect(lambda: self._switch_page(2))
        self.nav_buttons.append(self.btn_stats)

        self.btn_settings = NavButton("设置", "⚙")
        self.btn_settings.clicked.connect(lambda: self._switch_page(3))
        self.nav_buttons.append(self.btn_settings)

        for btn in self.nav_buttons:
            nav_buttons_layout.addWidget(btn)

        nav_buttons_layout.addStretch()

        logout_area = QWidget()
        logout_layout = QVBoxLayout(logout_area)
        logout_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_logout = NavButton("退出登录", "🚪")
        self.btn_logout.setMinimumHeight(48)
        self.btn_logout.clicked.connect(self._do_logout)
        logout_layout.addWidget(self.btn_logout)

        nav_buttons_layout.addWidget(logout_area)
        nav_layout.addWidget(nav_buttons_area, 1)

        main_layout.addWidget(nav_panel)

        content_panel = QWidget()
        content_layout = QVBoxLayout(content_panel)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.practice_center = PracticeCenter(self.current_user.id)
        self.wrong_book = WrongBook(self.current_user.id)
        self.statistics_page = StatisticsPage(self.current_user.id)
        self.settings_page = SettingsPage(self.current_user.id)

        self.practice_center.data_updated.connect(self._on_data_updated)
        self.wrong_book.data_updated.connect(self._on_data_updated)

        self.page_stack = QStackedWidget()
        self.page_stack.addWidget(self.practice_center)
        self.page_stack.addWidget(self.wrong_book)
        self.page_stack.addWidget(self.statistics_page)
        self.page_stack.addWidget(self.settings_page)

        content_layout.addWidget(self.page_stack, 1)

        main_layout.addWidget(content_panel, 1)

    def _create_menu_bar(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("文件(&F)")

        act_import = QAction("导入题目...", self)
        act_import.setShortcut("Ctrl+I")
        act_import.triggered.connect(self._import_questions)
        file_menu.addAction(act_import)

        act_export = QAction("导出错题...", self)
        act_export.setShortcut("Ctrl+E")
        act_export.triggered.connect(self._export_wrong)
        file_menu.addAction(act_export)

        file_menu.addSeparator()

        act_exit = QAction("退出", self)
        act_exit.setShortcut("Ctrl+Q")
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_exit)

        edit_menu = menubar.addMenu("编辑(&E)")

        act_add_question = QAction("添加题目...", self)
        act_add_question.setShortcut("Ctrl+N")
        act_add_question.triggered.connect(self._add_question)
        edit_menu.addAction(act_add_question)

        edit_menu.addSeparator()

        act_find = QAction("查找题目...", self)
        act_find.setShortcut("Ctrl+F")
        act_find.triggered.connect(self._find_question)
        edit_menu.addAction(act_find)

        view_menu = menubar.addMenu("视图(&V)")

        act_refresh = QAction("刷新数据", self)
        act_refresh.setShortcut("F5")
        act_refresh.triggered.connect(self._refresh_all)
        view_menu.addAction(act_refresh)

        view_menu.addSeparator()

        act_fullscreen = QAction("全屏模式", self)
        act_fullscreen.setShortcut("F11")
        act_fullscreen.triggered.connect(self._toggle_fullscreen)
        view_menu.addAction(act_fullscreen)

        help_menu = menubar.addMenu("帮助(&H)")

        act_about = QAction("关于", self)
        act_about.triggered.connect(self._show_about)
        help_menu.addAction(act_about)

        act_shortcuts = QAction("快捷键说明", self)
        act_shortcuts.triggered.connect(self._show_shortcuts)
        help_menu.addAction(act_shortcuts)

    def _create_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.status_label = QLabel(f"欢迎使用考研数学智错本 | 当前用户：{self.current_user.username}")
        self.status_label.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; padding: 0 10px;")
        self.status_bar.addWidget(self.status_label)

        self.tip_label = QLabel("提示：双击错题可查看详情")
        self.tip_label.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; padding: 0 10px;")
        self.status_bar.addPermanentWidget(self.tip_label)

    def _switch_page(self, index):
        for i, btn in enumerate(self.nav_buttons):
            btn.set_active(i == index)
        self.btn_logout.set_active(False)
        self.page_stack.setCurrentIndex(index)

        if index == 1:
            self.wrong_book.refresh_data()
        elif index == 2:
            self.statistics_page.refresh_data()

        page_names = ["刷题中心", "我的错题本", "数据统计", "设置"]
        self.status_label.setText(f"欢迎使用考研数学智错本 | 当前用户：{self.current_user.username} | {page_names[index]}")

    def _on_data_updated(self):
        try:
            self.wrong_book.refresh_data()
            self.statistics_page.refresh_data()
        except Exception:
            pass

    def _do_logout(self):
        reply = QMessageBox.question(
            self, "确认退出",
            "确定要退出登录吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.logout_requested.emit()
            self.close()

    def _import_questions(self):
        QMessageBox.information(self, "导入题目", "题目导入功能开发中...\n\n您可以通过粘贴文本或导入PDF来批量添加题目。")

    def _export_wrong(self):
        QMessageBox.information(self, "导出错题", "错题导出功能开发中...\n\n支持导出为JSON/PDF格式。")

    def _add_question(self):
        self._switch_page(0)
        QMessageBox.information(self, "添加题目", "请在刷题中心或设置中添加题目。\n\n手动录入功能即将开放。")

    def _find_question(self):
        self._switch_page(1)
        QMessageBox.information(self, "查找题目", "请在错题本的搜索框中输入关键词进行搜索。")

    def _refresh_all(self):
        self._on_data_updated()
        self.status_bar.showMessage("数据已刷新", 3000)

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _show_about(self):
        QMessageBox.about(
            self, "关于考研数学智错本",
            """
            <h3>考研数学智错本 v1.0.0</h3>
            <p>一款专为考研数学备考设计的智能错题管理系统。</p>
            <p><b>核心功能：</b></p>
            <ul>
                <li>📝 智能刷题中心（含考场计时）</li>
                <li>📕 错题自动归集与分类</li>
                <li>📊 薄弱知识点数据分析</li>
                <li>⏰ 艾宾浩斯遗忘曲线复习提醒</li>
                <li>🎬 外部视频资源关联</li>
                <li>☁ 云端多端同步</li>
            </ul>
            <p style='color:#7f8c8d; font-size:12px;'>
            技术栈：Python 3.10 + PySide6 + SQLAlchemy + SQLite + Matplotlib
            </p>
            """
        )

    def _show_shortcuts(self):
        QMessageBox.information(
            self, "快捷键说明",
            """
            <b>全局快捷键：</b><br>
            Ctrl + I &nbsp;&nbsp; 导入题目<br>
            Ctrl + E &nbsp;&nbsp; 导出错题<br>
            Ctrl + N &nbsp;&nbsp; 添加题目<br>
            Ctrl + F &nbsp;&nbsp; 查找题目<br>
            Ctrl + Q &nbsp;&nbsp; 退出程序<br>
            F5 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 刷新数据<br>
            F11 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 全屏切换<br><br>
            <b>答题快捷键：</b><br>
            数字键 1-4 &nbsp;&nbsp; 选择选项A-D<br>
            Ctrl + ← &nbsp;&nbsp;&nbsp; 上一题<br>
            Ctrl + → &nbsp;&nbsp;&nbsp; 下一题
            """
        )

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, "确认退出",
            "确定要退出考研数学智错本吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
