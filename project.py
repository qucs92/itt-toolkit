"""Đường dẫn của từng bộ video."""
import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Project:
    story: Path
    script: Path
    voice: Path
    words: Path
    clip: Path
    subtitles: Path
    final: Path
    frames: Path
    preview: Path
    warm: Path


PROJECTS = {
    "default": Project(*map(Path, (
        "story.json", "script.txt", "audio/voice.wav", "audio/words.json",
        "clip.mp4", "audio/subs.ass", "final_test.mp4", "film_frames", "preview", "film_warm.jpg"))),
    "denpho": Project(*map(Path, (
        "story/story_denpho.json", "story/giong_doc.txt", "audio/voice_denpho_final.wav",
        "audio/words_denpho.json", "clip_denpho.mp4", "audio/subs_denpho.ass",
        "final_denpho.mp4", "film_frames_denpho", "preview/denpho", "film_warm_denpho.jpg"))),
}
_current = PROJECTS["default"]


def current():
    return _current


def select_cli():
    """Chọn bộ trước khi import timeline, giữ lại các tham số của lệnh gọi."""
    import sys
    global _current
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--preset", choices=PROJECTS, default="default")
    args, rest = parser.parse_known_args()
    _current = PROJECTS[args.preset]
    sys.argv[1:] = rest
    return _current
