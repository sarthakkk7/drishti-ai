"""Copy drishti.db into backups/ with a timestamp. Run before any database change."""
import sqlite3
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def backup_database():
    source = ROOT / "drishti.db"
    if not source.exists():
        raise SystemExit(f"No database found at {source}")

    folder = ROOT / "backups"
    folder.mkdir(exist_ok=True)
    target = folder / f"drishti_{datetime.now():%Y%m%d_%H%M%S}.db"

    src = sqlite3.connect(source)
    dst = sqlite3.connect(target)
    try:
        src.backup(dst)
        rows = dst.execute("SELECT COUNT(*) FROM applicants").fetchone()[0]
    finally:
        src.close()
        dst.close()

    print(f"Backed up {rows} applicant rows to {target}")


if __name__ == "__main__":
    backup_database()
