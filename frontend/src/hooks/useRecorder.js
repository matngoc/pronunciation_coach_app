import { useState, useRef } from "react";

/* ================= WAV Converter ================= */

function toWav(buffer) {
  const numOfChan = 1;
  const sampleRate = buffer.sampleRate;
  const length = buffer.length * 2;

  const view = new DataView(new ArrayBuffer(44 + length));

  const writeString = (offset, string) => {
    for (let i = 0; i < string.length; i++) {
      view.setUint8(offset + i, string.charCodeAt(i));
    }
  };

  writeString(0, "RIFF");
  view.setUint32(4, 36 + length, true);
  writeString(8, "WAVE");
  writeString(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, numOfChan, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeString(36, "data");
  view.setUint32(40, length, true);

  let offset = 44;
  const chan = buffer.getChannelData(0);

  for (let i = 0; i < chan.length; i++) {
    let s = Math.max(-1, Math.min(1, chan[i]));
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    offset += 2;
  }

  return view.buffer;
}

/* ================= Hook ================= */

export function useRecorder(onStopCallback) {
  const [recording, setRecording] = useState(false);
  const [analyserNode, setAnalyserNode] = useState(null);

  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const audioContextRef = useRef(null);
  const streamRef = useRef(null);

  const startRecording = async () => {
    try {
      chunksRef.current = [];

      // ✅ FIX 1: Bắt lỗi permission
      const stream = await navigator.mediaDevices
        .getUserMedia({ audio: true })
        .catch((err) => {
          alert("Microphone permission denied");
          throw err;
        });

      streamRef.current = stream;

      audioContextRef.current = new (window.AudioContext ||
        window.webkitAudioContext)();

      const source =
        audioContextRef.current.createMediaStreamSource(stream);

      const analyser = audioContextRef.current.createAnalyser();
      analyser.fftSize = 2048;

      source.connect(analyser);
      setAnalyserNode(analyser);

      mediaRecorderRef.current = new MediaRecorder(stream, {
        mimeType: "audio/webm;codecs=opus",
      });

      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) {
          chunksRef.current.push(e.data);
        }
      };

      mediaRecorderRef.current.onstop = async () => {
        try {
          const webmBlob = new Blob(chunksRef.current, {
            type: "audio/webm",
          });

          const arrayBuffer = await webmBlob.arrayBuffer();

          // ✅ FIX 2: bắt lỗi decodeAudioData
          const audioBuffer = await audioContextRef.current
            .decodeAudioData(arrayBuffer)
            .catch((err) => {
              console.error("Decode failed:", err);
              alert("Audio decode failed (browser không hỗ trợ webm decode)");
              return null;
            });

          if (!audioBuffer) return;

          const wavBuffer = toWav(audioBuffer);
          const wavBlob = new Blob([wavBuffer], {
            type: "audio/wav",
          });

          if (onStopCallback) {
            onStopCallback(wavBlob);
          }
        } catch (err) {
          console.error("Recording stop error:", err);
        } finally {
          // ✅ đảm bảo tắt mic
          streamRef.current?.getTracks().forEach((t) => t.stop());
          setRecording(false);
        }
      };

      mediaRecorderRef.current.start();
      setRecording(true);
    } catch (err) {
      console.error("Start recording failed:", err);
    }
  };

  const stopRecording = () => {
    if (
      mediaRecorderRef.current &&
      mediaRecorderRef.current.state !== "inactive"
    ) {
      mediaRecorderRef.current.stop();
    }
  };

  return {
    recording,
    analyserNode,
    startRecording,
    stopRecording,
  };
}