from pydantic import BaseModel

class Word(BaseModel):
    id: int
    word: str
    ipa: str
    meaning: str
    example: str
