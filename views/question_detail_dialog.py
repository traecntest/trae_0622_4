from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QComboBox, QLineEdit, QMessageBox, QGroupBox,
    QFormLayout
)
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from utils import MathRenderer, AppTheme
from services import WrongQuestionService, QuestionService


class QuestionDetailDialog(QDialog):
    def __init__(self, wrong_question_id: int, user_id: int, parent=None):
        super().__init__(parent)
        self.wq_id = wrong_question_id
        self.user_id = user_id
        self.wq_service = WrongQuestionService()
        self.q_service = QuestionService()
        self.wq = self.wq_service.get_wrong_question_by_id(wrong_question_id)
        self._init_ui()
        self._load_data()

    def _init_ui(self):
        self.setWindowTitle("错题详情")
        self.resize(800, 700)

        layout = QVBoxLayout(self)

        title_label = QLabel("错题详情")
        title_label.setProperty("title", True)
        layout.addWidget(title_label)

        question_group = QGroupBox("题目内容")
        q_layout = QVBoxLayout(question_group)

        self.question_type_label = QLabel()
        self.question_content = QLabel()
        self.question_content.setWordWrap(True)
        self.question_content.setTextFormat(Qt.RichText)

        self.options_label = QLabel()
        self.options_label.setWordWrap(True)
        self.options_label.setTextFormat(Qt.RichText)
        self.options_label.setStyleSheet("padding: 10px; background: #f8f9fa; border-radius: 4px;")

        self.correct_answer_label = QLabel()
        self.correct_answer_label.setStyleSheet(f"color: {AppTheme.SUCCESS_COLOR}; font-weight: bold; padding: 5px;")

        self.analysis_label = QLabel()
        self.analysis_label.setWordWrap(True)
        self.analysis_label.setTextFormat(Qt.RichText)

        q_layout.addWidget(self.question_type_label)
        q_layout.addWidget(self.question_content)
        q_layout.addWidget(self.options_label)
        q_layout.addWidget(self.correct_answer_label)
        q_layout.addWidget(self.analysis_label)

        layout.addWidget(question_group)

        user_answer_group = QGroupBox("答题信息")
        ua_layout = QFormLayout(user_answer_group)

        self.user_answer_label = QLabel()
        self.error_reason_label = QLabel()
        self.error_tags_label = QLabel()
        self.review_count_label = QLabel()

        ua_layout.addRow("你的答案：", self.user_answer_label)
        ua_layout.addRow("错误原因：", self.error_reason_label)
        ua_layout.addRow("错误标签：", self.error_tags_label)
        ua_layout.addRow("复习次数：", self.review_count_label)

        layout.addWidget(user_answer_group)

        action_group = QGroupBox("管理操作")
        act_layout = QFormLayout(action_group)

        self.status_combo = QComboBox()
        self.status_combo.addItem("已掌握", "mastered")
        self.status_combo.addItem("存疑", "doubtful")
        self.status_combo.addItem("未懂", "not_understand")

        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("添加学习笔记...")
        self.notes_edit.setMaximumHeight(80)

        self.video_url_edit = QLineEdit()
        self.video_url_edit.setPlaceholderText("关联视频URL（如B站链接）")

        self.open_video_btn = QPushButton("打开关联视频")
        self.open_video_btn.setProperty("info", True)
        self.open_video_btn.clicked.connect(self._open_video)

        act_layout.addRow("掌握状态：", self.status_combo)
        act_layout.addRow("学习笔记：", self.notes_edit)
        act_layout.addRow("关联视频：", self.video_url_edit)
        act_layout.addRow("", self.open_video_btn)

        layout.addWidget(action_group)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        save_btn = QPushButton("保存修改")
        save_btn.setProperty("success", True)
        save_btn.clicked.connect(self._save_changes)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

    def _load_data(self):
        if not self.wq or not self.wq.question:
            QMessageBox.critical(self, "错误", "错题数据加载失败")
            return

        q = self.wq.question
        self.question_type_label.setText(f"<b>【{q.question_type}】</b> 第{q.question_number}题  （{q.score}分）")
        self.question_content.setText(MathRenderer.format_question_text(q.content))

        if q.options:
            self.options_label.setText(MathRenderer.format_question_text(q.options.replace('\n', '<br>')))
        else:
            self.options_label.setVisible(False)

        self.correct_answer_label.setText(f"正确答案：{q.correct_answer}")

        if q.analysis:
            self.analysis_label.setText(MathRenderer.format_analysis_text(q.analysis))
        else:
            self.analysis_label.setVisible(False)

        self.user_answer_label.setText(self.wq.user_answer or "未作答")
        self.user_answer_label.setStyleSheet(f"color: {AppTheme.DANGER_COLOR}; font-weight: bold;")
        self.error_reason_label.setText(self.wq.error_reason or "未标记")
        self.error_tags_label.setText(self.wq.error_tags or "无")
        self.review_count_label.setText(str(self.wq.review_count))

        index = self.status_combo.findData(self.wq.master_status)
        if index >= 0:
            self.status_combo.setCurrentIndex(index)

        self.notes_edit.setPlainText(self.wq.notes or "")
        self.video_url_edit.setText(self.wq.related_video_url or "")

    def _open_video(self):
        url = self.video_url_edit.text().strip()
        if url:
            QDesktopServices.openUrl(QUrl(url))
        else:
            QMessageBox.information(self, "提示", "请先设置关联视频URL")

    def _save_changes(self):
        status = self.status_combo.currentData()
        notes = self.notes_edit.toPlainText().strip()
        video_url = self.video_url_edit.text().strip()

        self.wq_service.update_master_status(self.wq_id, status)
        self.wq_service.update_notes(self.wq_id, notes)
        self.wq_service.update_video_url(self.wq_id, video_url)

        QMessageBox.information(self, "成功", "保存成功！")
        self.accept()

    def closeEvent(self, event):
        self.wq_service.close()
        self.q_service.close()
        super().closeEvent(event)
