from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QListWidget, QListWidgetItem, QGroupBox, QMessageBox, QFrame,
    QSplitter, QTreeWidget, QTreeWidgetItem, QLineEdit, QCheckBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from utils import AppTheme
from services import WrongQuestionService, QuestionService
from views.question_detail_dialog import QuestionDetailDialog


class WrongBook(QWidget):
    data_updated = Signal()

    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.wq_service = WrongQuestionService()
        self.q_service = QuestionService()
        self._init_ui()
        self.refresh_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = QFrame()
        top_bar.setStyleSheet(f"background-color: {AppTheme.CARD_COLOR}; border-bottom: 1px solid {AppTheme.BORDER_COLOR};")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 12, 20, 12)

        title_label = QLabel("我的错题本")
        title_label.setProperty("title", True)
        top_layout.addWidget(title_label)

        top_layout.addSpacing(30)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("搜索题目内容...")
        self.search_edit.setMinimumWidth(250)
        self.search_edit.textChanged.connect(self._on_search)
        top_layout.addWidget(self.search_edit)

        top_layout.addSpacing(20)

        top_layout.addWidget(QLabel("掌握程度："))
        self.status_combo = QComboBox()
        self.status_combo.addItem("全部", None)
        self.status_combo.addItem("未懂", "not_understand")
        self.status_combo.addItem("存疑", "doubtful")
        self.status_combo.addItem("已掌握", "mastered")
        self.status_combo.currentIndexChanged.connect(self.refresh_data)
        top_layout.addWidget(self.status_combo)

        self.only_due_cb = QCheckBox("仅显示待复习")
        self.only_due_cb.stateChanged.connect(self.refresh_data)
        top_layout.addWidget(self.only_due_cb)

        top_layout.addStretch()

        self.due_label = QLabel()
        self.due_label.setStyleSheet(f"color: {AppTheme.WARNING_COLOR}; font-weight: bold;")
        top_layout.addWidget(self.due_label)

        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh_data)
        top_layout.addWidget(refresh_btn)

        layout.addWidget(top_bar)

        splitter = QSplitter(Qt.Horizontal)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(15, 15, 10, 15)

        tree_title = QLabel("按知识点分类")
        tree_title.setStyleSheet("font-weight: bold; padding-bottom: 8px;")
        left_layout.addWidget(tree_title)

        self.kp_tree = QTreeWidget()
        self.kp_tree.setHeaderLabels(["知识点", "错题数"])
        self.kp_tree.setColumnWidth(0, 200)
        self.kp_tree.itemClicked.connect(self._on_kp_clicked)
        self.kp_tree.itemSelectionChanged.connect(self._on_kp_selection_changed)
        left_layout.addWidget(self.kp_tree, 1)

        splitter.addWidget(left_panel)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 15, 15, 15)

        list_title_layout = QHBoxLayout()
        list_title = QLabel("错题列表")
        list_title.setStyleSheet("font-weight: bold; padding-bottom: 8px;")
        list_title_layout.addWidget(list_title)
        list_title_layout.addStretch()
        self.count_label = QLabel()
        self.count_label.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY};")
        list_title_layout.addWidget(self.count_label)
        right_layout.addLayout(list_title_layout)

        self.wrong_list = QListWidget()
        self.wrong_list.setSpacing(6)
        self.wrong_list.itemDoubleClicked.connect(self._on_item_double_clicked)
        right_layout.addWidget(self.wrong_list, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        view_btn = QPushButton("查看详情")
        view_btn.clicked.connect(self._view_detail)

        mark_mastered_btn = QPushButton("标记为已掌握")
        mark_mastered_btn.setProperty("success", True)
        mark_mastered_btn.clicked.connect(lambda: self._mark_status("mastered"))

        archive_btn = QPushButton("归档")
        archive_btn.setProperty("warning", True)
        archive_btn.clicked.connect(self._archive_selected)

        btn_layout.addWidget(view_btn)
        btn_layout.addWidget(mark_mastered_btn)
        btn_layout.addWidget(archive_btn)

        right_layout.addLayout(btn_layout)

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setSizes([260, 740])

        layout.addWidget(splitter, 1)

    def refresh_data(self):
        status = self.status_combo.currentData()
        only_due = self.only_due_cb.isChecked()

        selected_kp_id = None
        current = self.kp_tree.currentItem()
        if current and current.data(0, Qt.UserRole):
            selected_kp_id = current.data(0, Qt.UserRole)

        self.kp_tree.clear()
        grouped = self.wq_service.get_wrong_questions_grouped_by_knowledge(self.user_id)

        all_item = QTreeWidgetItem(["全部错题", str(sum(len(v) for v in grouped.values()))])
        all_item.setData(0, Qt.UserRole, None)
        self.kp_tree.addTopLevelItem(all_item)

        category_map = {}
        all_kps = self.q_service.get_all_knowledge_points()
        for kp in all_kps:
            if kp.category not in category_map:
                category_map[kp.category] = QTreeWidgetItem([kp.category, ""])
                self.kp_tree.addTopLevelItem(category_map[kp.category])
            count = len(grouped.get(kp.name, []))
            if count > 0:
                kp_item = QTreeWidgetItem([kp.name, str(count)])
                kp_item.setData(0, Qt.UserRole, kp.id)
                category_map[kp.category].addChild(kp_item)

        for cat_item in category_map.values():
            cat_item.setExpanded(True)
            total = sum(int(cat_item.child(i).text(1)) for i in range(cat_item.childCount()))
            cat_item.setText(1, str(total))
            if total == 0:
                cat_item.setHidden(True)

        all_item.setSelected(True)

        self._load_wrong_list(status, selected_kp_id, only_due)

        due_count = self.wq_service.get_due_review_count(self.user_id)
        self.due_label.setText(f"待复习：{due_count} 题")

    def _load_wrong_list(self, status=None, kp_id=None, only_due=False, search_text=""):
        self.wrong_list.clear()

        wqs = self.wq_service.get_wrong_questions(
            self.user_id,
            status=status,
            knowledge_point_id=kp_id,
            only_due=only_due
        )

        if search_text:
            wqs = [w for w in wqs if w.question and search_text.lower() in (w.question.content or "").lower()]

        self.count_label.setText(f"共 {len(wqs)} 道错题")

        for wq in wqs:
            if not wq.question:
                continue
            item = QListWidgetItem()
            item.setData(Qt.UserRole, wq.id)

            status_text, status_color = AppTheme.STATUS_MAP.get(
                wq.master_status, (wq.master_status, AppTheme.TEXT_COLOR)
            )

            preview = wq.question.content[:60].replace('\n', ' ')
            if len(wq.question.content) > 60:
                preview += "..."

            item_text = (
                f"【{wq.question.question_type}】第{wq.question.question_number}题  "
                f"[{status_text}]  {preview}"
            )
            item.setText(item_text)

            color_map = {
                "mastered": AppTheme.MASTERED_COLOR,
                "doubtful": AppTheme.DOUBTFUL_COLOR,
                "not_understand": AppTheme.NOT_UNDERSTAND_COLOR
            }
            item.setForeground(QColor(color_map.get(wq.master_status, AppTheme.TEXT_COLOR)))

            self.wrong_list.addItem(item)

    def _on_search(self, text):
        status = self.status_combo.currentData()
        only_due = self.only_due_cb.isChecked()
        selected_kp_id = None
        current = self.kp_tree.currentItem()
        if current and current.data(0, Qt.UserRole):
            selected_kp_id = current.data(0, Qt.UserRole)
        self._load_wrong_list(status, selected_kp_id, only_due, text)

    def _on_kp_clicked(self, item, column):
        self._on_kp_selection_changed()

    def _on_kp_selection_changed(self):
        status = self.status_combo.currentData()
        only_due = self.only_due_cb.isChecked()
        current = self.kp_tree.currentItem()
        kp_id = current.data(0, Qt.UserRole) if current else None
        search_text = self.search_edit.text().strip()
        self._load_wrong_list(status, kp_id, only_due, search_text)

    def _get_selected_wq_id(self):
        item = self.wrong_list.currentItem()
        if not item:
            QMessageBox.information(self, "提示", "请先选择一道错题")
            return None
        return item.data(Qt.UserRole)

    def _on_item_double_clicked(self, item):
        wq_id = item.data(Qt.UserRole)
        self._open_detail(wq_id)

    def _view_detail(self):
        wq_id = self._get_selected_wq_id()
        if wq_id:
            self._open_detail(wq_id)

    def _open_detail(self, wq_id):
        dialog = QuestionDetailDialog(wq_id, self.user_id, self)
        if dialog.exec():
            self.refresh_data()
            self.data_updated.emit()

    def _mark_status(self, status):
        wq_id = self._get_selected_wq_id()
        if not wq_id:
            return
        if self.wq_service.update_master_status(wq_id, status):
            QMessageBox.information(self, "成功", f"已标记为：{AppTheme.get_status_text(status)}")
            self.refresh_data()
            self.data_updated.emit()

    def _archive_selected(self):
        wq_id = self._get_selected_wq_id()
        if not wq_id:
            return
        reply = QMessageBox.question(self, "确认", "确定要归档这道错题吗？", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes and self.wq_service.archive_wrong_question(wq_id):
            QMessageBox.information(self, "成功", "已归档")
            self.refresh_data()
            self.data_updated.emit()

    def closeEvent(self, event):
        self.wq_service.close()
        self.q_service.close()
        super().closeEvent(event)
