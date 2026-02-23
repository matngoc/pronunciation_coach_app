import React, { useState } from "react";
import "./App.css";
import Recorder from "./components/Recorder";
import PhonemeDisplay from "./components/PhonemeDisplay";

export default function App() {
  const [phonemes, setPhonemes] = useState("");

  return (
    <div className="p-4 max-w-md mx-auto">
      <h1 className="text-2xl font-bold mb-4 text-center">Pronunciation Coach</h1>
      <Recorder onPhonemeResult={setPhonemes} />
    </div>
  );
}
