"""Rutas y constantes compartidas. Todas las rutas son relativas a la raíz del repositorio."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
DB_PATH = DATA_DIR / "yelp.duckdb"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"

HF_REPO = "Yelp/yelp_review_full"
SPLITS = ("train", "test")

# Semilla fija para que cualquier muestra sea repetible.
SEED = 42
