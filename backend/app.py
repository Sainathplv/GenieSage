from contextlib import asynccontextmanager

from fastapi import FastAPI
from controllers import accounts, entries, access
from database import initialize_database

@asynccontextmanager
async def lifespan(app):
    initialize_database()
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


app.include_router(accounts.router)
app.include_router(entries.router)
app.include_router(access.router)
