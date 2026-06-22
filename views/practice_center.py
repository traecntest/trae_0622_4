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

        self.timer_label = QLabel("03:00:00")
        self.timer_label.setFont(QFont("Arial", 22, QFont.Bold))
        self.timer_label.setStyleSheet(f"color: {AppTheme.PRIMARY_COLOR}; padding: 0 20px;")
        self.timer_label.setVisible(False)
        top_layout.addWidget(self.timer_label)

        self.submit_btn = QPushButton("提交试卷")
        self.submit_btn.setProperty("danger", True)
        self.submit_btn.setMinimumSize(120, 36)
        self.submit_btn.setVisible(False)
        self.submit_btn.clicked.connect(self._submit_exam)
        top_layout.addWidget(self.submit_btn)

        layout.addWidget(top_bar)

        self.page_stack = QStackedWidget()

        welcome_page = QWidget()
        welcome_layout = QVBoxLayout(welcome_page)
        welcome_layout.setContentsMargins(40, 40, 40, 40)

        welcome_layout.addStretch(1)

        welcome_title = QLabel("欢迎来到刷题中心")
        welcome_title.setAlignment(Qt.AlignCenter)
        welcome_title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {AppTheme.TEXT_COLOR};")
        welcome_layout.addWidget(welcome_title)

        welcome_sub = QLabel("选择一套试卷，模拟考场环境进行答题")
        welcome_sub.setAlignment(Qt.AlignCenter)
        welcome_sub.setStyleSheet(f"font-size: 14px; color: {AppTheme.TEXT_SECONDARY}; margin-bottom: 30px;")
        welcome_layout.addWidget(welcome_sub)

        select_area = QFrame()
        select_area.setStyleSheet(f"""
            QFrame {{
                background-color: {AppTheme.CARD_COLOR};
                border: 2px dashed {AppTheme.BORDER_COLOR};
                border-radius: 12px;
                padding: 30px;
            }}
        """)
        select_layout = QVBoxLayout(select_area)
        select_layout.setContentsMargins(40, 30, 40, 30)

        select_label = QLabel("选择试卷")
        select_label.setAlignment(Qt.AlignCenter)
        select_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {AppTheme.TEXT_COLOR};")
        select_layout.addWidget(select_label)

        combo_row = QHBoxLayout()
        combo_row.addStretch()
        self.paper_combo = QComboBox()
        self.paper_combo.setMinimumWidth(400)
        self.paper_combo.setMinimumHeight(40)
        self.paper_combo.setStyleSheet(f"""
            QComboBox {{
                font-size: 14px;
                padding: 8px 12px;
                border: 1px solid {AppTheme.BORDER_COLOR};
                border-radius: 6px;
                background-color: white;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
        """)
        self.paper_combo.currentIndexChanged.connect(self._on_paper_selected)
        combo_row.addWidget(self.paper_combo)
        combo_row.addStretch()
        select_layout.addLayout(combo_row)

        select_layout.addSpacing(20)

        self.start_btn = QPushButton("🎯  开始答题")
        self.start_btn.setMinimumSize(240, 56)
        self.start_btn.setCursor(Qt.PointingHandCursor)
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {AppTheme.SUCCESS_COLOR};
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 18px;
                font-weight: bold;
                padding: 12px 40px;
            }}
            QPushButton:hover {{
                background-color: #219150;
            }}
            QPushButton:pressed {{
                background-color: #1a7a40;
            }}
        """)
        self.start_btn.clicked.connect(self._start_exam)
        select_row = QHBoxLayout()
        select_row.addStretch()
        select_row.addWidget(self.start_btn)
        select_row.addStretch()
        select_layout.addLayout(select_row)

        select_layout.addSpacing(10)

        self.paper_info_label = QLabel("")
        self.paper_info_label.setAlignment(Qt.AlignCenter)
        self.paper_info_label.setStyleSheet(f"font-size: 12px; color: {AppTheme.TEXT_SECONDARY};")
        select_layout.addWidget(self.paper_info_label)

        welcome_layout.addWidget(select_area)

        tips_label = QLabel("💡 提示：答题过程中可随时标记掌握程度（已掌握/存疑/未懂），标记为存疑或未懂的题目将自动归入错题本")
        tips_label.setAlignment(Qt.AlignCenter)
        tips_label.setWordWrap(True)
        tips_label.setStyleSheet(f"font-size: 12px; color: {AppTheme.TEXT_SECONDARY}; margin-top: 20px; padding: 0 60px;")
        welcome_layout.addWidget(tips_label)

        welcome_layout.addStretch(2)

        self.page_stack.addWidget(welcome_page)

        self.exam_page = QWidget()
        exam_layout = QVBoxLayout(self.exam_page)
        exam_layout.setContentsMargins(0, 0, 0, 0)
        exam_layout.setSpacing(0)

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

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        splitter.setSizes([200, 800])

        exam_layout.addWidget(splitter, 1)

        self.page_stack.addWidget(self.exam_page)

        layout.addWidget(self.page_stack, 1)

    def _load_papers(self):
        papers = self.question_service.get_all_exam_papers()
        self.paper_combo.clear()
        for p in papers:
            self.paper_combo.addItem(p.title, p.id)

    def _on_paper_selected(self, index):
        paper_id = self.paper_combo.itemData(index)
        if paper_id:
            self.current_paper = self.question_service.get_exam_paper_by_id(paper_id)
            if self.current_paper:
                questions = self.question_service.get_questions_by_paper(self.current_paper.id)
                self.paper_info_label.setText(
                    f"{self.current_paper.year}年 | {self.current_paper.subject} | "
                    f"共{len(questions)}题 | 满分{self.current_paper.total_score}分 | "
                    f"时长{self.current_paper.duration}分钟"
                )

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

        while self.question_stack.count() > 0:
            self.question_stack.removeWidget(self.question_stack.widget(0))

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
        self.timer_label.setVisible(True)
        self.paper_combo.setEnabled(False)

        self.page_stack.setCurrentIndex(1)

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
        q_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        q_label.setText(MathRenderer.format_question_text(question.content))
        q_label.setStyleSheet("padding: 15px; background: white; border-radius: 6px; border: 1px solid #e1e8ed;")
        content_layout.addWidget(q_label)

        answer_area = QGroupBox("作答区域")
        answer_layout = QVBoxLayout(answer_area)

        if question.question_type == "选择题" and question.options:
            options = question.options.strip().split('\n')
            btn_group = QButtonGroup(answer_area)
            for opt_idx, opt in enumerate(options):
                opt_parts = opt.strip().split('.', 1)
                opt_key = opt_parts[0].strip() if len(opt_parts) >= 1 else str(opt_idx + 1)

                opt_row = QWidget()
                opt_row_layout = QHBoxLayout(opt_row)
                opt_row_layout.setContentsMargins(0, 4, 0, 4)
                opt_row_layout.setSpacing(8)

                rb = QRadioButton(opt_key + ".")
                rb.setCursor(Qt.PointingHandCursor)
                rb.setStyleSheet("""
                    QRadioButton { spacing: 8px; padding: 2px; }
                    QRadioButton::indicator { width: 18px; height: 18px; }
                """)
                opt_row_layout.addWidget(rb, 0, Qt.AlignTop)

                opt_label = QLabel()
                opt_label.setWordWrap(True)
                opt_label.setTextFormat(Qt.RichText)
                opt_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
                opt_body = opt_parts[1].strip() if len(opt_parts) >= 2 else opt.strip()
                rendered = MathRenderer.render_to_html(opt_body, fontsize=14)
                if '<img' in rendered:
                    rendered_full = f'<div style="line-height:2.0; padding-top:2px;">{rendered}</div>'
                else:
                    rendered_full = f'<div style="line-height:1.8; padding-top:2px;">{rendered}</div>'
                opt_label.setText(rendered_full)
                opt_label.setStyleSheet("padding: 0;")
                opt_label.mousePressEvent = lambda e, rb=rb: rb.setChecked(True) if not rb.isChecked() else None
                opt_label.setCursor(Qt.PointingHandCursor)
                opt_row_layout.addWidget(opt_label, 1)

                btn_group.addButton(rb)
                answer_layout.addWidget(opt_row)
                rb.toggled.connect(lambda checked, key=opt_key, qid=question.id:
                    self._save_answer(qid, key) if checked else None)
        else:
            edit_hint = QLabel("💡 提示：可使用 \$公式\$ 语法输入LaTeX，例如：\$\lim_{x \\to 0} \frac{\sin x}{x}\$，下方会实时渲染预览")
            edit_hint.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 12px; padding: 0 4px 6px 4px;")
            edit_hint.setWordWrap(True)
            answer_layout.addWidget(edit_hint)

            answer_edit = QTextEdit()
            answer_edit.setPlaceholderText("请输入你的答案...（支持使用 $...$ 输入LaTeX公式）")
            answer_edit.setMinimumHeight(110)
            answer_edit.setStyleSheet("""
                QTextEdit {
                    background: white;
                    border: 1px solid #e1e8ed;
                    border-radius: 4px;
                    padding: 8px;
                    font-family: 'Consolas', 'Courier New', monospace;
                    font-size: 13px;
                    line-height: 1.6;
                }
                QTextEdit:focus { border: 1px solid #3498db; }
            """)

            def _mk_preview_cb(qid, edit, preview_lbl):
                def _cb():
                    text = edit.toPlainText()
                    self._save_answer(qid, text)
                    try:
                        if '$' in text:
                            rendered = MathRenderer.render_to_html(text, fontsize=13)
                            html = (f'<div style="padding:10px; background:#fafbfc; '
                                    f'border:1px dashed #ccd5db; border-radius:4px; line-height:1.9;">'
                                    f'<span style="color:#3498db; font-size:11px; font-weight:bold;">📐 公式预览：</span><br>'
                                    f'{rendered}</div>')
                        else:
                            html = (f'<div style="padding:10px; color:#7f8c8d; '
                                    f'font-size:12px; background:#fafbfc; border:1px dashed #ccd5db; '
                                    f'border-radius:4px;">📐 公式预览区：在上方输入 \$LaTeX公式\$ 即可在此预览</div>')
                        preview_lbl.setText(html)
                    except Exception:
                        preview_lbl.setText(
                            f'<div style="padding:10px; color:#e74c3c; font-size:12px; '
                            f'background:#fff5f5; border:1px dashed #e74c3c; border-radius:4px;">'
                            f'⚠ LaTeX公式解析出错，请检查语法</div>')
                return _cb

            preview_label = QLabel()
            preview_label.setWordWrap(True)
            preview_label.setTextFormat(Qt.RichText)
            preview_label.setText(
                f'<div style="padding:10px; color:#7f8c8d; font-size:12px; '
                f'background:#fafbfc; border:1px dashed #ccd5db; border-radius:4px;">'
                f'📐 公式预览区：在上方输入 \$LaTeX公式\$ 即可在此预览</div>'
            )

            answer_edit.textChanged.connect(_mk_preview_cb(question.id, answer_edit, preview_label))
            answer_layout.addWidget(answer_edit)
            answer_layout.addWidget(preview_label)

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
        self.question_stack.setCurrentIndex(index)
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

        while self.question_stack.count() > 0:
            self.question_stack.removeWidget(self.question_stack.widget(0))
        self.question_list.clear()

        self.start_btn.setVisible(True)
        self.submit_btn.setVisible(False)
        self.timer_label.setVisible(False)
        self.paper_combo.setEnabled(True)
        self.timer_label.setText("03:00:00")

        self.page_stack.setCurrentIndex(0)

        if self.timer:
            self.timer.stop()

    def closeEvent(self, event):
        self.question_service.close()
        self.exam_service.close()
        self.wq_service.close()
        if self.timer:
            self.timer.stop()
        super().closeEvent(event)
