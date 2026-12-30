"""Build an episode from a JSON manifest. Paths are relative to the manifest.

Sentence numbers are one-based. Shot ranges are inclusive. Missing ranges
and missing files become draft cards. source_start is in seconds.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from mix import duration
from subtitles import align_script, read_words, script_sentences

ROOT = Path(__file__).resolve().parent
FPS = 30
STILLS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def run(args, **kwargs):
    subprocess.run(list(map(str, args)), check=True, **kwargs)


def render_shot(path, target, frames, source_start, preset, label):
    """Produce a uniform, silent segment with exactly the requested frame count."""
    cmd = ["ffmpeg", "-y", "-hide_banner", "-v", "error"]
    seconds = frames / FPS
    if path is None:
        fonts = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/arial.ttf",
                 Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
        font = next((f for f in fonts if f.is_file()), None)
        if font is None:
            raise FileNotFoundError("A system Arial or DejaVu Sans font is required for cards")
        shutil.copyfile(font, target.parent / "card-font.ttf")
        cmd += ["-f", "lavfi", "-i", f"color=c=0x244464:s=1080x1920:r={FPS}"]
        vf = (f"drawtext=fontfile=card-font.ttf:text='{label}':fontcolor=white:fontsize=80:"
              "x=(w-text_w)/2:y=(h-text_h)/2")
    else:
        if path.suffix.lower() in STILLS:
            cmd += ["-loop", "1", "-framerate", str(FPS), "-i", str(path)]
        else:
            if source_start >= duration(path):
                raise ValueError(f"Source start exceeds video duration: {path}")
            cmd += ["-ss", str(source_start), "-i", str(path)]
        vf = ("fps=30,scale=1080:1920:force_original_aspect_ratio=increase,"
              "crop=1080:1920,setsar=1,"
              f"tpad=stop_mode=clone:stop_duration={seconds}")
    run(cmd + ["-vf", vf, "-an", "-frames:v", str(frames), "-c:v", "libx264",
               "-preset", preset, "-crf", "18", "-pix_fmt", "yuv420p",
               "-r", str(FPS), str(target)], cwd=target.parent)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("episode", type=Path)
    p.add_argument("--out", type=Path, help="Output MP4 (default: beside manifest)")
    p.add_argument("--preset", choices=("ultrafast", "superfast", "veryfast", "faster",
                                       "fast", "medium", "slow"), default="medium")
    a = p.parse_args()
    manifest = a.episode.resolve()
    base = manifest.parent
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))

    def resolve(value):
        return (base / value).resolve()

    script, voice, words = (resolve(data[k]) for k in ("script", "voice", "words"))
    music = resolve(data["music"]) if data.get("music") else None
    out = (a.out or base / "final.mp4").resolve()
    if out.suffix.lower() != ".mp4":
        p.error("--out must be an MP4 path")
    sentences = script_sentences(script)
    length = duration(voice)
    heard = read_words(words, length)
    aligned = align_script([w for s in sentences for w in s], heard, length)
    # Sentence boundaries use the first word of the following sentence.
    boundaries = [0.0]
    offset = 0
    for sentence in sentences[:-1]:
        offset += len(sentence)
        boundaries.append(aligned[offset]["start"])
    boundaries.append(length)
    frame_bounds = [round(t * FPS) for t in boundaries]
    count = len(sentences)
    shots = sorted(data.get("shots", []), key=lambda s: s["from"])
    ranges = []
    def cards(first, last):
        return [(n, n, None, 0) for n in range(first, last+1)]

    cursor = 1
    for shot in shots:
        first, last = shot["from"], shot["to"]
        if type(first) is not int or type(last) is not int or not cursor <= first <= last <= count:
            raise ValueError(f"Invalid or overlapping shot range: {shot}")
        if cursor < first:
            ranges.extend(cards(cursor, first-1))
        path = resolve(shot["file"]) if shot.get("file") else None
        if path and not path.is_file():
            print("Missing shot, using card:", path)
            path = None
        start = float(shot.get("source_start", 0))
        if not math.isfinite(start) or start < 0:
            raise ValueError("source_start must be nonnegative")
        if path is None:
            ranges.extend(cards(first, last))
        else:
            ranges.append((first, last, path, start))
        cursor = last+1
    if cursor <= count:
        ranges.extend(cards(cursor, count))

    cues = []
    for cue in data.get("cues", []):
        n = cue["sentence"]
        if type(n) is not int or not 1 <= n <= count:
            raise ValueError(f"Invalid cue sentence: {n}")
        cues.append({"seconds": boundaries[n-1], "file": str(resolve(cue["file"])),
                     "volume": cue["volume"]})
    protected = {manifest, script, voice, words, music}
    protected.update(path for _, _, path, _ in ranges if path)
    protected.update(Path(c["file"]) for c in cues)
    if out in protected or out.with_suffix(".ass") in protected:
        raise ValueError("Output must differ from inputs")
    keywords = data.get("keywords", [])
    if not isinstance(keywords, list) or not all(isinstance(k, str) and "," not in k for k in keywords):
        raise ValueError("keywords must be a list of words")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        segments = []
        for i, (first, last, path, start) in enumerate(ranges):
            frames = frame_bounds[last] - frame_bounds[first-1]
            if frames <= 0:
                raise ValueError(f"Shot has no frames: {first}-{last}")
            target = work / f"shot{i:04d}.mp4"
            label = f"CÂU {first}" if first == last else f"CÂU {first}-{last}"
            render_shot(path, target, frames, start, a.preset, label)
            segments.append(target.name)
        listing = work / "shots.txt"
        listing.write_text("".join(f"file '{name}'\n" for name in segments), encoding="utf-8")
        visual = work / "visual.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", listing.name, "-c", "copy", visual.name], cwd=work)
        cue_file = work / "cues.json"
        cue_file.write_text(json.dumps(cues), encoding="utf-8")
        audio = work / "mix.wav"
        mix_cmd = [sys.executable, "-B", ROOT / "mix.py", "--voice", voice,
                   "--cues", cue_file, "--out", audio]
        if music:
            mix_cmd += ["--music", music, "--music-volume", str(data.get("music_volume", 0.1))]
        run(mix_cmd)
        run([sys.executable, "-B", ROOT / "subtitles.py", "--video", visual,
             "--voice", audio, "--words", words, "--script", script,
             "--keywords", ",".join(keywords), "--preset", a.preset, "--out", out])
        run([sys.executable, "-B", ROOT / "qc.py", out, "--voice", voice,
             "--ass", out.with_suffix(".ass"), "--script", script,
             "--keywords", ",".join(keywords)])
    print("Wrote", out)


if __name__ == "__main__":
    main()
