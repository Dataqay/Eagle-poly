import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from utils.path_manager import LOGS_DIR, ensure_directories

def setup_logging(level=logging.INFO):
    ensure_directories()
    LOG_FILE = LOGS_DIR / "cms_app.log"
    logger = logging.getLogger()
    logger.setLevel(level)
    handler = RotatingFileHandler(str(LOG_FILE), maxBytes=5 * 1024 * 1024, backupCount=7, encoding='utf-8')
    fmt = logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s')
    handler.setFormatter(fmt)
    # Avoid adding multiple handlers if setup_logging is called multiple times
    if not any(isinstance(h, RotatingFileHandler) and h.baseFilename == handler.baseFilename for h in logger.handlers):
        logger.addHandler(handler)
