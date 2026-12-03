from datetime import date

from fastapi import APIRouter, HTTPException, Request
from controllers.accounts import owner
from models import entries
from schemas.entries import Entry, SavedEntry

router = APIRouter()


@router.get("/entries", response_model=list[SavedEntry])
def list_entries(day: date, request: Request):
    return entries.for_day(owner(request), day)


@router.post("/entries", status_code=201)
def create(entry: Entry, request: Request):
    entries.insert(owner(request), entry)
    return {"ok": True}


@router.get("/week")
def week(day: date, request: Request):
    return entries.weekly_totals(owner(request), day)


@router.delete("/entries/{entry_id}")
def remove(entry_id: int, request: Request):
    if not entries.delete(owner(request), entry_id):
        raise HTTPException(404, "Entry unavailable.")
    return {"ok": True}
