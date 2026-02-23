import torch
import numpy as np

from transformers import WhisperProcessor, WhisperForConditionalGeneration


class WhisperASRModel:
    def __init__(self, model_name="openai/whisper-small", sample_rate=16000):
        self.sample_rate = sample_rate

        self.processor = WhisperProcessor.from_pretrained(model_name)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = WhisperForConditionalGeneration.from_pretrained(model_name).to(self.device)

        self._transcript = ""


    def processAudio(self, audio):
        import time
        start_time = time.time()

        # tensor → numpy
        if isinstance(audio, torch.Tensor):
            audio = audio.detach().cpu().numpy()

        # flatten (1, N) → (N,)
        audio = audio.squeeze().astype(np.float32)

        # feature extraction
        inputs = self.processor(
            audio,
            sampling_rate=self.sample_rate,
            return_tensors="pt"
        )
        # chuyển input_features sang đúng device
        inputs = {k: v.to(self.device) if hasattr(v, 'to') else v for k, v in inputs.items()}

        # generate text
        predicted_ids = self.model.generate(inputs["input_features"])

        transcription = self.processor.batch_decode(
            predicted_ids,
            skip_special_tokens=True
        )[0]

        self._transcript = transcription

        end_time = time.time()
        self._latency = end_time - start_time

    def getLatency(self):
        """Return the latency (seconds) of the last prediction."""
        return getattr(self, '_latency', None)

    def getTranscript(self):
        return self._transcript
