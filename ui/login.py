from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit,
    QPushButton, QLabel, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from security.auth import authenticate
from utils.session import set_current_user

class LoginWindow(QWidget):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success
        self.setWindowTitle("CMS Login")
        self.setGeometry(100, 100, 500, 400)

        layout = QVBoxLayout()
        layout.setSpacing(12)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        self.username.setFont(QFont("Arial", 12))
        self.username.setMinimumHeight(40)

        btn = QPushButton("Login")
        btn.setFont(QFont("Arial", 13, QFont.Bold))
        btn.setMinimumHeight(45)
        btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 5px; }")
        btn.clicked.connect(self.login)

        title = QLabel("🔐 CMS Secure Login")
        title.setFont(QFont("Arial", 15, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        
        username_label = QLabel("Username:")
        username_label.setFont(QFont("Arial", 15, QFont.Bold))

        layout.addWidget(title)
        layout.addSpacing(15)
        layout.addWidget(username_label)
        layout.addWidget(self.username)
        layout.addSpacing(10)
        layout.addWidget(btn)

        self.setLayout(layout)
        self.raise_()
        self.activateWindow()

    def login(self):
        user = authenticate(self.username.text())
        if user:
            # record current username in session for audit logging
            set_current_user(self.username.text())
            self.on_success(user[0])
            self.close()
        else:
            QMessageBox.warning(self, "Error", "Invalid login")
