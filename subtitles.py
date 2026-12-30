"""Render Blender video or numbered stills with narration and ASS subtitles."""
import argparse
import difflib
import json
import math
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

from mix import duration, loudnorm_args, mix


def norm(word):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", word).casefold())


def keyword_positions(tokens, keywords):
    """Match complete keyword phrases against consecutive script words."""
    normalized = [norm(w) for w in tokens]
    positions = set()
    for keyword in keywords:
        phrase = [norm(w) for w in keyword.split()]
        if not phrase or not all(phrase):
            continue
        for i in range(len(tokens)-len(phrase)+1):
            if normalized[i:i+len(phrase)] == phrase:
                positions.update(range(i, i+len(phrase)))
    return positions


def timestamp(t):
    cs = round(t * 100)
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"


def read_words(path, length):
    words = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(words, list) or not words:
        raise ValueError("Words must be a nonempty JSON array")
    previous = 0
    for w in words:
        a, b = float(w["start"]), float(w["end"])
        if not (math.isfinite(a) and math.isfinite(b) and previous <= a < b <= length + 0.1):
            raise ValueError(f"Invalid word timing: {w}")
        if not isinstance(w["word"], str) or not norm(w["word"]):
            raise ValueError("Each word must contain text")
        previous = a
    return words


def groups(words):
    """Partition into groups of two or three, avoiding a trailing singleton."""
    i = 0
    while i < len(words):
        remaining = len(words) - i
        size = 2 if remaining in (2, 4) else min(3, remaining)
        yield words[i:i+size]
        i += size


def script_sentences(path):
    """Read canonical tokens, ending sentences at punctuation or line breaks."""
    sentences = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        current = []
        for word in line.split():
            current.append(word)
            if re.search(r'[.!?…]["”’\')\]]*$', word):
                sentences.append(current)
                current = []
        if current:
            sentences.append(current)
    if not sentences:
        raise ValueError("Script is empty")
    return sentences


def align_script(tokens, heard, length):
    matcher = difflib.SequenceMatcher(
        None, [norm(w) for w in tokens], [norm(w["word"]) for w in heard],
        autojunk=False)
    anchors = {}
    for a, b, size in matcher.get_matching_blocks():
        for k in range(size):
            anchors[a+k] = (float(heard[b+k]["start"]), float(heard[b+k]["end"]))
    if len(anchors) < 0.6 * len(tokens):
        raise ValueError(f"Only {len(anchors)}/{len(tokens)} script words matched")
    print(f"Matched {len(anchors)}/{len(tokens)} script words")
    starts = [None] * len(tokens)
    for i, (start, _) in anchors.items():
        starts[i] = start
    points = [(-1, 0.0)] + [(i, starts[i]) for i in sorted(anchors)] + [(len(tokens), length)]
    for (left, lo), (right, hi) in zip(points, points[1:]):
        for i in range(left+1, right):
            starts[i] = lo + (hi-lo) * (i-left) / (right-left)
    result = []
    for i, word in enumerate(tokens):
        limit = starts[i+1] if i+1 < len(tokens) else length
        end = min(anchors[i][1], limit) if i in anchors else limit
        result.append({"word": word, "start": starts[i], "end": end})
    return result


def write_ass(sentences, words, path, length, keywords):
    lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920",
        "WrapStyle: 2", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Sub,Arial,80,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,420,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Text"]
    chunks = []
    offset = 0
    marked = set()
    for sentence in sentences:
        marked.update(offset+i for i in keyword_positions(sentence, keywords))
        chunks.extend(groups(words[offset:offset+len(sentence)]))
        offset += len(sentence)
    word_offset = 0
    for i, chunk in enumerate(chunks):
        start = float(chunk[0]["start"])
        end = min(length, float(chunk[-1]["end"]),
                  float(chunks[i+1][0]["start"]) if i+1 < len(chunks) else length)
        if round(end*100) <= round(start*100):
            raise ValueError("Subtitle duration is below ASS precision")
        for j, active in enumerate(chunk):
            a = float(active["start"])
            b = float(chunk[j+1]["start"]) if j+1 < len(chunk) else end
            if round(b*100) <= round(a*100):
                raise ValueError("Word duration is below ASS precision")
            parts = []
            for k, w in enumerate(chunk):
                clean = re.sub(r"[{}\\\r\n]", "", w["word"]).strip()
                color = (r"{\c&H00FFFF&}" if k == j else
                         r"{\c&H0000FF&}" if word_offset+k in marked else
                         r"{\c&HFFFFFF&}")
                parts.append(color + clean + r"{\c&HFFFFFF&}")
            lines.append(f"Dialogue: 0,{timestamp(a)},{timestamp(b)},Sub,{' '.join(parts)}")
        word_offset += len(chunk)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")


