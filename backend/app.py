import hashlib
import hmac
import os
import secrets
import psycopg
from psycopg.rows import dict_row
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from datetime import timedelta
from pydantic import BaseModel, Field
from fastapi import Response
import time

def database():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)

@asynccontextmanager
async def lifespan(app):
    with database() as db:
        db.execute(Path(__file__).with_name("schema.sql").read_text())
    yield

app = FastAPI(title="Daybook", lifespan=lifespan)


@app.middleware("http")
async def private_responses(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


class Credentials(BaseModel):
    name: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=12, max_length=128)

class Entry(BaseModel):
    day: date
    kind: Literal["Study minutes", "Meal kcal", "Sleep minutes", "Expense cents", "Protein grams"]
    note: str = Field(min_length=1, max_length=240)
    amount: int = Field(gt=0, le=100000000)

def digest(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)

def owner(request: Request):
    token = request.cookies.get("session","")
    with database() as db:
        session = db.execute("SELECT uid FROM sessions WHERE token=%s AND expires>%s",(hashlib.sha256(token.encode()).hexdigest(),time.time())).fetchone()
    if not session:
        raise HTTPException(401,"Sign in first.")
    return session["uid"]

@app.post("/account/{action}")
def account(action: Literal["register", "login"], data: Credentials, response: Response):
    name = data.name.strip().casefold()
    if len(name) < 3:
        raise HTTPException(422, "Enter a longer username.")
    with database() as db:
        if action == "register":
            salt = secrets.token_bytes(16)
            try:
                db.execute("INSERT INTO users(name,salt,digest) VALUES(%s,%s,%s)",
                           (name,salt,digest(data.password,salt)))
            except psycopg.errors.UniqueViolation:
                raise HTTPException(409, "Username unavailable.")
        user = db.execute("SELECT * FROM users WHERE name=%s", (name,)).fetchone()
        if not user or not hmac.compare_digest(user["digest"], digest(data.password,user["salt"])):
            raise HTTPException(401, "Invalid credentials.")
        token = secrets.token_urlsafe(32)
        db.execute("INSERT INTO sessions VALUES(%s,%s,%s)",(hashlib.sha256(token.encode()).hexdigest(),user["id"],int(time.time())+86400))
        response.set_cookie("session",token,max_age=86400,httponly=True,samesite="strict",secure=os.getenv("HTTPS_ONLY")=="1")
    return {"name": name}

@app.post("/logout")
def logout(request: Request, response: Response):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE token=%s",(hashlib.sha256(request.cookies.get("session","").encode()).hexdigest(),))
    response.delete_cookie("session")
    return {"ok": True}

@app.get("/entries")
def entries(day: date, request: Request):
    with database() as db:
        return [dict(r) for r in db.execute("SELECT id,day,kind,note,amount FROM entries WHERE owner=%s AND day=%s ORDER BY id DESC",
                                           (owner(request),day.isoformat()))]

@app.post("/entries", status_code=201)
def create(entry: Entry, request: Request):
    with database() as db:
        db.execute("INSERT INTO entries(owner,day,kind,note,amount) VALUES(%s,%s,%s,%s,%s)",
                   (owner(request),entry.day.isoformat(),entry.kind,entry.note,entry.amount))
    return {"ok": True}

@app.get("/me")
def me(request: Request):
    uid = owner(request)
    with database() as db:
        return db.execute("SELECT name FROM users WHERE id=%s", (uid,)).fetchone()

@app.get("/week")
def week(day: date, request: Request):
    uid = owner(request)
    with database() as db:
        return db.execute("""
            SELECT day, kind, SUM(amount) AS total FROM entries
            WHERE owner=%s AND day BETWEEN %s AND %s
            GROUP BY day,kind ORDER BY day
        """,(uid,day-timedelta(days=6),day)).fetchall()

@app.delete("/entries/{entry_id}")
def remove(entry_id: int, request: Request):
    uid = owner(request)
    with database() as db:
        if not db.execute("DELETE FROM entries WHERE id=%s AND owner=%s",(entry_id,uid)).rowcount:
            raise HTTPException(404,"Entry unavailable.")
    return {"ok":True}
