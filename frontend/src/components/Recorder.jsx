import { useState, useEffect } from "react";
import { useRecorder } from "../hooks/useRecorder";
import { postPhoneme, getWords } from "../services/phonemeService";
import PhonemeDisplay from "./PhonemeDisplay";
import Waveform from "./Waveform";
import LoadingDots from "./LoadingDots";
// Các hàm helper giữ nguyên logic của bạn
function cleanIPA(s) {
  if (!s) return "";
  return String(s).toLowerCase().replace(/[\/.ˈˌ·•,;:!"'()\[\]]+/g, " ").replace(/\s+/g, " ").trim();
}

function tokensOf(s) {
  const cleaned = cleanIPA(s);
  return cleaned ? cleaned.split(/\s+/).filter(Boolean) : [];
}

function tokenSimilarity(aTokens, bTokens) {
  if (!aTokens.length && !bTokens.length) return 1;
  if (!aTokens.length || !bTokens.length) return 0;
  const setA = new Set(aTokens);
  const setB = new Set(bTokens);
  let common = 0;
  setA.forEach((t) => { if (setB.has(t)) common += 1; });
  return common / Math.max(aTokens.length, bTokens.length);
}

const Recorder = ({ onPhonemeResult }) => {
  const [words, setWords] = useState([]);
  const [index, setIndex] = useState(0);
  const [result, setResult] = useState("");
  const [processingTime, setProcessingTime] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [status, setStatus] = useState("idle"); 
  const [history, setHistory] = useState([]);

  const current = words[index] || { id: null, word: "", phoneme: "", audio: "" };

  useEffect(() => {
    (async () => {
      try {
        const data = await getWords();

        console.log("API:", data);

        // CHUYỂN STRUCTURE BACKEND -> FRONTEND
        const wordsList = (data || []).map((item) => {
          const w = item.word || {};

          return {
            id: w.id,
            word: w.text || "",
            audio: w.audio || "",
            phoneme:
              (w.check_rule || [])
                .find((r) => r.type === "contains_and")
                ?.sequence || "",
            check_rule: w.check_rule || [],
          };
        });

        console.log("Parsed words:", wordsList);

        setWords(wordsList);
        setHistory(new Array(wordsList.length).fill(null));
        setHistory(new Array((wordsList || []).length).fill(null));
      } catch (err) {
        console.error("Failed to load words", err);
      }
    })();
  }, []);
  const goPrev = () => {
    if (index > 0) {
      setIndex(index - 1);
      setResult("");
      setStatus("idle");
    }
  };

  const goNext = () => {
    if (index < words.length - 1) {
      setIndex(index + 1);
      setResult("");
      setStatus("idle");
    }
  };

  const playAudio = (url) => {
    if (!url) return;
    const audio = new Audio(url);
    audio.play().catch(() => {});
  };
  const onStop = async (blob) => {
    if (!current.id) return;
    setIsProcessing(true);
    setStatus("processing");
    
    try {
      // QUAN TRỌNG: Truyền current.id vào đây
      const data = await postPhoneme(blob, current.id);
      
      const phonemes = data?.phonemes || "";
      const elapsed = data?.processing_time || data?.elapsed || null;
      
      setResult(phonemes);
      setProcessingTime(elapsed);
      if (onPhonemeResult) onPhonemeResult(phonemes);

      // Logic kiểm tra Rules
      const rules = current.check_rule || [];
      const cleanedModel = cleanIPA(phonemes);
      let isCorrect = false;

      if (rules.length > 0) {
        isCorrect = rules.some(r => {
          const cleanedSeq = cleanIPA(r.sequence);
          return cleanedSeq && cleanedModel.includes(cleanedSeq);
        });
      } else {
        // Fallback similarity
        const sim = tokenSimilarity(tokensOf(phonemes), tokensOf(current.phoneme));
        isCorrect = sim >= 0.6;
      }

      const newStatus = isCorrect ? "correct" : "incorrect";
      setStatus(newStatus);

      // Cập nhật history
      setHistory(prev => {
        const copy = [...prev];
        copy[index] = { result: phonemes, status: newStatus, processingTime: elapsed };
        return copy;
      });

      if (isCorrect) {
        setTimeout(() => {
          const nextIdx = Math.min(index + 1, words.length - 1);
          if (nextIdx !== index) {
            setIndex(nextIdx);
            setStatus("idle");
            setResult("");
          }
        }, 1200);
      }
    } catch (err) {
      console.error("Evaluation error:", err);
      setStatus("incorrect");
      setResult("Error: " + err.message);
    } finally {
      setIsProcessing(false);
    }
  };

  const { recording, startRecording, stopRecording, analyserNode } = useRecorder(onStop);

  return (
    <div className="recorder-card">
      <div className="word-header">
        <div style={{display: "flex", alignItems: "center", justifyContent: "space-between", gap: "12px"}}>
          <div style={{width: "48px", textAlign: "left"}}>
            <button className="btn nav" onClick={goPrev} disabled={isProcessing || words.length === 0}>◀</button>
          </div>

          <div style={{flex: 1, textAlign: "center"}}>
            <div className="word-bubble">{current.word || "(loading...)"}</div>

            <div style={{display: "flex", justifyContent: "center", marginTop: "10px"}}>
              <button
                aria-label="Play pronunciation"
                className="btn play"
                onClick={() => playAudio(current.audio)}
                disabled={!current.audio}
                style={{fontSize: "20px", padding: "8px 10px"}}
              >
                🔊
              </button>
            </div>

            <div className="word-sub" style={{marginTop: "8px"}}>Say the word when recording</div>
          </div>

          <div style={{width: "48px", textAlign: "right"}}>
            <button className="btn nav" onClick={goNext} disabled={isProcessing || words.length === 0}>▶</button>
          </div>
        </div>
      </div>

      <div className="controls" style={{display: "flex", justifyContent: "center", gap: "12px", marginTop: "12px"}}>
        <button className="btn start" onClick={startRecording} disabled={recording || isProcessing}>Start</button>
        <button className="btn stop" onClick={stopRecording} disabled={!recording || isProcessing}>Stop</button>
      </div>

      {analyserNode && <Waveform analyser={analyserNode} />}

      <div className="result-area">
        <PhonemeDisplay phonemes={result} />
        {isProcessing ? (
          <div className="processing-time">Processing <LoadingDots /></div>
        ) : processingTime !== null ? (
          <div className="processing-time">Processed in {Number(processingTime).toFixed(2)}s</div>
        ) : null}
        <div className="status-row">
          <div className={`status-pill ${status}`}>{status.toUpperCase()}</div>
          {status === "incorrect" && (
            <div className="expected">Expected: <span className="expected-phoneme">{current.phoneme}</span></div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Recorder;
