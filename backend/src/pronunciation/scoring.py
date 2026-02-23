from __future__ import annotations

from dataclasses import dataclass
from string import punctuation
from typing import List, Tuple

import numpy as np

import WordMetrics


@dataclass
class PronunciationScore:
    overall_accuracy: float
    word_accuracies: List[float]
    categories: List[int]


class PronunciationScorer:
    """
    Compute pronunciation accuracy based on phoneme edit distance.
    """

    def __init__(self, thresholds: np.ndarray | None = None) -> None:
        self.thresholds = thresholds or np.array([80, 60, 59])

    def score(
        self,
        word_pairs_ipa: List[Tuple[str, str]],
    ) -> PronunciationScore:
        """
        Compute overall + per-word accuracy.

        Parameters
        ----------
        word_pairs_ipa:
            List of (reference_phoneme, spoken_phoneme)
        """

        total_mismatches = 0.0
        total_phonemes = 0.0

        word_accuracies: List[float] = []

        for ref_ipa, hyp_ipa in word_pairs_ipa:
            ref_clean = self._remove_punctuation(ref_ipa).lower()
            hyp_clean = self._remove_punctuation(hyp_ipa).lower()

            mismatches = WordMetrics.edit_distance_python(ref_clean, hyp_clean)

            total_mismatches += mismatches
            phoneme_count = len(ref_clean)
            total_phonemes += phoneme_count

            if phoneme_count > 0:
                acc = (phoneme_count - mismatches) / phoneme_count * 100
            else:
                acc = 0.0

            word_accuracies.append(acc)

        overall = (total_phonemes - total_mismatches) / total_phonemes * 100
        overall = float(np.round(overall))

        categories = [self._category(a) for a in word_accuracies]

        return PronunciationScore(
            overall_accuracy=overall,
            word_accuracies=word_accuracies,
            categories=categories,
        )

    @staticmethod
    def _remove_punctuation(text: str) -> str:
        return "".join(char for char in text if char not in punctuation)

    def _category(self, accuracy: float) -> int:
        """
        Return category index based on threshold distance.
        """
        return int(np.argmin(abs(self.thresholds - accuracy)))
