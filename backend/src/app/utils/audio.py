from __future__ import annotations
import io
import librosa
import torch
from fastapi import UploadFile


def load_audio_from_upload(file: UploadFile) -> torch.Tensor:
    """
    Convert uploaded audio file into waveform tensor.
    Output shape: (1, samples)
    """

    audio_bytes = file.file.read()

    audio_array, _ = librosa.load(
        io.BytesIO(audio_bytes),
        sr=16000,
    )

    audio_tensor = torch.tensor(audio_array).unsqueeze(0)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    return audio_tensor.to(device)
