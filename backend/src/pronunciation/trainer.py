from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import torch

from ModelInterfaces import IASRModel, ITextToPhonemModel

from src.pronunciation.matching import align_words
from src.pronunciation.scoring import PronunciationScorer, PronunciationScore


@dataclass
class PronunciationResult:
    transcript: str
    transcript_ipa: str
    word_pairs: list[tuple[str, str]]
    word_pairs_ipa: list[tuple[str, str]]
    score: PronunciationScore
    latency: float = None  # Thời gian dự đoán ASR


class PronunciationTrainer:
    """
    Full pipeline:

    audio → transcript → IPA → word alignment → scoring
    """

    def __init__(
        self,
        asr_model: IASRModel,
        phoneme_converter: ITextToPhonemModel,
    ) -> None:
        self.asr_model = asr_model
        self.phoneme_converter = phoneme_converter
        self.scorer = PronunciationScorer()

    def evaluate(
        self,
        audio: torch.Tensor,
        reference_text: str,
    ) -> PronunciationResult:
        """
        Main entrypoint.
        """

        audio = self._preprocess_audio(audio)

        # 1. Transcribe
        self.asr_model.processAudio(audio)
        latency = None
        if hasattr(self.asr_model, 'getLatency'):
            latency = self.asr_model.getLatency()

        transcript = self.asr_model.getTranscript()

        # 2. Transcript IPA
        transcript_ipa = self.phoneme_converter.convertToPhonem(transcript)

        # 3. Align words
        word_pairs, mapped_indices = align_words(
            transcript=transcript,
            reference_text=reference_text,
        )

        # 4. Convert each pair to IPA
        word_pairs_ipa = [
            (
                self.phoneme_converter.convertToPhonem(ref),
                self.phoneme_converter.convertToPhonem(spoken),
            )
            for ref, spoken in word_pairs
        ]

        # 5. Score
        score = self.scorer.score(word_pairs_ipa)

        result = PronunciationResult(
            transcript=transcript,
            transcript_ipa=transcript_ipa,
            word_pairs=word_pairs,
            word_pairs_ipa=word_pairs_ipa,
            score=score,
            latency=latency,
        )
        if latency is not None:
            print(f"[INFO] ASR inference latency: {latency:.3f} seconds")
        return result

    @staticmethod
    def _preprocess_audio(audio: torch.Tensor) -> torch.Tensor:
        """
        Normalize waveform and move to correct device.
        """
        device = torch.device('cpu')
        audio = audio.to(device)
        audio = audio - torch.mean(audio)
        audio = audio / torch.max(torch.abs(audio))
        return audio
