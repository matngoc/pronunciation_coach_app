from pydantic import BaseModel
from typing import List, Dict


class CheckRule(BaseModel):
    type: str
    sequence: str


class Word(BaseModel):
    id: int
    text: str
    audio: str
    check_rule: List[CheckRule]
