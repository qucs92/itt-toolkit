"""Kiểm tra video thành phẩm bằng ffprobe và ffmpeg."""
import argparse
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from project import select_cli

ROOT = Path(__file__).resolve().parent
LENGTH_TOLERANCE = 0.1


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-of", "json", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    return json.loads(result.stdout)


def stream(info, kind):
    return next((s for s in info["streams"] if s["codec_type"] == kind), None)


def duration(info, kind):
    s = stream(info, kind)
    if s is None:
        raise ValueError(f"Thiếu luồng {kind}")
    value = float(s.get("duration") or info["format"]["duration"])
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Thời lượng không hợp lệ")
    return value


def scan(path):
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-map", "0:v:0", "-map", "0:a:0",
         "-vf", "blackdetect=d=0.1:pix_th=0.10:pic_th=0.98,freezedetect=n=-60dB:d=2",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    return result.stderr


def freeze_intervals(log, video_duration):
    intervals = []
    start = None
    for kind, value in re.findall(r"lavfi\.freezedetect\.freeze_(start|end):\s*([\d.]+)", log):
        if kind == "start":
            start = float(value)
        elif start is not None:
            intervals.append((start, float(value)))
            start = None
    if start is not None:
        intervals.append((start, video_duration))
    return [(a, b) for a, b in intervals if b - a > 2]


def check_subtitles(path, voice):
    """Kiểm tra ASS và mốc thời gian mà không cần video."""
    def seconds(value):
        h, m, s = value.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)

    ass = path.read_text(encoding="utf-8-sig")
    style = next((line for line in ass.splitlines() if line.startswith("Style: Sub,")), "")
    fields = style.split(",")
    if len(fields) != 23 or fields[2] != "80" or fields[5] != "&H00000000" or fields[7] != "-1" or fields[16] != "6":
        raise ValueError("Style thiếu hoặc sai chữ đậm, cỡ hay viền")
    events = [line.split(",", 4) for line in ass.splitlines() if line.startswith("Dialogue:")]
    if not events:
        raise ValueError("Không có phụ đề")
    length = duration(probe(voice), "audio")
    previous = 0.0
    for _, start, end, name, text in events:
        a, b = seconds(start), seconds(end)
        count = len(re.sub(r"\{[^}]*\}", "", text).split())
        if name != "Sub" or not 2 <= count <= 4 or a < previous or b <= a or b > length + 0.1:
            raise ValueError(f"Cụm hoặc thời gian không hợp lệ: {start}–{end}, {count} từ")
        previous = b
    return len(events), length


def main():
    project = select_cli()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", nargs="?", type=Path, default=ROOT / project.final)
    parser.add_argument("voice", nargs="?", type=Path, default=ROOT / project.voice)
    parser.add_argument("--subtitles-only", action="store_true", help="Chỉ kiểm ASS và giọng đọc")
    args = parser.parse_args()
    if args.subtitles_only:
        try:
            count, length = check_subtitles(ROOT / project.subtitles, args.voice)
            print(f"ĐẠT Phụ đề: {count} sự kiện, giọng {length:.2f}s")
            return 0
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
            print(f"LỖI Phụ đề: {exc}")
            return 1
    failures = 0

    def report(label, ok, detail):
        nonlocal failures
        print(f"{'ĐẠT' if ok else 'LỖI'} {label}: {detail}")
        failures += not ok

    try:
        video = probe(args.video)
        v = stream(video, "video")
        if v is None:
            raise ValueError("Thiếu luồng video")
        vd = duration(video, "video")
        report("Độ phân giải", (v["width"], v["height"]) == (1080, 1920),
               f'{v["width"]}x{v["height"]}')
        fps = Fraction(v.get("avg_frame_rate", "0/1"))
        report("FPS", fps == 30, f"{fps} fps")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, ZeroDivisionError) as exc:
        report("Video", False, str(exc))
        return 1

    try:
        voice_duration = duration(probe(args.voice), "audio")
        ad = duration(video, "audio")
        delta = max(abs(vd - voice_duration), abs(ad - voice_duration))
        report("Thời lượng", delta <= LENGTH_TOLERANCE,
               f"video {vd:.3f}s, audio {ad:.3f}s, voice {voice_duration:.3f}s")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
        report("Thời lượng", False, str(exc))

    try:
        log = scan(args.video)
        match = re.search(r'\{\s*"input_i".*?\}', log, re.S)
        if not match:
            raise ValueError("Không đọc được kết quả loudnorm")
        levels = json.loads(match.group())
        integrated, peak = float(levels["input_i"]), float(levels["input_tp"])
        report("Âm lượng", abs(integrated + 14) <= 2 and peak <= -1,
               f"{integrated:.2f} LUFS, {peak:.2f} dBTP")
        blacks = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", log)
        report("Khung đen", not blacks,
               ", ".join(f"{a}–{b}s" for a, b, _ in blacks) or "không có đoạn ≥0.1s")
        freezes = freeze_intervals(log, vd)
        report("Đứng hình", not freezes,
               ", ".join(f"{a:.3f}–{b:.3f}s" for a, b in freezes) or "không có đoạn >2s")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
        report("Phân tích âm thanh và khung hình", False, str(exc))
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
