import json
from faster_whisper import WhisperModel

model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe("audio/voice.wav", language="vi", word_timestamps=True)

words = []
for seg in segments:
    for w in seg.words:
        words.append({"start": round(float(w.start), 2), "end": round(float(w.end), 2), "word": w.word.strip()})

with open("audio/words.json", "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False, indent=1)

for w in words:
    print(f'{w["start"]:6.2f} {w["end"]:6.2f}  {w["word"]}')
print("Duration:", round(info.duration, 2), "s | Words:", len(words))
