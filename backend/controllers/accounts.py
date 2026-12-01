import hashlib
import hmac
import os
import secrets
from typing import Literal

import psycopg
from fastapi import APIRouter, HTTPException, Request, Response
from database import database
from models import accounts
from schemas.accounts import Credentials

router = APIRouter()

def digest(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)

def owner(request: Request):
    token = request.cookies.get("session","")
    with database() as db:
        session = accounts.session_user(db, token)
    if not session:
        raise HTTPException(401,"Sign in first.")
    return session["uid"]

@router.post("/account/{action}")
def account(action: Literal["register", "login"], data: Credentials, response: Response):
    name = data.name.strip().casefold()
    if len(name) < 3:
        raise HTTPException(422, "Enter a longer username.")
    with database() as db:
        if action == "register":
            salt = secrets.token_bytes(16)
            try:
                accounts.create_user(db, name, salt, digest(data.password, salt))
            except psycopg.errors.UniqueViolation:
                raise HTTPException(409, "Username unavailable.")
        user = accounts.by_name(db, name)
        if not user or not hmac.compare_digest(user["digest"], digest(data.password,user["salt"])):
            raise HTTPException(401, "Invalid credentials.")
        token = secrets.token_urlsafe(32)
        accounts.create_session(db, token, user["id"])
        response.set_cookie("session",token,max_age=86400,httponly=True,samesite="strict",secure=os.getenv("HTTPS_ONLY")=="1")
    return {"name": name}

@router.post("/logout")
def logout(request: Request, response: Response):
    with database() as db:
        accounts.end_session(db, request.cookies.get("session", ""))
    response.delete_cookie("session")
    return {"ok": True}

@router.get("/me")
def me(request: Request):
    uid = owner(request)
    with database() as db:
        return accounts.profile(db, uid)

