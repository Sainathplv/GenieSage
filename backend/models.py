from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Credentials(BaseModel):
    name: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=12, max_length=128)

class Entry(BaseModel):
    day: date
    kind: Literal["Study minutes", "Meal kcal", "Sleep minutes", "Expense cents", "Protein grams"]
    note: str = Field(min_length=1, max_length=240)
    amount: int = Field(gt=0, le=100000000)


class SavedEntry(Entry):
    id: int
