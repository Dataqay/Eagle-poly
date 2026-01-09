import shutil
from pathlib import Path
from datetime import datetime
from utils.path_manager import DATABASE_FILE, RECEIPTS_DIR, ensure_directories

def backup_to(destination_path):
    ensure_directories()
    destination = Path(destination_path)
    destination.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_folder = destination / f"backup_{timestamp}"
    backup_folder.mkdir(exist_ok=True)

    # Backup database (if it exists)
    if DATABASE_FILE.exists():
        shutil.copy(DATABASE_FILE, backup_folder / "database.db")

    # Backup receipts
    if RECEIPTS_DIR.exists():
        try:
            # Python 3.8+: allow existing destination
            shutil.copytree(RECEIPTS_DIR, backup_folder / "receipts", dirs_exist_ok=True)
        except TypeError:
            # older fallback
            shutil.copytree(RECEIPTS_DIR, backup_folder / "receipts")

    return backup_folder