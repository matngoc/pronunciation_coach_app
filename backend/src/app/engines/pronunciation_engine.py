from src.pronunciation.trainer_registry import get_cached_trainer


class PronunciationEngine:

    def evaluate(self, audio_tensor, reference_text: str, language: str):
        trainer = get_cached_trainer(language)

        result = trainer.evaluate(
            audio=audio_tensor,
            reference_text=reference_text,
        )

        return result


# singleton
pronunciation_engine = PronunciationEngine()
