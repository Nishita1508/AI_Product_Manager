import sys
from pathlib import Path

from app.config import DATABASE_PATH
from app.database import _connect


MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def run_migrations() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = _connect()
    try:
        for sql_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
            print(f"Applying {sql_file.name}...")
            conn.executescript(sql_file.read_text(encoding="utf-8"))
        conn.commit()
        print(f"Migrations complete. Database: {DATABASE_PATH}")
    except Exception as exc:
        print(f"ERROR: Migration failed: {exc}")
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    run_migrations()
