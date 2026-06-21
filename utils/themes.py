class AppTheme:
    PRIMARY_COLOR = "#3498db"
    SUCCESS_COLOR = "#27ae60"
    WARNING_COLOR = "#f39c12"
    DANGER_COLOR = "#e74c3c"
    INFO_COLOR = "#17a2b8"

    BG_COLOR = "#f5f7fa"
    CARD_COLOR = "#ffffff"
    TEXT_COLOR = "#2c3e50"
    TEXT_SECONDARY = "#7f8c8d"
    BORDER_COLOR = "#e1e8ed"

    NAV_BG = "#2c3e50"
    NAV_TEXT = "#ecf0f1"
    NAV_ACTIVE = "#3498db"

    MASTERED_COLOR = "#27ae60"
    DOUBTFUL_COLOR = "#f39c12"
    NOT_UNDERSTAND_COLOR = "#e74c3c"

    STATUS_MAP = {
        "mastered": ("已掌握", MASTERED_COLOR),
        "doubtful": ("存疑", WARNING_COLOR),
        "not_understand": ("未懂", DANGER_COLOR)
    }

    @classmethod
    def get_status_text(cls, status: str) -> str:
        return cls.STATUS_MAP.get(status, (status, cls.TEXT_COLOR))[0]

    @classmethod
    def get_status_color(cls, status: str) -> str:
        return cls.STATUS_MAP.get(status, (status, cls.TEXT_COLOR))[1]

    @classmethod
    def get_stylesheet(cls) -> str:
        return f"""
        QMainWindow, QWidget {{
            background-color: {cls.BG_COLOR};
            color: {cls.TEXT_COLOR};
            font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
            font-size: 13px;
        }}
        QMenuBar {{
            background-color: {cls.CARD_COLOR};
            border-bottom: 1px solid {cls.BORDER_COLOR};
            padding: 2px;
        }}
        QMenuBar::item {{
            padding: 6px 12px;
            background: transparent;
        }}
        QMenuBar::item:selected {{
            background-color: {cls.PRIMARY_COLOR};
            color: white;
        }}
        QMenu {{
            background-color: {cls.CARD_COLOR};
            border: 1px solid {cls.BORDER_COLOR};
        }}
        QMenu::item {{
            padding: 6px 30px;
        }}
        QMenu::item:selected {{
            background-color: {cls.PRIMARY_COLOR};
            color: white;
        }}
        QPushButton {{
            background-color: {cls.PRIMARY_COLOR};
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: 500;
        }}
        QPushButton:hover {{
            background-color: #2980b9;
        }}
        QPushButton:pressed {{
            background-color: #1a5276;
        }}
        QPushButton[success="true"] {{
            background-color: {cls.SUCCESS_COLOR};
        }}
        QPushButton[success="true"]:hover {{
            background-color: #219150;
        }}
        QPushButton[warning="true"] {{
            background-color: {cls.WARNING_COLOR};
        }}
        QPushButton[danger="true"] {{
            background-color: {cls.DANGER_COLOR};
        }}
        QPushButton[danger="true"]:hover {{
            background-color: #c0392b;
        }}
        QLineEdit, QTextEdit, QComboBox, QSpinBox {{
            background-color: {cls.CARD_COLOR};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 4px;
            padding: 6px 10px;
            selection-background-color: {cls.PRIMARY_COLOR};
        }}
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
            border: 1px solid {cls.PRIMARY_COLOR};
        }}
        QListWidget, QTableWidget, QTreeWidget {{
            background-color: {cls.CARD_COLOR};
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 4px;
        }}
        QListWidget::item:selected, QTableWidget::item:selected {{
            background-color: {cls.PRIMARY_COLOR};
            color: white;
        }}
        QTabWidget::pane {{
            border: 1px solid {cls.BORDER_COLOR};
            background-color: {cls.CARD_COLOR};
        }}
        QTabBar::tab {{
            background-color: {cls.BG_COLOR};
            padding: 8px 20px;
            border: 1px solid {cls.BORDER_COLOR};
            border-bottom: none;
        }}
        QTabBar::tab:selected {{
            background-color: {cls.CARD_COLOR};
            color: {cls.PRIMARY_COLOR};
        }}
        QLabel[title="true"] {{
            font-size: 18px;
            font-weight: bold;
            color: {cls.TEXT_COLOR};
        }}
        QLabel[subtitle="true"] {{
            font-size: 14px;
            color: {cls.TEXT_SECONDARY};
        }}
        QGroupBox {{
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 10px;
            background-color: {cls.CARD_COLOR};
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 6px;
            font-weight: bold;
        }}
        QProgressBar {{
            border: 1px solid {cls.BORDER_COLOR};
            border-radius: 4px;
            text-align: center;
            background-color: {cls.CARD_COLOR};
        }}
        QProgressBar::chunk {{
            background-color: {cls.PRIMARY_COLOR};
            border-radius: 3px;
        }}
        QScrollBar:vertical {{
            background: {cls.BG_COLOR};
            width: 8px;
        }}
        QScrollBar::handle:vertical {{
            background: #bdc3c7;
            border-radius: 4px;
            min-height: 20px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: #95a5a6;
        }}
        """
