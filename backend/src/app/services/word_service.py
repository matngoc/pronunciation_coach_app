import json
from pathlib import Path

class WordService:
    def __init__(self):
        db_path = Path("data/words.json")
        with open(db_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        self.words = []
        self.word_map = {}

        # convert cấu trúc JSON -> usable objects
        for idx, item in enumerate(raw_data, start=1):
            word = item["word"]

            formatted = {
                "id": idx,
                "text": word["text"],
                "audio": word["audio"],
                "check_rule": word["check_rule"]
            }

            self.words.append(formatted)
            self.word_map[idx] = formatted

    # GET /api/words
    def get_all_words(self):
        return self.words

    # GET /api/words/{id}
    def get_word_by_id(self, word_id: int):
        return self.word_map.get(word_id)


word_service = WordService()
