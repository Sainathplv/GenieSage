"""Run on the trusted backend host after verifying the account owner."""
import argparse

from database import database, initialize_database


def promote(user_id, username):
    initialize_database()
    with database() as db:
        row = db.execute(
            "UPDATE users SET role='super_admin' WHERE id=%s AND name=%s AND digest IS NOT NULL RETURNING id",
            (user_id, username),
        ).fetchone()
        if not row:
            raise SystemExit("Account ID and password-account username must match.")
        db.execute("DELETE FROM sessions WHERE uid=%s", (user_id,))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("user_id", type=int)
    parser.add_argument("username")
    args = parser.parse_args()
    promote(args.user_id, args.username)
