from datetime import timedelta

from database import database


def for_day(owner, day):
    with database() as db:
        return db.execute(
            "SELECT id,day,kind,note,amount FROM entries WHERE owner=%s AND day=%s ORDER BY id DESC",
            (owner, day),
        ).fetchall()


def insert(owner, entry):
    with database() as db:
        db.execute(
            "INSERT INTO entries(owner,day,kind,note,amount) VALUES(%s,%s,%s,%s,%s)",
            (owner, entry.day, entry.kind, entry.note, entry.amount),
        )


def weekly_totals(owner, day):
    with database() as db:
        return db.execute("""
            SELECT day, kind, SUM(amount) AS total FROM entries
            WHERE owner=%s AND day BETWEEN %s AND %s
            GROUP BY day,kind ORDER BY day
        """, (owner, day - timedelta(days=6), day)).fetchall()


def delete(owner, entry_id):
    with database() as db:
        return db.execute("DELETE FROM entries WHERE id=%s AND owner=%s", (entry_id, owner)).rowcount
