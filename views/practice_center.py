from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QListWidget, QListWidgetItem, QStackedWidget, QTextEdit, QButtonGroup,
    QRadioButton, QGroupBox, QMessageBox, QSplitter, QFrame, QScrollArea
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from utils import MathRenderer, AppTheme, Timer
from services import QuestionService, ExamService, WrongQuestionService
from views.exam_result_dialog import ExamResultDialog


class PracticeCenter(QWidget):
    data_updated = Signal()

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.question_service = QuestionService()
        self.exam_service = ExamService()
        self.wq_service = WrongQuestionService()
        self.current_paper = None
        self.current_questions = []
        self.current_question_index = 0
        self.answers = {}
        self.timer = None
        self._init_ui()
        self._load_papers()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = QFrame()
        top_bar.setStyleSheet(f"background-color: {AppTheme.CARD_COLOR}; border-bottom: 1px solid {AppTheme.BORDER_COLOR};")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 12, 20, 12)

        title_label = QLabel("刷题中心")
        title_label.setProperty("title", True)
        top_layout.addWidget(title_label)

        top_layout.addStretch()

        self.paper_combo = QComboBox()
        self.paper_combo.setMinimumWidth(350)
        self.paper_combo.currentIndexChanged.connect(self._on_paper_selected)
        top_layout.addWidget(QLabel("选择试卷："))
        top_layout.addWidget(self.paper_combo)

        self.timer_label = QLabel("03:00:00")
        self.timer_label.setFont(QFont("Arial", 22, QFont.Bold))
        self.timer_label.setStyleSheet(f"color: {AppTheme.PRIMARY_COLOR}; padding: 0 20px;")
        top_layout.addWidget(self.timer_label)

        self.start_btn = QPushButton("开始答题")
        self.start_btn.setProperty("success", True)
        self.start_btn.clicked.connect(self._start_exam)
        top_layout.addWidget(self.start_btn)

        self.submit_btn = QPushButton("提交试卷")
        self.submit_btn.setProperty("danger", True)
        self.submit_btn.setVisible(False)
        self.submit_btn.clicked.connect(self._submit_exam)
        top_layout.addWidget(self.submit_btn)

        layout.addWidget(top_bar)

        splitter = QSplitter(Qt.Horizontal)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(15, 15, 10, 15)

        nav_title = QLabel("题目导航")
        nav_title.setStyleSheet("font-weight: bold; padding-bottom: 8px;")
        left_layout.addWidget(nav_title)

        self.question_list = QListWidget()
        self.question_list.setSpacing(4)
        self.question_list.itemClicked.connect(self._on_question_clicked)
        left_layout.addWidget(self.question_list, 1)

        legend = QLabel("● 未作答  ● 已作答")
        legend.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        left_layout.addWidget(legend)

        splitter.addWidget(left_panel)

        right_panel = QWidget()
        self.right_layout = QVBoxLayout(right_panel)
        self.right_layout.setContentsMargins(10, 15, 15, 15)

        self.question_stack = QStackedWidget()
        self.right_layout.addWidget(self.question_stack, 1)

        empty_page = QWidget()
        empty_layout = QVBoxLayout(empty_page)
        empty_label = QLabel("请选择试卷并点击「开始答题」")
        empty_label.setAlignment(Qt.AlignCenter)
        empty_label.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 16px;")
        empty_layout.addWidget(empty_label)
        self.question_stack.addWidget(empty_page)

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        splitter.setSizes([200, 800])

        layout.addWidget(splitter, 1)

    def _load_papers(self):
        papers = self.question_service.get_all_exam_papers()
        self.paper_combo.clear()
        for p in papers:
            self.paper_combo.addItem(p.title, p.id)

    def _on_paper_selected(self, index):
        paper_id = self.paper_combo.itemData(index)
        if paper_id:
            self.current_paper = self.question_service.get_exam_paper_by_id(paper_id)

    def _start_exam(self):
        if not self.current_paper:
            QMessageBox.information(self, "提示", "请先选择一套试卷")
            return

        self.current_questions = self.question_service.get_questions_by_paper(self.current_paper.id)
        if not self.current_questions:
            QMessageBox.information(self, "提示", "该试卷暂无题目")
            return

        self.current_question_index = 0
        self.answers = {}

        while self.question_stack.count() > 1:
            self.question_stack.removeWidget(self.question_stack.widget(1))

        self.question_list.clear()
        for i, q in enumerate(self.current_questions):
            item = QListWidgetItem(f"第{i+1}题  [{q.question_type}]")
            item.setData(Qt.UserRole, i)
            self.question_list.addItem(item)

        for q in self.current_questions:
            page = self._create_question_page(q)
            self.question_stack.addWidget(page)

        self.timer = Timer(self.current_paper.duration * 60)
        self.timer.time_updated.connect(self._update_timer)
        self.timer.time_finished.connect(self._on_time_up)
        self.timer.start()

        self.start_btn.setVisible(False)
        self.submit_btn.setVisible(True)
        self.paper_combo.setEnabled(False)

        self._show_question(0)

    def _create_question_page(self, question):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(10, 10, 10, 10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(15)

        header = QLabel(f"<b style='font-size:16px;'>第{question.question_number}题  【{question.question_type}】</b>  <span style='color:#7f8c8d;'>（{question.score}分）</span>")
        content_layout.addWidget(header)

        q_label = QLabel()
        q_label.setWordWrap(True)
        q_label.setTextFormat(Qt.RichText)
        q_label.setText(MathRenderer.format_question_text(question.content))
        q_label.setStyleSheet("padding: 15px; background: white; border-radius: 6px; border: 1px solid #e1e8ed;")
        content_layout.addWidget(q_label)

        answer_area = QGroupBox("作答区域")
        answer_layout = QVBoxLayout(answer_area)

        if question.question_type == "选择题" and question.options:
            options = question.options.strip().split('\n')
            btn_group = QButtonGroup(answer_area)
            for opt in options:
                rb = QRadioButton(opt)
                rb.setStyleSheet("padding: 6px;")
                answer_layout.addWidget(rb)
                btn_group.addButton(rb)
                opt_key = opt.split('.')[0].strip()
                rb.toggled.connect(lambda checked, key=opt_key, qid=question.id: self._save_answer(qid, key) if checked else None)
        else:
            answer_edit = QTextEdit()
            answer_edit.setPlaceholderText("请输入你的答案...")
            answer_edit.setMaximumHeight(150)
            answer_edit.textChanged.connect(lambda: self._save_answer(question.id, self.sender().toPlainText()))
            answer_layout.addWidget(answer_edit)

        content_layout.addWidget(answer_area)

        mark_group = QGroupBox("标记掌握程度")
        mark_layout = QHBoxLayout(mark_group)

        self.marked_status = {question.id: None}

        btn_mastered = QPushButton("已掌握")
        btn_mastered.setProperty("success", True)
        btn_mastered.clicked.connect(lambda: self._mark_question(question.id, "mastered"))

        btn_doubtful = QPushButton("存疑")
        btn_doubtful.setProperty("warning", True)
        btn_doubtful.clicked.connect(lambda: self._mark_question(question.id, "doubtful"))

        btn_not_understand = QPushButton("未懂")
        btn_not_understand.setProperty("danger", True)
        btn_not_understand.clicked.connect(lambda: self._mark_question(question.id, "not_understand"))

        mark_layout.addWidget(btn_mastered)
        mark_layout.addWidget(btn_doubtful)
        mark_layout.addWidget(btn_not_understand)
        mark_layout.addStretch()

        content_layout.addWidget(mark_group)

        nav_buttons = QHBoxLayout()
        nav_buttons.addStretch()

        prev_btn = QPushButton("上一题")
        prev_btn.clicked.connect(lambda: self._prev_question())

        next_btn = QPushButton("下一题")
        next_btn.clicked.connect(lambda: self._next_question())

        nav_buttons.addWidget(prev_btn)
        nav_buttons.addWidget(next_btn)
        content_layout.addLayout(nav_buttons)

        content_layout.addStretch()

        scroll.setWidget(content)
        layout.addWidget(scroll)

        return page

    def _save_answer(self, question_id, answer):
        self.answers[question_id] = answer
        self._update_nav_item(question_id)

    def _mark_question(self, question_id, status):
        if not hasattr(self, 'question_marks'):
            self.question_marks = {}
        self.question_marks[question_id] = status
        QMessageBox.information(self, "标记成功", f"已标记为：{AppTheme.get_status_text(status)}")

    def _update_nav_item(self, question_id):
        for i in range(self.question_list.count()):
            item = self.question_list.item(i)
            idx = item.data(Qt.UserRole)
            q = self.current_questions[idx]
            if q.id == question_id and question_id in self.answers and self.answers[question_id].strip():
                item.setForeground(Qt.darkGreen)
                break

    def _show_question(self, index):
        self.current_question_index = index
        self.question_stack.setCurrentIndex(index + 1)
        self.question_list.setCurrentRow(index)

    def _on_question_clicked(self, item):
        index = item.data(Qt.UserRole)
        self._show_question(index)

    def _prev_question(self):
        if self.current_question_index > 0:
            self._show_question(self.current_question_index - 1)

    def _next_question(self):
        if self.current_question_index < len(self.current_questions) - 1:
            self._show_question(self.current_question_index + 1)

    def _update_timer(self, remaining_seconds):
        self.timer_label.setText(Timer.format_time(remaining_seconds))

    def _on_time_up(self):
        QMessageBox.warning(self, "时间到", "考试时间已结束，系统将自动提交您的试卷")
        self._submit_exam()

    def _submit_exam(self):
        if not self.current_questions:
            return

        reply = QMessageBox.question(
            self, "确认提交",
            f"确定要提交试卷吗？已完成 {len([a for a in self.answers.values() if a.strip()])}/{len(self.current_questions)} 题",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        if self.timer:
            self.timer.stop()
            elapsed = self.timer.elapsed_seconds
        else:
            elapsed = 0

        result = self.exam_service.submit_exam(
            self.user_id,
            self.current_paper.id,
            self.answers,
            elapsed
        )

        if hasattr(self, 'question_marks'):
            for qid, status in self.question_marks.items():
                if status in ("doubtful", "not_understand"):
                    user_ans = self.answers.get(qid, "")
                    self.wq_service.add_wrong_question(
                        self.user_id, qid,
                        user_answer=user_ans,
                        master_status=status
                    )

        for qid in result["wrong_question_ids"]:
            if qid not in (self.question_marks if hasattr(self, 'question_marks') else {}):
                user_ans = self.answers.get(qid, "")
                self.wq_service.add_wrong_question(
                    self.user_id, qid,
                    user_answer=user_ans,
                    master_status="not_understand"
                )

        dialog = ExamResultDialog(result, self)
        dialog.exec()

        self._reset_exam()
        self.data_updated.emit()

    def _reset_exam(self):
        self.current_paper = None
        self.current_questions = []
        self.current_question_index = 0
        self.answers = {}
        if hasattr(self, 'question_marks'):
            del self.question_marks

        while self.question_stack.count() > 1:
            self.question_stack.removeWidget(self.question_stack.widget(1))
        self.question_stack.setCurrentIndex(0)
        self.question_list.clear()

        self.start_btn.setVisible(True)
        self.submit_btn.setVisible(False)
        self.paper_combo.setEnabled(True)
        self.timer_label.setText("03:00:00")

        if self.timer:
            self.timer.stop()

    def closeEvent(self, event):
        self.question_service.close()
        self.exam_service.close()
        self.wq_service.close()
        if self.timer:
            self.timer.stop()
        super().closeEvent(event)
