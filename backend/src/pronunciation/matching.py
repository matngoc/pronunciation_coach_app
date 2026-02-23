from __future__ import annotations

from typing import List, Tuple

import WordMatching as wm


def align_words(
    transcript: str,
    reference_text: str,
) -> tuple[list[tuple[str, str]], list[int]]:
    """
    Align transcript words with reference words.

    Returns
    -------
    word_pairs:
        List of (reference_word, spoken_word)
    mapped_indices:
        Indices mapping transcript words → reference positions
    """

    spoken_words = transcript.split()
    reference_words = reference_text.split()

    mapped_words, mapped_indices = wm.get_best_mapped_words(
        spoken_words,
        reference_words,
    )

    pairs: List[Tuple[str, str]] = []

    for i in range(len(reference_words)):
        if i >= len(mapped_words):
            mapped_words.append("-")

        pairs.append((reference_words[i], mapped_words[i]))

    return pairs, mapped_indices
