const API_BASE = "http://127.0.0.1:8000/api";

/**
 * Lấy danh sách tất cả các từ
 */
export const getWords = async () => {
  const res = await fetch(`${API_BASE}/words`);
  if (!res.ok) {
    throw new Error(`Failed to fetch words: ${res.status}`);
  }
  return await res.json();
};

/**
 * Lấy chi tiết 1 từ theo ID
 */
export const getWord = async (wordId) => {
  if (!wordId) throw new Error("wordId is required");
  const res = await fetch(`${API_BASE}/words/${wordId}`);
  if (!res.ok) {
    throw new Error(`Get word failed: ${res.status}`);
  }
  return await res.json();
};

/**
 * Gửi audio để chấm phát âm (gọi sang pronunciation_router)
 * @param {Blob} audioBlob - file ghi âm từ MediaRecorder
 * @param {number} wordId - id của từ user đang đọc
 */
export const postPhoneme = async (audioBlob, wordId) => {
  if (!audioBlob) throw new Error("audioBlob is missing");
  if (!wordId) throw new Error("wordId is missing");

  const formData = new FormData();
  // Phải khớp với: file: UploadFile = File(...) trong FastAPI
  formData.append("file", audioBlob, "recording.wav");

  const res = await fetch(`${API_BASE}/evaluate/${wordId}`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`Evaluation failed: ${res.status} ${text}`);
  }

  return await res.json();
};