import sys
from datetime import date
from pathlib import Path
from PyQt5.QtWidgets import QApplication # pyright: ignore[reportMissingImports]
from PyQt5.QtWidgets import QSplashScreen, QLabel, QVBoxLayout, QWidget # pyright: ignore[reportMissingImports]
from PyQt5.QtGui import QPixmap, QFont, QColor # pyright: ignore[reportMissingImports]
from PyQt5.QtCore import Qt, QTimer # pyright: ignore[reportMissingImports]
from database.db import create_tables
from ui.main_window import MainWindow
from security.auth import create_user
from utils.backup import backup_to
from utils.logging_config import setup_logging
from utils.path_manager import BACKUP_MARKER, BACKUPS_DIR, ensure_directories
import logging

def daily_backup():
    ensure_directories()
    today = date.today().isoformat()

    if BACKUP_MARKER.exists() and BACKUP_MARKER.read_text() == today:
        return

    backup_to(str(BACKUPS_DIR))
    BACKUP_MARKER.write_text(today)

def main():
    setup_logging()
    logging.info('Starting CMS application')
    create_tables()
    create_user("admin", "admin123", "admin")
    create_user("staff", "staff123", "staff")

    app = QApplication(sys.argv)
    
    # Create and show splash screen with welcome message
    splash_widget = QWidget()
    splash_widget.setWindowTitle("Stock Manager CMS")
    splash_widget.setGeometry(400, 200, 600, 400)
    splash_widget.setStyleSheet("background-color: #2c3e50;")
    
    layout = QVBoxLayout()
    layout.setSpacing(20)
    
    # Title
    title = QLabel("📦 STOCK MANAGEMENT SYSTEM")
    title.setFont(QFont("Arial", 25, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    title.setStyleSheet("color: #fff;")
    layout.addWidget(title)
    
    # Welcome message
    welcome = QLabel("Welcome to CMS\nOffline Business Management System")
    welcome.setFont(QFont("Arial", 19))
    welcome.setAlignment(Qt.AlignCenter)
    welcome.setStyleSheet("color: #ecf0f1;")
    layout.addWidget(welcome)
    
    # Loading status
    status = QLabel("Loading application...")
    status.setFont(QFont("Arial", 15))
    status.setAlignment(Qt.AlignCenter)
    status.setStyleSheet("color: #3498db;")
    layout.addWidget(status)
    
    splash_widget.setLayout(layout)
    splash_widget.show()
    splash_widget.raise_()
    splash_widget.activateWindow()
    app.processEvents()
    
    # Store window references to prevent garbage collection
    windows = {"splash": splash_widget, "main": None}
    
    # Create and show main window after short delay
    def show_main():
        try:
            win = MainWindow("admin")  # Default to admin role
            win.setGeometry(50, 50, 1400, 800)
            windows["main"] = win  # Keep reference alive
            win.show()
            win.raise_()
            win.activateWindow()
            logging.info("Main window displayed successfully")
            windows["splash"].close()
        except Exception as e:
            logging.error(f"Failed to show main window: {e}", exc_info=True)
            import traceback
            traceback.print_exc()
    
    QTimer.singleShot(1500, show_main)  # Show splash for 1.5 seconds
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    daily_backup()
    main()

