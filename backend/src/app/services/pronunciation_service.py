from src.app.engines.pronunciation_engine import pronunciation_engine
from src.app.utils.audio import load_audio_from_upload

class PronunciationService:

    def _evaluate_rules(self, transcript_ipa: str, rules: list):
        """
        Evaluate IPA transcript using DB check rules
        """
        passed_or = False
        passed_and = True

        for rule in rules:
            rule_type = rule["type"]
            seq = rule["sequence"]

            if rule_type == "contains_or":
                if seq in transcript_ipa:
                    passed_or = True

            elif rule_type == "contains_and":
                if seq not in transcript_ipa:
                    passed_and = False

        if passed_or and passed_and:
            return 100
        elif passed_or:
            return 60
        else:
            return 0

    async def evaluate(self, audio_file, word_data: dict):
        """
        word_data = {
            "text": "cat",
            "check_rule": [...]
        }
        """

        # 1. Load audio
        audio_tensor = load_audio_from_upload(audio_file)

        # 2. Run AI engine
        result = pronunciation_engine.evaluate(
            audio_tensor=audio_tensor,
            reference_text=word_data["text"],
            language="en",
        )

        transcript_ipa = result.transcript_ipa

        # 3. Rule-based phoneme scoring
        score = self._evaluate_rules(transcript_ipa, word_data["check_rule"])

        # 4. Return
        return {
            "word": word_data["text"],
            "transcript": result.transcript,
            "transcript_ipa": transcript_ipa,
            "pronunciation_score": score,
            "passed": score >= 60
        }
pronunciation_service = PronunciationService()
