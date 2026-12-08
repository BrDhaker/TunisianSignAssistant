"""Project paths. The single place where locations on disk are defined."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
KEYPOINTS_DIR = DATA_DIR / "keypoints"
LEXICON_MEDIA_DIR = DATA_DIR / "lexicon"
REPORTS_DIR = DATA_DIR / "reports"
MODELS_DIR = DATA_DIR / "models"
HOLISTIC_TASK_MODEL = MODELS_DIR / "mediapipe" / "holistic_landmarker.task"
DJO_LST_DIR = RAW_DIR / "djo-lst"
DJO_LST_DATASET_DIR = DJO_LST_DIR / "dataset" / "DJO_LST_Dataset"
MINISTERE_LST_DIR = RAW_DIR / "ministere-lst"
MENDELEY_TSL_IMAGES_DIR = RAW_DIR / "mendeley-tsl" / "dataset" / "Data"
LEXICON_CATALOG_DIR = PROJECT_ROOT / "assets" / "lexicon"
