import hmac
import os
import secrets

import psycopg
from fastapi import APIRouter, HTTPException, Request, Response

from controllers.accounts import digest, owner
from database import database
from models import accounts
from schemas.accounts import Credentials, PasswordConfirmation, RecoveryReset

router = APIRouter()


@router.post("/recovery/code")
def recovery_code(data: PasswordConfirmation, request: Request):
    uid = owner(request)
    with database() as db:
        user = db.execute("SELECT salt,digest FROM users WHERE id=%s FOR UPDATE", (uid,)).fetchone()
        if not user or not user["digest"] or not hmac.compare_digest(user["digest"], digest(data.password, user["salt"])):
            raise HTTPException(403, "Confirm your current password to create a recovery code.")
        code = secrets.token_urlsafe(32)
        db.execute("UPDATE users SET recovery_digest=%s WHERE id=%s", (accounts.token_digest(code), uid))
    return {"code": code}


@router.post("/recovery/reset")
def reset_password(data: RecoveryReset):
    salt = secrets.token_bytes(16)
    with database() as db:
        if not accounts.consume_recovery(db, data.name.strip().casefold(), data.code.strip(),
                                         salt, digest(data.password, salt)):
            raise HTTPException(400, "Username or recovery code is incorrect.")
    return {"ok": True}


def require_admin(db, request):
    profile = accounts.admin_profile(db, request.cookies.get("staff_session", ""))
    if not profile:
        raise HTTPException(403, "Staff sign-in required.")
    return profile


@router.post("/admin/login")
def admin_login(data: Credentials, response: Response):
    with database() as db:
        user = accounts.by_name(db, data.name.strip().casefold())
        if (not user or user["role"] == "customer" or not user["digest"]
                or not hmac.compare_digest(user["digest"], digest(data.password, user["salt"]))):
            raise HTTPException(401, "Invalid staff credentials.")
        token = secrets.token_urlsafe(32)
        accounts.create_session(db, token, user["id"])
        db.execute("UPDATE sessions SET admin_login=true WHERE token=%s", (accounts.token_digest(token),))
    response.set_cookie("staff_session", token, max_age=86400, httponly=True,
                        secure=os.getenv("HTTPS_ONLY") == "1", samesite="strict")
    return {"name": user["name"], "role": user["role"]}


@router.get("/admin/me")
def admin_me(request: Request):
    with database() as db:
        return require_admin(db, request)


@router.post("/admin/users", status_code=201)
def create_admin(data: Credentials, request: Request):
    with database() as db:
        if require_admin(db, request)["role"] != "super_admin":
            raise HTTPException(403, "Super-admin access required.")
        name = data.name.strip().casefold()
        if len(name) < 3:
            raise HTTPException(422, "Enter a longer username.")
        salt = secrets.token_bytes(16)
        try:
            accounts.create_user(db, name, salt, digest(data.password, salt))
        except psycopg.errors.UniqueViolation:
            raise HTTPException(409, "Username unavailable.")
        db.execute("UPDATE users SET role='admin' WHERE name=%s", (name,))
    return {"name": name}


@router.post("/admin/logout")
def admin_logout(request: Request, response: Response):
    with database() as db:
        accounts.end_session(db, request.cookies.get("staff_session", ""))
    response.delete_cookie("staff_session")
    return {"ok": True}
