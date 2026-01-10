import sys
from pathlib import Path

def get_app_root():
    """Get the application root directory (works for both dev and PyInstaller)"""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return Path(sys.executable).parent
    else:
        # Running as script
        return Path.cwd()

def get_data_dir():
    """Get the data directory for storing database, backups, logs, etc."""
    root = get_app_root()
    return root

# Initialize directories
APP_ROOT = get_app_root()
DATA_DIR = get_data_dir()

# Application paths
DATABASE_DIR = DATA_DIR / "database"
BACKUPS_DIR = DATA_DIR / "backups"
RECEIPTS_DIR = Path.home() / "Downloads"
LOGS_DIR = DATA_DIR / "logs"
REPORTS_DIR = DATA_DIR / "reports"

# Database file
DATABASE_FILE = DATABASE_DIR / "database.db"

# Backup marker
BACKUP_MARKER = DATA_DIR / "last_backup.txt"

def ensure_directories():
    """Create necessary directories if they don't exist"""
    for dir_path in [DATABASE_DIR, BACKUPS_DIR, RECEIPTS_DIR, LOGS_DIR, REPORTS_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
