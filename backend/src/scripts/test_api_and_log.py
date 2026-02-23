import requests
import time
import json
import os

API_URL = "https://fractiously-subjacent-denisse.ngrok-free.dev/pronunciation/evaluate"

sentences = [
    "Hello, welcome to our English learning dataset.",
    "The weather today is sunny and pleasant.",
    "I enjoy traveling to new places around the world.",
    "Artificial intelligence is changing modern technology.",
    "Please remember to drink enough water every day.",
    "She is reading a very interesting book right now.",
    "Learning English requires practice and patience.",
    "This is a short audio sample for testing speech models.",
    "The train will arrive at the station in five minutes.",
    "Thank you for listening, and have a great day."
]

results = []

for i, transcript in enumerate(sentences, start=1):

    # ✅ FIX 1: đúng tên file audio_01.wav
    audio_file = f"audio_{i:02d}.wav"
    audio_path = f"src/scripts/audio/{audio_file}"

    print(f"\n[{i}/10] Testing file: {audio_path}")

    if not os.path.exists(audio_path):
        print("❌ File not found:", audio_path)
        continue

    with open(audio_path, "rb") as f:

        files = {"audio": f}

        # ✅ FIX 2: API cần reference_text chứ không phải transcript
        data = {"reference_text": transcript}

        start_time = time.time()
        response = requests.post(API_URL, files=files, data=data)
        latency = time.time() - start_time

    if response.status_code != 200:
        print("❌ API Error:", response.status_code, response.text)
        continue

    output = response.json()
    print("✅ Success | Latency:", round(latency, 3), "sec")

    results.append({
        "audio_file": audio_file,
        "reference_text": transcript,
        "latency": latency,
        "model_output": output
    })

# Save results
with open("inference_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\n============================")
print("✅ Saved results to inference_results.json")
print("============================")
