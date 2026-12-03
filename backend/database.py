import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


def database():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)


def initialize_database():
    root = Path(__file__).resolve().parent / "migrations"
    # The original schema is the immutable baseline for existing installations.
    scripts = [root / "schema.sql", *sorted(root.glob("[0-9]*.sql"))]
    with database() as db:
        # Serialize startup across replicas, releasing the lock at commit or rollback.
        db.execute("SELECT pg_advisory_xact_lock(419703283)")
        db.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version text PRIMARY KEY, applied_at timestamptz NOT NULL DEFAULT now()
            )
        """)
        applied = {row["version"] for row in db.execute("SELECT version FROM schema_migrations")}
        for script in scripts:
            if script.name not in applied:
                db.execute(script.read_text(encoding="utf-8"))
                db.execute("INSERT INTO schema_migrations(version) VALUES (%s)", (script.name,))


if __name__ == "__main__":
    initialize_database()
