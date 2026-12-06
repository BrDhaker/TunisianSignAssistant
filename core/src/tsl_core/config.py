"""Project paths. The single place where locations on disk are defined."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
KEYPOINTS_DIR = DATA_DIR / "keypoints"
LEXICON_MEDIA_DIR = DATA_DIR / "lexicon"
REPORTS_DIR = DATA_DIR / "reports"
LEXICON_CATALOG_DIR = PROJECT_ROOT / "assets" / "lexicon"
