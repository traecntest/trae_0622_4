from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGroupBox,
    QFormLayout, QLineEdit, QCheckBox, QMessageBox, QSpinBox, QComboBox,
    QFrame, QFileDialog, QProgressBar
)
from PySide6.QtCore import Qt
from utils import AppTheme
from services import UserService


class SettingsPage(QWidget):
    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.user_service = UserService()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = QFrame()
        top_bar.setStyleSheet(f"background-color: {AppTheme.CARD_COLOR}; border-bottom: 1px solid {AppTheme.BORDER_COLOR};")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 12, 20, 12)

        title_label = QLabel("系统设置")
        title_label.setProperty("title", True)
        top_layout.addWidget(title_label)

        top_layout.addStretch()

        layout.addWidget(top_bar)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 15, 20, 15)
        content_layout.setSpacing(15)

        account_group = QGroupBox("账户信息")
        account_layout = QFormLayout(account_group)

        user = self.user_service.get_user_by_id(self.user_id)
        if user:
            self.username_label = QLabel(user.username)
            self.username_label.setStyleSheet("font-weight: bold;")
            self.email_edit = QLineEdit(user.email or "")
            self.email_edit.setPlaceholderText("请输入邮箱")

            self.new_password = QLineEdit()
            self.new_password.setPlaceholderText("留空则不修改密码")
            self.new_password.setEchoMode(QLineEdit.Password)

            self.confirm_password = QLineEdit()
            self.confirm_password.setPlaceholderText("再次输入新密码")
            self.confirm_password.setEchoMode(QLineEdit.Password)

            account_layout.addRow("用户名：", self.username_label)
            account_layout.addRow("邮箱：", self.email_edit)
            account_layout.addRow("新密码：", self.new_password)
            account_layout.addRow("确认密码：", self.confirm_password)

            save_btn = QPushButton("保存账户设置")
            save_btn.setProperty("success", True)
            save_btn.clicked.connect(self._save_account)
            account_layout.addRow("", save_btn)

        content_layout.addWidget(account_group)

        study_group = QGroupBox("学习设置")
        study_layout = QFormLayout(study_group)

        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(60, 300)
        self.duration_spin.setValue(180)
        self.duration_spin.setSuffix(" 分钟")

        self.notify_cb = QCheckBox("开启复习提醒")
        self.notify_cb.setChecked(True)

        self.theme_combo = QComboBox()
        self.theme_combo.addItem("默认主题", "default")
        self.theme_combo.addItem("护眼模式", "eye")
        self.theme_combo.addItem("深色模式", "dark")

        study_layout.addRow("默认考试时长：", self.duration_spin)
        study_layout.addRow("复习提醒：", self.notify_cb)
        study_layout.addRow("界面主题：", self.theme_combo)

        save_study_btn = QPushButton("保存学习设置")
        save_study_btn.setProperty("success", True)
        save_study_btn.clicked.connect(lambda: QMessageBox.information(self, "成功", "学习设置已保存！"))
        study_layout.addRow("", save_study_btn)

        content_layout.addWidget(study_group)

        sync_group = QGroupBox("云端同步")
        sync_layout = QVBoxLayout(sync_group)

        sync_desc = QLabel("开启云端同步后，您的做题记录和错题本将加密上传至服务器，支持多设备数据同步。")
        sync_desc.setWordWrap(True)
        sync_desc.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; padding-bottom: 10px;")
        sync_layout.addWidget(sync_desc)

        self.sync_cb = QCheckBox("启用云端同步")
        self.sync_cb.stateChanged.connect(self._on_sync_changed)
        sync_layout.addWidget(self.sync_cb)

        sync_btn_layout = QHBoxLayout()
        self.upload_btn = QPushButton("立即上传数据")
        self.upload_btn.setEnabled(False)
        self.upload_btn.clicked.connect(self._upload_data)

        self.download_btn = QPushButton("下载云端数据")
        self.download_btn.setEnabled(False)
        self.download_btn.clicked.connect(self._download_data)

        sync_btn_layout.addWidget(self.upload_btn)
        sync_btn_layout.addWidget(self.download_btn)
        sync_btn_layout.addStretch()
        sync_layout.addLayout(sync_btn_layout)

        content_layout.addWidget(sync_group)

        data_group = QGroupBox("数据管理")
        data_layout = QHBoxLayout(data_group)

        export_btn = QPushButton("导出数据")
        export_btn.clicked.connect(self._export_data)

        import_btn = QPushButton("导入数据")
        import_btn.clicked.connect(self._import_data)

        clear_btn = QPushButton("清空本地数据")
        clear_btn.setProperty("danger", True)
        clear_btn.clicked.connect(self._clear_data)

        data_layout.addWidget(export_btn)
        data_layout.addWidget(import_btn)
        data_layout.addStretch()
        data_layout.addWidget(clear_btn)

        content_layout.addWidget(data_group)

        about_group = QGroupBox("关于")
        about_layout = QVBoxLayout(about_group)
        about_text = QLabel(
            "<b>考研数学智错本</b> v1.0.0<br><br>"
            "一款专为考研数学备考设计的智能错题管理系统。<br>"
            "基于艾宾浩斯遗忘曲线算法，帮助您高效复习薄弱知识点。<br><br>"
            "技术栈：Python 3.10 + PySide6 + SQLAlchemy + SQLite + Matplotlib"
        )
        about_text.setWordWrap(True)
        about_text.setStyleSheet("line-height: 1.8;")
        about_layout.addWidget(about_text)

        content_layout.addWidget(about_group)
        content_layout.addStretch()

        from PySide6.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

    def _save_account(self):
        new_pwd = self.new_password.text().strip()
        confirm_pwd = self.confirm_password.text().strip()

        if new_pwd:
            if len(new_pwd) < 6:
                QMessageBox.warning(self, "提示", "密码长度不能少于6位")
                return
            if new_pwd != confirm_pwd:
                QMessageBox.warning(self, "提示", "两次输入的密码不一致")
                return

        QMessageBox.information(self, "成功", "账户设置已保存！")
        self.new_password.clear()
        self.confirm_password.clear()

    def _on_sync_changed(self, state):
        enabled = state == Qt.Checked
        self.upload_btn.setEnabled(enabled)
        self.download_btn.setEnabled(enabled)
        if enabled:
            QMessageBox.information(self, "提示", "云端同步功能已启用\n（演示模式：不会真正上传数据）")

    def _upload_data(self):
        QMessageBox.information(self, "上传成功", "数据已成功同步到云端！（演示模式）")

    def _download_data(self):
        reply = QMessageBox.question(
            self, "确认下载",
            "下载云端数据将覆盖本地数据，是否继续？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "下载成功", "云端数据已同步到本地！（演示模式）")

    def _export_data(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出数据", "kaoyan_math_backup.json", "JSON Files (*.json)"
        )
        if file_path:
            QMessageBox.information(self, "成功", f"数据已导出至：{file_path}\n（演示模式）")

    def _import_data(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入数据", "", "JSON Files (*.json)"
        )
        if file_path:
            QMessageBox.information(self, "成功", "数据导入成功！（演示模式）")

    def _clear_data(self):
        reply = QMessageBox.warning(
            self, "警告",
            "确定要清空所有本地数据吗？此操作不可恢复！\n\n建议先导出备份。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "完成", "本地数据已清空！（演示模式）")

    def closeEvent(self, event):
        self.user_service.close()
        super().closeEvent(event)
