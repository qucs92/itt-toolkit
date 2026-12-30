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


def check_subtitles(path, length):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    style = next((s.split(",") for s in lines if s.startswith("Style: Sub,")), [])
    if len(style) != 23 or style[3] != "&H00FFFFFF" or style[7] != "-1":
        raise ValueError("Expected bold white Sub style")
    previous = 0
    count = 0
    for line in lines:
        if not line.startswith("Dialogue:"):
            continue
        _, start, end, name, text = line.split(",", 4)
        a, b = seconds(start), seconds(end)
        words = re.sub(r"\{[^}]*\}", "", text).split()
        if name != "Sub" or not 2 <= len(words) <= 3 or a < previous or b <= a or b > length + 0.1:
            raise ValueError(f"Invalid subtitle: {start}–{end}")
        if r"\c&H0000FF&" not in text:
            raise ValueError(f"Missing red keyword: {start}")
        previous = b
        count += 1
    if not count:
        raise ValueError("No subtitle events")
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--voice", type=Path)
    p.add_argument("--ass", type=Path)
    p.add_argument("--strict-freeze", action="store_true")
    a = p.parse_args()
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
            count = check_subtitles(a.ass, ref)
            report("subtitles", True, f"{count} events")
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, ZeroDivisionError) as exc:
        report("validation", False, str(exc))
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
