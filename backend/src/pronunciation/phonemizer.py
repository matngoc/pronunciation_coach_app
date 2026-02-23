from __future__ import annotations

from typing import Protocol

import epitran
import eng_to_ipa

from ModelInterfaces import ITextToPhonemModel


# ============================================================
# Factory function
# ============================================================

def get_phoneme_converter(language: str) -> ITextToPhonemModel:
    """
    Return a phoneme converter for the given language.

    Supported languages:
    - "en" → English IPA converter
    - "de" → German IPA converter (Epitran)
    """

    if language == "en":
        return EnglishPhonemeConverter()

    if language == "de":
        return EpitranPhonemeConverter(
            epitran.Epitran("deu-Latn")
        )

    raise ValueError(f"Language '{language}' is not implemented.")


# ============================================================
# Base converters
# ============================================================

class EpitranPhonemeConverter(ITextToPhonemModel):
    """
    Phoneme converter using Epitran.

    Works well for many languages supported by epitran.
    """

    def __init__(self, epitran_model: epitran.Epitran) -> None:
        self.epitran_model = epitran_model

    def convertToPhonem(self, sentence: str) -> str:
        return self.epitran_model.transliterate(sentence)


class EnglishPhonemeConverter(ITextToPhonemModel):
    """
    English phoneme converter using eng_to_ipa library.
    """

    def convertToPhonem(self, sentence: str) -> str:
        """
        Convert English sentence into IPA.

        eng_to_ipa sometimes outputs '*' markers → remove them.
        """
        phonemes = eng_to_ipa.convert(sentence)
        return phonemes.replace("*", "")
