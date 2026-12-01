import hashlib
import time


def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def session_user(db, token):
    return db.execute(
        "SELECT uid FROM sessions WHERE token=%s AND expires>%s",
        (token_digest(token), time.time()),
    ).fetchone()


def create_user(db, name, salt, digest):
    db.execute("INSERT INTO users(name,salt,digest) VALUES(%s,%s,%s)", (name, salt, digest))


def by_name(db, name):
    return db.execute("SELECT * FROM users WHERE name=%s", (name,)).fetchone()


def create_session(db, token, uid):
    db.execute("INSERT INTO sessions(token,uid,expires) VALUES(%s,%s,%s)",
               (token_digest(token), uid, int(time.time()) + 86400))


def end_session(db, token):
    db.execute("DELETE FROM sessions WHERE token=%s", (token_digest(token),))


def profile(db, uid):
    return db.execute("SELECT name FROM users WHERE id=%s", (uid,)).fetchone()
