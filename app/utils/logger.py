import logging
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Logs folder create
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Log file path
LOG_FILE = LOG_DIR / "banking.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_FILE, encoding="utf-8")
    ]
)


def get_logger(name: str):
    return logging.getLogger(name)