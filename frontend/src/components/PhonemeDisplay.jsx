const PhonemeDisplay = ({ phonemes }) => {
  let content = "";
  if (phonemes) {
    if (Array.isArray(phonemes)) content = phonemes.join(" ");
    else if (typeof phonemes === "object") content = JSON.stringify(phonemes);
    else content = String(phonemes);
  }

  return (
    <div className="phoneme-card">
      <div className="phoneme-text">{content || "—"}</div>
    </div>
  );
};

export default PhonemeDisplay;
