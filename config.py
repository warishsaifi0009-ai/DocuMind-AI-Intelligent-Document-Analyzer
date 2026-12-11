import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("DOCUMIND_DATA_DIR", BASE_DIR / "data")).resolve()
UPLOADS_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "documind.db"
INDEX_PATH = DATA_DIR / "index.faiss"
MAX_UPLOAD_MB = int(os.getenv("DOCUMIND_MAX_UPLOAD_MB", "25"))
MAX_PAGES = int(os.getenv("DOCUMIND_MAX_PAGES", "500"))
