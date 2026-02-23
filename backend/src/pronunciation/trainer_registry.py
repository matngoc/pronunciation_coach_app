from functools import lru_cache
from src.pronunciation.factory import get_trainer

@lru_cache(maxsize=2)
def get_cached_trainer(language: str):
    return get_trainer(language)