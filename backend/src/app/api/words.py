from fastapi import APIRouter, HTTPException
from src.app.services.word_service import word_service

router = APIRouter(prefix="/api", tags=["Words"])


@router.get("/words")
def get_words():
    return word_service.get_all_words()


@router.get("/words/{word_id}")
def get_word(word_id: int):
    word = word_service.get_word_by_id(word_id)
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")
    return word
