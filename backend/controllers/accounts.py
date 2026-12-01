import hashlib
import hmac
import os
import secrets
from typing import Literal

import psycopg
from fastapi import APIRouter, HTTPException, Request, Response
from database import database
from models import accounts
from schemas.accounts import Credentials, GoogleCredential
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token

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
        if not user or user['digest'] is None or not hmac.compare_digest(user["digest"], digest(data.password,user["salt"])):
            raise HTTPException(401, "Invalid credentials.")
        issue_session(db, response, user['id'])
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



def issue_session(db, response, user_id):
    token = secrets.token_urlsafe(32)
    accounts.create_session(db, token, user_id)
    response.set_cookie("session",token,max_age=86400,httponly=True,samesite="strict",secure=os.getenv("HTTPS_ONLY")=="1")


@router.get("/auth/google/config")
def google_config(response: Response):
    client_id = os.getenv("GOOGLE_CLIENT_ID")
    if not client_id:
        return {"enabled": False}
    nonce = secrets.token_urlsafe(32)
    response.set_cookie("google_nonce", nonce, max_age=300, httponly=True,
                        secure=os.getenv("HTTPS_ONLY") == "1", samesite="strict")
    return {"enabled": True, "client_id": client_id, "nonce": nonce}


@router.post("/auth/google/{action}")
def google_account(action: Literal["login", "link"], data: GoogleCredential,
                   request: Request, response: Response):
    client_id = os.getenv("GOOGLE_CLIENT_ID")
    nonce = request.cookies.get("google_nonce")
    if not client_id or not nonce:
        raise HTTPException(400, "Refresh the page to start Google sign-in.")
    uid = owner(request) if action == "link" else None
    try:
        claims = id_token.verify_oauth2_token(data.credential, GoogleRequest(), client_id)
    except (ValueError, GoogleAuthError):
        raise HTTPException(401, "Google sign-in could not be verified.")
    if not claims.get("sub") or not hmac.compare_digest(claims.get("nonce", ""), nonce):
        raise HTTPException(401, "Refresh the page and try Google sign-in again.")
    with database() as db:
        try:
            user = accounts.google_user(db, claims["sub"], uid)
        except psycopg.errors.UniqueViolation:
            raise HTTPException(409, "This Google account is already linked.")
        if not user:
            raise HTTPException(409, "This journal already has a different Google login.")
        issue_session(db, response, user["id"])
    response.delete_cookie("google_nonce")
    return {"name": user["name"]}
