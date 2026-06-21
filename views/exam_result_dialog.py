from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QPushButton, QHeaderView, QProgressBar,
    QGroupBox, QGridLayout, QAbstractItemView
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from utils import AppTheme


class ExamResultDialog(QDialog):
    def __init__(self, result: dict, parent=None):
        super().__init__(parent)
        self.result = result
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("答题结果")
        self.resize(750, 600)

        layout = QVBoxLayout(self)

        title = QLabel("答题结果汇总")
        title.setProperty("title", True)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        stats_group = QGroupBox("总体统计")
        stats_layout = QGridLayout(stats_group)

        total_score = QLabel(f"得分：<b style='color:{AppTheme.PRIMARY_COLOR}; font-size:20px;'>{self.result['total_score']}</b> / {self.result['max_score']}")
        accuracy = QLabel(f"正确率：<b>{self.result['accuracy']}%</b>")
        correct_count = QLabel(f"答对：<b style='color:{AppTheme.SUCCESS_COLOR};'>{self.result['correct_count']}</b> 题")
        wrong_count = QLabel(f"答错：<b style='color:{AppTheme.DANGER_COLOR};'>{self.result['total_count'] - self.result['correct_count']}</b> 题")
        time_label = QLabel(f"用时：<b>{self._format_time(self.result['time_spent'])}</b>")

        progress = QProgressBar()
        progress.setRange(0, 100)
        progress.setValue(int(self.result['accuracy']))
        progress.setFormat(f"{self.result['accuracy']}%")

        stats_layout.addWidget(total_score, 0, 0)
        stats_layout.addWidget(accuracy, 0, 1)
        stats_layout.addWidget(correct_count, 1, 0)
        stats_layout.addWidget(wrong_count, 1, 1)
        stats_layout.addWidget(time_label, 2, 0)
        stats_layout.addWidget(progress, 2, 1, 1, 2)

        layout.addWidget(stats_group)

        detail_group = QGroupBox("详细结果")
        detail_layout = QVBoxLayout(detail_group)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["题号", "题型", "你的答案", "正确答案", "得分", "结果"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)

        details = self.result.get("details", [])
        self.table.setRowCount(len(details))

        for row, d in enumerate(details):
            self.table.setItem(row, 0, QTableWidgetItem(str(d["question_number"])))
            self.table.setItem(row, 2, QTableWidgetItem(d["user_answer"] or "未作答"))
            self.table.setItem(row, 3, QTableWidgetItem(d["correct_answer"] or "-"))
            self.table.setItem(row, 4, QTableWidgetItem(str(d["score"])))

            if d["is_correct"]:
                result_item = QTableWidgetItem("✓ 正确")
                result_item.setForeground(QColor(AppTheme.SUCCESS_COLOR))
            else:
                result_item = QTableWidgetItem("✗ 错误")
                result_item.setForeground(QColor(AppTheme.DANGER_COLOR))
            result_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 5, result_item)

            for col in range(6):
                item = self.table.item(row, col)
                if item:
                    item.setTextAlignment(Qt.AlignCenter)

        detail_layout.addWidget(self.table)
        layout.addWidget(detail_group)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        ok_btn = QPushButton("确定")
        ok_btn.setProperty("success", True)
        ok_btn.clicked.connect(self.accept)

        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

    @staticmethod
    def _format_time(seconds: int) -> str:
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        if h > 0:
            return f"{h}小时{m}分{s}秒"
        elif m > 0:
            return f"{m}分{s}秒"
        else:
            return f"{s}秒"
