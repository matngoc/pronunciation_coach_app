from __future__ import annotations

from typing import Union, List, Dict, Optional

import numpy as np
import torch
from transformers import pipeline

from ModelInterfaces import IASRModel


class WhisperASRModel(IASRModel):
        def getLatency(self) -> float:
            """Return the latency (seconds) of the last prediction, if available."""
            return getattr(self, '_latency', None)
    """
    Whisper Automatic Speech Recognition model.

    Responsibilities:
    - Convert audio → transcript text
    - Extract word-level timestamps
    """

    def __init__(
        self,
        model_name: str = "openai/whisper-small",
        sample_rate: int = 16000,
    ) -> None:
        self.sample_rate = sample_rate

        # HuggingFace ASR pipeline
        self.asr = pipeline(
            task="automatic-speech-recognition",
            model=model_name,
            return_timestamps="word",
        )

        self._transcript: str = ""
        self._word_locations: List[Dict] = []

    def process_audio(self, audio: Union[np.ndarray, torch.Tensor]) -> None:
        """
        Run transcription on audio input.

        Parameters
        ----------
        audio:
            Input audio as numpy array or torch tensor.

        Output
        ------
        Updates internal transcript + word timestamps.
        """

        audio_np = self._to_numpy(audio)

        # HuggingFace pipeline expects raw samples
        result = self.asr(audio_np[0])

        self._transcript = result["text"]

        self._word_locations = self._extract_word_locations(result)

    def get_transcript(self) -> str:
        """Return transcript text."""
        return self._transcript

    def get_word_locations(self) -> List[Dict]:
        """Return list of word-level timestamp dictionaries."""
        return self._word_locations

    # -------------------------
    # Internal helper functions
    # -------------------------

    @staticmethod
    def _to_numpy(audio: Union[np.ndarray, torch.Tensor]) -> np.ndarray:
        """Convert torch tensor audio → numpy."""
        if isinstance(audio, torch.Tensor):
            return audio.detach().cpu().numpy()
        return audio

    def _extract_word_locations(self, result: Dict) -> List[Dict]:
        """
        Convert Whisper chunks into word timestamp objects.
        """

        word_locations: List[Dict] = []

        for word_info in result.get("chunks", []):
            word = word_info["text"]
            start_ts, end_ts = word_info["timestamp"]

            # Convert seconds → sample index
            start_sample = (
                start_ts * self.sample_rate if start_ts is not None else None
            )

            if end_ts is not None:
                end_sample = end_ts * self.sample_rate
            else:
                # fallback if missing end timestamp
                end_sample = (
                    (start_ts + 1) * self.sample_rate if start_ts is not None else None
                )

            word_locations.append(
                {
                    "word": word,
                    "start_ts": start_sample,
                    "end_ts": end_sample,
                    "tag": "processed",
                }
            )

        return word_locations
