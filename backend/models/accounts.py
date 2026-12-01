import hashlib
import time


def token_digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def session_user(db, token):
    return db.execute(
        "SELECT uid FROM sessions WHERE token=%s AND expires>%s AND NOT admin_login",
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


def google_user(db, subject, link_uid):
    if link_uid is not None:
        return db.execute("""
            UPDATE users SET google_subject=%s
            WHERE id=%s AND (google_subject IS NULL OR google_subject=%s)
            RETURNING id, name
        """, (subject, link_uid, subject)).fetchone()
    # Serialize simultaneous first sign-ins for the same Google identity.
    db.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (subject,))
    user = db.execute("SELECT id, name FROM users WHERE google_subject=%s", (subject,)).fetchone()
    if user:
        return user
    import secrets
    name = "journal-" + secrets.token_hex(12)
    return db.execute("INSERT INTO users(name,google_subject) VALUES(%s,%s) RETURNING id,name",
                      (name, subject)).fetchone()


def admin_profile(db, token):
    return db.execute("""
        SELECT u.id, u.name, u.role FROM sessions s JOIN users u ON u.id=s.uid
        WHERE s.token=%s AND s.expires>%s AND s.admin_login
        AND u.role IN ('admin', 'super_admin')
    """, (token_digest(token), time.time())).fetchone()


def consume_recovery(db, name, code, salt, password_digest):
    row = db.execute("""
        UPDATE users SET salt=%s, digest=%s, recovery_digest=NULL
        WHERE name=%s AND recovery_digest=%s RETURNING id
    """, (salt, password_digest, name, token_digest(code))).fetchone()
    if row:
        db.execute("DELETE FROM sessions WHERE uid=%s", (row["id"],))
    return bool(row)
