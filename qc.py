"""Check vertical output, loudness and optional ASS subtitles."""
import argparse
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from mix import duration
from subtitles import keyword_positions, script_sentences


def probe(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                        "-of", "json", str(path)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", check=True)
    return json.loads(p.stdout)


def stream(info, kind):
    return next((s for s in info["streams"] if s["codec_type"] == kind), None)


def seconds(stamp):
    h, m, s = stamp.split(":")
    return int(h)*3600 + int(m)*60 + float(s)


def check_subtitles(path, length, script=None, keywords=None):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    style = next((s.split(",") for s in lines if s.startswith("Style: Sub,")), [])
    if len(style) != 23 or style[3] != "&H00FFFFFF" or style[7] != "-1":
        raise ValueError("Expected bold white Sub style")
    previous = 0
    count = 0
    actual = []
    sentences = script_sentences(script) if script else None
    expected = [w for s in sentences for w in s] if sentences else None
    boundaries = set()
    if sentences:
        pos = 0
        for sentence in sentences:
            pos += len(sentence)
            boundaries.add(pos)
    phrase = None
    next_active = 0
    color_records = []
    for line in lines:
        if not line.startswith("Dialogue:"):
            continue
        _, start, end, name, text = line.split(",", 4)
        a, b = seconds(start), seconds(end)
        words = re.sub(r"\{[^}]*\}", "", text).split()
        if name != "Sub" or not 1 <= len(words) <= 3 or a < previous or b <= a or b > length + 0.1:
            raise ValueError(f"Invalid subtitle: {start}–{end}")
        color = "white"
        colors = []
        for token in text.split():
            token_colors = []
            for part in re.findall(r"\{[^}]*\}|[^{}]+", token):
                if part == r"{\c&H0000FF&}":
                    color = "red"
                elif part == r"{\c&HFFFFFF&}":
                    color = "white"
                elif part == r"{\c&H00FFFF&}":
                    color = "yellow"
                elif part.startswith("{"):
                    raise ValueError(f"Unexpected ASS tag: {part}")
                elif part:
                    token_colors.append(color)
            if len(set(token_colors)) != 1:
                raise ValueError(f"Invalid word color: {token}")
            colors.append(token_colors[0])
        if colors.count("yellow") != 1:
            raise ValueError(f"Expected one active word: {start}")
        active = colors.index("yellow")
        if active == 0:
            if phrase is not None:
                raise ValueError(f"Incomplete phrase: {start}")
            phrase = words
            next_active = 0
        if phrase != words or active != next_active:
            raise ValueError(f"Invalid active word order: {start}")
        color_records.append((len(actual), colors, active))
        next_active += 1
        if next_active == len(phrase):
            single_sentence = len(phrase) == 1 and len(actual)+1 in boundaries and (
                len(actual) == 0 or len(actual) in boundaries)
            if len(phrase) == 1 and not single_sentence:
                raise ValueError(f"Unexpected single-word phrase: {start}")
            if expected is not None and any(
                    len(actual) < boundary < len(actual)+len(phrase) for boundary in boundaries):
                raise ValueError(f"Subtitle crosses sentence boundary: {start}")
            actual.extend(phrase)
            phrase = None
            count += 1
        previous = b
    if phrase is not None:
        raise ValueError("Incomplete final phrase")
    if not count:
        raise ValueError("No subtitle events")
    if expected is not None and actual != expected:
        i = next((i for i, (x, y) in enumerate(zip(actual, expected)) if x != y),
                 min(len(actual), len(expected)))
        raise ValueError(f"Subtitle differs from script at word {i+1}")
    if keywords is not None:
        marked = set()
        offset = 0
        for sentence in sentences or [actual]:
            marked.update(offset+i for i in keyword_positions(sentence, keywords))
            offset += len(sentence)
        for offset, colors, active in color_records:
            for i, color in enumerate(colors):
                wanted = "yellow" if i == active else "red" if offset+i in marked else "white"
                if color != wanted:
                    raise ValueError(f"Incorrect word color: {actual[offset+i]}")
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--voice", type=Path)
    p.add_argument("--ass", type=Path)
    p.add_argument("--script", type=Path, help="Check subtitle text against canonical script")
    p.add_argument("--keywords", help="Comma-separated words allowed to be red")
    p.add_argument("--strict-freeze", action="store_true")
    a = p.parse_args()
    if (a.script or a.keywords is not None) and not a.ass:
        p.error("--script and --keywords require --ass")
    failures = 0

    def report(label, ok, detail):
        nonlocal failures
        print(("PASS" if ok else "FAIL"), label, detail)
        failures += int(not ok)

    try:
        info = probe(a.video)
        v, audio = stream(info, "video"), stream(info, "audio")
        if not v or not audio:
            raise ValueError("Video and audio streams required")
        report("size", (v["width"], v["height"]) == (1080, 1920),
               f'{v["width"]}x{v["height"]}')
        fps = Fraction(v["avg_frame_rate"])
        report("fps", fps == 30, str(fps))
        length = duration(a.video)
        vd = float(v.get("duration") or length)
        ad = float(audio.get("duration") or length)
        ref = duration(a.voice) if a.voice else length
        report("duration", max(abs(vd-ref), abs(ad-ref)) <= 0.15,
               f"video={vd:.3f} audio={ad:.3f} reference={ref:.3f}s")
        proc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-nostats", "-i", str(a.video),
             "-map", "0:v:0", "-map", "0:a:0", "-vf",
             "blackdetect=d=0.1:pix_th=0.10:pic_th=0.98,freezedetect=n=-60dB:d=2",
             "-af", "loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json",
             "-f", "null", "-"], capture_output=True, text=True,
            encoding="utf-8", errors="replace", check=True)
        log = proc.stderr
        match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
        if not match:
            raise ValueError("No loudness measurement")
        levels = json.loads(match.group())
        loud, peak = float(levels["input_i"]), float(levels["input_tp"])
        report("loudness", math.isfinite(loud) and abs(loud+14) <= 1 and peak <= -1,
               f"{loud:.2f} LUFS {peak:.2f} dBTP")
        blacks = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", log)
        report("black", not blacks, str(blacks))
        freezes = re.findall(r"lavfi\.freezedetect\.freeze_start:\s*([\d.]+)", log)
        if a.strict_freeze:
            report("freeze", not freezes, str(freezes))
        else:
            print("INFO freeze starts:", freezes)
        if a.ass:
            keywords = ([w.strip() for w in a.keywords.split(",") if w.strip()]
                        if a.keywords is not None else None)
            count = check_subtitles(a.ass, ref, a.script, keywords)
            report("subtitles", True, f"{count} phrases")
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, ZeroDivisionError) as exc:
        report("validation", False, str(exc))
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
