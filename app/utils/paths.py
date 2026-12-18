"""Locate bundled files independently of the Streamlit working directory."""

from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = APP_DIR / "assets"
DB_DIR = APP_DIR.parent / "db"
MFA_DB_PATH = DB_DIR / "mfa_db.duckdb"
MEMO_DB_PATH = DB_DIR / "memos.sqlite"
