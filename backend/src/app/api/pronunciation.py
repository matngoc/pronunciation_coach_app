from fastapi import APIRouter, UploadFile, File, HTTPException
from src.app.services.pronunciation_service import pronunciation_service
from src.app.services.word_service import word_service

router = APIRouter(prefix="/api", tags=["Api"])


@router.post("/evaluate/{word_id}")
async def evaluate_pronunciation(
    word_id: int,
    audio: UploadFile = File(...)
):
    # 1. lấy word
    word = word_service.get_word_by_id(word_id)
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    # 2. build object cho service
    word_data = {
        "text": word.text,
        "check_rule": word.check_rule
    }

    # 3. gọi service mới
    result = await pronunciation_service.evaluate(
        audio_file=audio,
        word_data=word_data
    )

    return result
