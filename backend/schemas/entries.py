from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Entry(BaseModel):
    day: date
    kind: Literal["Study minutes", "Meal kcal", "Sleep minutes", "Expense cents", "Protein grams"]
    note: str = Field(min_length=1, max_length=240)
    amount: int = Field(gt=0, le=100000000)


class SavedEntry(Entry):
    id: int
