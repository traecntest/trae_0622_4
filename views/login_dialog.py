from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTabWidget, QWidget, QFormLayout
)
from PySide6.QtCore import Qt
from services import UserService


class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_service = UserService()
        self.current_user = None
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("考研数学智错本 - 登录")
        self.setFixedSize(400, 380)

        layout = QVBoxLayout(self)

        title = QLabel("考研数学智错本")
        title.setProperty("title", True)
        title.setAlignment(Qt.AlignCenter)
        subtitle = QLabel("高效备考，智能错题管理")
        subtitle.setProperty("subtitle", True)
        subtitle.setAlignment(Qt.AlignCenter)

        layout.addSpacing(30)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(20)

        tab_widget = QTabWidget()

        login_tab = QWidget()
        login_layout = QFormLayout(login_tab)

        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText("请输入用户名")
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText("请输入密码")
        self.login_password.setEchoMode(QLineEdit.Password)
        self.login_password.returnPressed.connect(self._do_login)

        login_layout.addRow("用户名：", self.login_username)
        login_layout.addRow("密  码：", self.login_password)

        login_btn = QPushButton("登  录")
        login_btn.clicked.connect(self._do_login)

        login_layout.addRow(login_btn)

        register_tab = QWidget()
        register_layout = QFormLayout(register_tab)

        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText("请输入用户名")
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText("请输入邮箱（选填）")
        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText("请输入密码")
        self.reg_password.setEchoMode(QLineEdit.Password)
        self.reg_password2 = QLineEdit()
        self.reg_password2.setPlaceholderText("请再次输入密码")
        self.reg_password2.setEchoMode(QLineEdit.Password)

        register_layout.addRow("用户名：", self.reg_username)
        register_layout.addRow("邮  箱：", self.reg_email)
        register_layout.addRow("密  码：", self.reg_password)
        register_layout.addRow("确认密码：", self.reg_password2)

        register_btn = QPushButton("注  册")
        register_btn.clicked.connect(self._do_register)

        register_layout.addRow(register_btn)

        tab_widget.addTab(login_tab, "登  录")
        tab_widget.addTab(register_tab, "注  册")

        layout.addWidget(tab_widget)
        layout.addStretch()

        hint = QLabel("测试账号：testuser / 123456")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color: #95a5a6; font-size: 12px;")
        layout.addWidget(hint)

        self.login_username.setText("testuser")
        self.login_password.setText("123456")

    def _do_login(self):
        username = self.login_username.text().strip()
        password = self.login_password.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return

        user = self.user_service.login(username, password)
        if user:
            self.current_user = user
            self.accept()
        else:
            QMessageBox.critical(self, "错误", "用户名或密码错误")

    def _do_register(self):
        username = self.reg_username.text().strip()
        email = self.reg_email.text().strip()
        password = self.reg_password.text().strip()
        password2 = self.reg_password2.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "提示", "请填写用户名和密码")
            return

        if password != password2:
            QMessageBox.warning(self, "提示", "两次输入的密码不一致")
            return

        if len(password) < 6:
            QMessageBox.warning(self, "提示", "密码长度不能少于6位")
            return

        if self.user_service.register(username, password, email or None):
            QMessageBox.information(self, "成功", "注册成功，请登录")
            self.login_username.setText(username)
            self.login_password.setText(password)
            self.sender().parent().parent().setCurrentIndex(0)
        else:
            QMessageBox.warning(self, "错误", "用户名已存在")

    def closeEvent(self, event):
        self.user_service.close()
        super().closeEvent(event)
