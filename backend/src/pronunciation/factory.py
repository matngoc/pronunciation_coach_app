import epitran

import models as mo
from src.pronunciation.trainer import PronunciationTrainer
from src.pronunciation.phonemizer import (
    EnglishPhonemeConverter,
    EpitranPhonemeConverter,
)


def get_trainer(language: str) -> PronunciationTrainer:
    asr_model = mo.getASRModel(language, use_whisper=True)

    if language == "en":
        converter = EnglishPhonemeConverter()
    elif language == "de":
        converter = EpitranPhonemeConverter(epitran.Epitran("deu-Latn"))
    else:
        raise ValueError(f"Unsupported language: {language}")

    return PronunciationTrainer(asr_model, converter)
