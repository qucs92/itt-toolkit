"""Transcribe narration into word timestamps with faster-whisper."""
import argparse
import json
import os
import sys
from pathlib import Path

from faster_whisper import WhisperModel


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--voice", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--model", default="small")
    p.add_argument("--language", default="vi")
    p.add_argument("--allow-download", action="store_true",
                   help="Allow downloading a model if it is not cached")
    p.add_argument("--preset", help="Legacy project preset")
    a = p.parse_args()
    if a.voice is None or a.out is None:
        from project import PROJECTS
        root = Path(__file__).resolve().parent
        project = PROJECTS[a.preset or "default"]
        a.voice = a.voice or root / project.voice
        a.out = a.out or root / project.words
    if a.voice.resolve() == a.out.resolve():
        p.error("Input and output must differ")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    model = WhisperModel(a.model, device="cpu", compute_type="int8",
                         local_files_only=not a.allow_download)
    segments, info = model.transcribe(str(a.voice), language=a.language, word_timestamps=True)
    words = []
    for segment in segments:
        for word in segment.words or []:
            text = word.word.strip()
            start, end = round(float(word.start), 3), round(float(word.end), 3)
            if text and end > start:
                words.append({"start": start, "end": end, "word": text})
    if not words:
        raise ValueError("No words detected")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Duration: {info.duration:.2f}s | Words: {len(words)} | {a.out}")


if __name__ == "__main__":
    main()