def image_input(folder, work, seconds):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("Seconds per image must be positive")
    extensions = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    def natural(p):
        return [int(s) if s.isdigit() else s.lower() for s in re.split(r"(\d+)", p.name)]
    files = sorted((p.resolve() for p in folder.iterdir() if p.suffix.lower() in extensions),
                   key=natural)
    if not files:
        raise ValueError("No images found")
    def quote(p):
        return "'" + p.as_posix().replace("'", "'\\''") + "'"
    entries = ["ffconcat version 1.0"]
    for p in files:
        entries += ["file " + quote(p), f"duration {seconds}"]
    entries += ["file " + quote(files[-1])]
    manifest = work / "frames.ffconcat"
    manifest.write_text("\n".join(entries) + "\n", encoding="utf-8")
    return ["-f", "concat", "-safe", "0", "-i", str(manifest)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--video", type=Path)
    source.add_argument("--images", type=Path)
    p.add_argument("--seconds-per-image", type=float, default=1)
    p.add_argument("--voice", required=True, type=Path)
    p.add_argument("--words", required=True, type=Path)
    p.add_argument("--script", required=True, type=Path, help="Canonical subtitle text")
    p.add_argument("--music", type=Path)
    p.add_argument("--music-volume", type=float, default=0.1)
    p.add_argument("--keywords", default="", help="Comma-separated words to color red")
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--ass", type=Path, help="ASS output path (default: beside video)")
    p.add_argument("--ass-only", action="store_true")
    p.add_argument("--preset", choices=("ultrafast", "superfast", "veryfast", "faster",
                                       "fast", "medium", "slow", "slower", "veryslow"),
                   default="medium", help="x264 encoding preset")
    a = p.parse_args()
    out = a.out.resolve()
    ass = (a.ass or out.with_suffix(".ass")).resolve()
    inputs = [x.resolve() for x in (a.video, a.voice, a.words, a.script, a.music) if x]
    if out in inputs or ass in inputs or ass == out:
        raise ValueError("Output paths must differ from inputs")
    out.parent.mkdir(parents=True, exist_ok=True)
    ass.parent.mkdir(parents=True, exist_ok=True)
    length = duration(a.voice)
    heard = read_words(a.words, length)
    sentences = script_sentences(a.script)
    words = align_script([w for sentence in sentences for w in sentence], heard, length)
    keywords = [w.strip() for w in a.keywords.split(",") if w.strip()]
    write_ass(sentences, words, ass, length, keywords)
    if a.ass_only:
        print("Wrote", ass)
        return
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        shutil.copyfile(ass, work / "subs.ass")
        audio = work / "mix.wav"
        mix(a.voice, audio, a.music, a.music_volume)
        norm_filter = loudnorm_args(audio)
        visual = (["-i", str(a.video.resolve())] if a.video else
                  image_input(a.images.resolve(), work, a.seconds_per_image))
        vf = ("fps=30,scale=1080:1920:force_original_aspect_ratio=increase,"
              "crop=1080:1920,setsar=1,tpad=stop_mode=clone:stop_duration="
              f"{length},ass=subs.ass")
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-v", "error", *visual,
             "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
             "-vf", vf, "-af", norm_filter, "-t", str(length),
             "-c:v", "libx264", "-preset", a.preset, "-crf", "18",
             "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", "-movflags", "+faststart", str(out)],
            cwd=work, check=True)
    print("Wrote", out, "and", ass)


if __name__ == "__main__":
    main()
