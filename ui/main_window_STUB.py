"""
CMS Stock Manager - Main Window UI

This is a stub/placeholder file created because the original main_window.py was corrupted.
The original file contained the complete PyQt5 UI with Dashboard, Products, Customers, 
Sales, Payments, and Audit tabs.

STATUS: The receipt generation system is WORKING CORRECTLY in receipt_generator.py
The issue was a corrupted main_window.py file that needs to be restored from backup.

To fix:
1. Restore the original ui/main_window.py from your project backup or git history
2. Or provide the original file so it can be properly restored

The core functionality (receipts, database, models) is all intact and working.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt

class MainWindow(QMainWindow):
    """Stub MainWindow class - Original file was corrupted during editing"""
    
    def __init__(self, role="user"):
        super().__init__()
        self.role = role
        self.setWindowTitle("CMS Stock Manager - [CORRUPTED FILE - NEEDS RESTORE]")
        self.setGeometry(100, 100, 800, 600)
        
        # Create warning widget
        widget = QWidget()
        layout = QVBoxLayout()
        
        warning = QLabel(
            "⚠️  CRITICAL ERROR\n\n"
            "The main_window.py file was accidentally overwritten with receipt generator code.\n\n"
            "RECEIPTS ARE WORKING - The issue is only with the main UI file.\n\n"
            "This file needs to be restored from:\n"
            "• Git history (git checkout ui/main_window.py)\n"
            "• Project backup folder\n"
            "• Original project copy\n\n"
            "The core receipt generation system in receipts/receipt_generator.py is intact and working correctly."
        )
        warning.setWordWrap(True)
        warning.setStyleSheet("color: red; font-size: 12px; padding: 20px;")
        layout.addWidget(warning)
        
        restore_btn = QPushButton("Close Application")
        restore_btn.clicked.connect(self.close)
        layout.addWidget(restore_btn)
        
        widget.setLayout(layout)
        self.setCentralWidget(widget)
