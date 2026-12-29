"""Trộn nhạc nền và tiếng động (SFX) vào giọng đọc bằng ffmpeg.

Mốc thời gian lấy theo câu trong story/kich_ban.md, khớp từ bằng
audio/words_denpho.json (cách khớp giống timeline.py).
File âm thanh đặt trong audio/sfx theo dạng <ten>_1.mp3:
nhac, chan, vali, congtac, den, khoa, xich, cua.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
SFX_NAMES = ("nhac", "chan", "vali", "congtac", "den", "khoa", "xich", "cua")

# (số câu, cụm từ neo trong câu, tên tiếng, âm lượng)
# Cụm từ None nghĩa là đặt ngay đầu câu.
CUES = [
    (1, "đèn phố", "den", 0.30),
    (2, "kéo vali", "vali", 0.45),
    (2, "bước vào", "chan", 0.40),
    (4, "cột đèn", "den", 0.25),
    (8, "bước vào", "chan", 0.40),
    (8, "nhà", "cua", 0.45),
    (9, "móc khóa", "khoa", 0.50),
    (11, "đèn phố", "den", 0.35),
    (14, "lùi lại", "chan", 0.35),
    (17, "gạt công tắc", "congtac", 0.65),
    (18, "bật sáng", "den", 0.45),
    (19, "chạy ra", "cua", 0.50),
    (19, "dưới chân", "chan", 0.45),
    (22, "bước nhanh", "chan", 0.45),
    (23, "móc khóa", "khoa", 0.30),
    (26, "móc khóa", "khoa", 0.55),
    (27, "xích", "xich", 0.60),
    (28, "lê bước", "chan", 0.40),
    (28, "trạm xe", "xich", 0.35),
    (30, "dây xích", "xich", 0.45),
    (31, "bước tới", "chan", 0.35),
    (33, "quay lại", "chan", 0.40),
    (38, "mở cửa", "cua", 0.50),
    (38, "bước vào", "chan", 0.40),
    (38, "đóng sập", "cua", 0.65),
    (39, "dây xích", "xich", 0.60),
    (41, "tháo sợi xích", "xich", 0.50),
    (42, "bật sáng", "congtac", 0.55),
    (42, "đèn nhà", "den", 0.35),
    (43, "vali khác", "vali", 0.45),
    (46, "Đèn phố", "den", 0.35),
]

MUSIC_VOL = 0.10  # ~ -18.4 dB, nhỏ hơn giọng rõ rệt
MUSIC_FADE_IN = 1.0
MUSIC_FADE_OUT = 2.5


def norm(w):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", w).lower())


def parse_script(path):
    """Đọc bảng câu trong story/kich_ban.md -> dict {số_câu: câu_đọc}."""
    sentences = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|", line)
        if m:
            sentences[int(m.group(1))] = m.group(2).strip()
    if not sentences:
        raise SystemExit(f"DUNG: khong doc duoc cau nao tu {path}")
    return sentences


def align_words(sentences, words_path):
    """Khớp từ trong kịch bản với words_denpho.json (cách làm từ timeline.py)."""
    heard = json.loads(words_path.read_text(encoding="utf-8-sig"))
    if not heard:
        raise SystemExit(f"DUNG: {words_path} rong")

    script_words = []
    spans = {}
    for num in sorted(sentences):
        tokens = [norm(w) for w in sentences[num].split()]
        tokens = [t for t in tokens if t]
        start_i = len(script_words)
        script_words.extend(tokens)
        spans[num] = (start_i, len(script_words))

    known = {}
    matcher = difflib.SequenceMatcher(
        None,
        script_words,
        [norm(w["word"]) for w in heard],
        autojunk=False,
    )
    for a, b, n in matcher.get_matching_blocks():
        for k in range(n):
            known[a + k] = heard[b + k]["start"]

    matched = len(known)
    if matched < 0.6 * len(script_words):
        raise SystemExit(f"DUNG: chi khop {matched}/{len(script_words)} tu")

    end = heard[-1]["end"]
    xs = [-1] + sorted(known) + [len(script_words)]
    ys = [0.0] + [known[i] for i in sorted(known)] + [end]
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:]):
        for i in range(max(x0 + 1, 0), x1):
            known[i] = y0 + (y1 - y0) * (i - x0) / (x1 - x0)

    return script_words, spans, known, matched, end


def cue_time(num, phrase, script_words, spans, known):
    """Tìm mốc giây của cụm từ trong câu `num`, fallback về đầu câu."""
    s0, s1 = spans[num]
    if not phrase:
        return known[s0]
    key = [norm(w) for w in phrase.split() if norm(w)]
    for i in range(s0, s1 - len(key) + 1):
        if script_words[i:i + len(key)] == key:
            return known[i]
    print(f"[CANH BAO] Khong thay cum '{phrase}' trong cau {num}, dung dau cau.")
    return known[s0]


def discover_sfx(sfx_dir):
    """Tìm file <ten>_<so>.mp3 trong sfx_dir cho từng loại âm thanh."""
    found = {}
    for name in SFX_NAMES:
        pat = re.compile(rf"^{re.escape(name)}_(\d+)\.mp3$", re.IGNORECASE)
        matches = []
        if sfx_dir.is_dir():
            for p in sfx_dir.iterdir():
                if not p.is_file():
                    continue
                m = pat.match(p.name)
                if m:
                    matches.append((int(m.group(1)), p))
        matches.sort(key=lambda x: x[0])
        found[name] = [p for _, p in matches]
        if not found[name]:
            print(f"[CANH BAO] Thieu file am thanh '{name}' ({name}_1.mp3) trong {sfx_dir} -> bo qua.")
    return found


def probe_duration(audio_path):
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "csv=p=0",
            str(audio_path),
        ],
        text=True,
    ).strip()
    return float(out)


def build_ffmpeg_cmd(voice_path, out_path, duration, music_file, placed_sfx, music_vol):
    inputs = ["-i", str(voice_path)]
    filters = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v0]"]
    mix_labels = ["[v0]"]
    idx = 1

    if music_file is not None:
        inputs += ["-stream_loop", "-1", "-i", str(music_file)]
        fade_out_start = max(0.0, duration - MUSIC_FADE_OUT)
        fade_out_dur = min(MUSIC_FADE_OUT, duration)
        filters.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={music_vol:.4f},"
            f"afade=t=in:st=0:d={min(MUSIC_FADE_IN, duration):.3f},"
            f"afade=t=out:st={fade_out_start:.3f}:d={fade_out_dur:.3f}[m0]"
        )
        mix_labels.append("[m0]")
        idx += 1

    for t, path, vol, _name, _num in placed_sfx:
        ms = max(0, int(round(t * 1000)))
        inputs += ["-i", str(path)]
        fade = min(0.9, probe_duration(path) * 0.45)  # tat dan, khong cat ngang
        filters.append(
            f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"areverse,afade=t=in:d={fade:.3f},areverse,"
            f"volume={vol * 0.55:.4f},adelay={ms}|{ms}[s{idx}]"
        )
        mix_labels.append(f"[s{idx}]")
        idx += 1

    if len(mix_labels) == 1:
        filters.append("[v0]alimiter=limit=0.95:level=disabled[out]")
    else:
        n = len(mix_labels)
        bg = "".join(mix_labels[1:])
        join = f"amix=inputs={n - 1}:duration=longest:normalize=0," if n > 2 else ""
        filters.append(f"{bg}{join}apad[bg]")
        filters.append("[v0]asplit[voice][key]")  # co giong doc thi nen tu nho lai
        filters.append("[bg][key]sidechaincompress=threshold=0.04:ratio=2.5:attack=15:release=400[duck]")
        filters.append(
            "[voice][duck]amix=inputs=2:duration=first:normalize=0,"
            "alimiter=limit=0.95:level=disabled[out]"
        )

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-v", "warning",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[out]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le",
        "-t", f"{duration:.3f}",
        str(out_path),
    ]
    return cmd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", type=Path, default=HERE / "audio" / "voice_denpho_final.wav")
    parser.add_argument("--script", type=Path, default=HERE / "story" / "kich_ban.md")
    parser.add_argument("--words", type=Path, default=HERE / "audio" / "words_denpho.json")
    parser.add_argument("--sfx-dir", type=Path, default=HERE / "audio" / "sfx")
    parser.add_argument("--out", type=Path, default=HERE / "audio" / "mix_denpho.wav")
    parser.add_argument("--music-vol", type=float, default=MUSIC_VOL)
    parser.add_argument("--dry-run", action="store_true", help="Chỉ in mốc thời gian, không chạy ffmpeg.")
    args = parser.parse_args()

    if not args.voice.is_file():
        raise SystemExit(f"DUNG: khong thay giong doc {args.voice}")
    if not args.script.is_file():
        raise SystemExit(f"DUNG: khong thay kich ban {args.script}")
    if not args.words.is_file():
        raise SystemExit(f"DUNG: khong thay file moc tu {args.words}")

    sentences = parse_script(args.script)
    script_words, spans, known, matched, end = align_words(sentences, args.words)
    print(f"Khop {matched}/{len(script_words)} tu, dai {end:.2f} s ({len(sentences)} cau)")

    duration = probe_duration(args.voice)
    sfx_files = discover_sfx(args.sfx_dir)
    music_file = sfx_files["nhac"][0] if sfx_files["nhac"] else None
    if music_file:
        print(f"Nhac nen: {music_file.name} (am luong {args.music_vol:.2f})")

    counters = {name: 0 for name in SFX_NAMES}
    placed_sfx = []
    for num, phrase, name, vol in CUES:
        if num not in spans:
            print(f"[CANH BAO] Khong co cau {num} trong {args.script} -> bo qua.")
            continue
        t = cue_time(num, phrase, script_words, spans, known)
        if t >= duration:
            continue
        variants = sfx_files.get(name, [])
        if not variants:
            continue
        pick = variants[counters[name] % len(variants)]
        counters[name] += 1
        placed_sfx.append((t, pick, vol, name, num))
        print(f"  {t:6.2f} s  cau {num:2d}  {name:<7s}  {pick.name:<14s}  vol={vol:.2f}")

    print(f"Tong SFX dat: {len(placed_sfx)}, nhac: {'co' if music_file else 'khong'}, thoi luong: {duration:.2f} s")
    if args.dry_run:
        return

    args.out.parent.mkdir(parents=True, exist_ok=True)
    cmd = build_ffmpeg_cmd(args.voice, args.out, duration, music_file, placed_sfx, args.music_vol)
    subprocess.run(cmd, check=True)
    print(f"Da xuat: {args.out}")


if __name__ == "__main__":
    main()
