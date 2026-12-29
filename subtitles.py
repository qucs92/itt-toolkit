import argparse, difflib, json, math, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path
from project import select_cli

os.chdir(Path(__file__).parent)
project = select_cli()
parser = argparse.ArgumentParser(description="Tạo phụ đề và ghép giọng đọc.")
parser.add_argument("--ass-only", action="store_true", help="Chỉ tạo ASS, không xuất video")
args = parser.parse_args()
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
script = project.script.read_text(encoding="utf-8-sig").split()
heard = json.loads(project.words.read_text(encoding="utf-8"))
duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
    "format=duration", "-of", "csv=p=0", str(project.voice)]).decode().strip())

def norm(w):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", w).lower())

times = [None] * len(script)
matcher = difflib.SequenceMatcher(None, [norm(w) for w in script],
    [norm(w["word"]) for w in heard], autojunk=False)
for a, b, size in matcher.get_matching_blocks():
    for k in range(size):
        times[a + k] = (heard[b + k]["start"], heard[b + k]["end"])

matched = sum(t is not None for t in times)
print("Khop %d/%d tu (Whisper nghe %d tu)" % (matched, len(script), len(heard)))
if matched < 0.6 * len(script):
    sys.exit("DUNG: khop qua it. Kiem tra script.txt, voice.wav va chay lai words.py.")

i, n = 0, len(script)
while i < n:
    if times[i] is not None:
        i += 1
        continue
    j = i
    while j < n and times[j] is None:
        j += 1
    first = i
    lo = times[i - 1][1] if i > 0 else 0.0
    hi = times[j][0] if j < n else duration
    if hi - lo < 0.1 * (j - i):
        if i > 0:
            first = i - 1
            lo = times[first][0]
        elif j < n:
            hi = times[j][1]
            j += 1
    total = sum(len(w) for w in script[first:j])
    t = lo
    for k in range(first, j):
        step = (hi - lo) * len(script[k]) / total
        times[k] = (t, t + step)
        t += step
    i = j

words = [{"start": s, "end": e} for s, e in times]

clauses, cur = [], []
for i, w in enumerate(script):
    cur.append(i)
    if re.search(r"[.,:;!?]$", w) or i == len(script) - 1:
        clauses.append(cur)
        cur = []

chunks = []
for c in clauses:
    k = math.ceil(len(c) / 3)
    size, extra = divmod(len(c), k)
    p = 0
    for j in range(k):
        m = size + (1 if j < extra else 0)
        chunks.append(c[p:p + m])
        p += m

# Ghép cụm đơn lẻ với cụm bên cạnh để giữ 2–4 từ mỗi lần.
for index in range(len(chunks) - 1, -1, -1):
    if index >= len(chunks) or len(chunks[index]) != 1:
        continue
    if index > 0 and len(chunks[index - 1]) < 4:
        chunks[index - 1].extend(chunks.pop(index))
    elif index + 1 < len(chunks) and len(chunks[index + 1]) < 4:
        chunks[index].extend(chunks.pop(index + 1))

def ts(t):
    cs = int(round(t * 100))
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

def pick_font():
    """Chon font Roboto (ket hop Bold=-1) neu may co Roboto Bold, khong thi Arial."""
    candidates = []
    if os.name == "nt":
        import winreg
        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                with winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts") as key:
                    count = winreg.QueryInfoKey(key)[1]
                    for i in range(count):
                        name, data, _ = winreg.EnumValue(key, i)
                        candidates.append(f"{name} {data}")
            except OSError:
                pass
        for folder in (Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
                       Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts"):
            if folder.is_dir():
                candidates.extend(p.name for p in folder.iterdir() if p.is_file())
    elif shutil.which("fc-list"):
        out = subprocess.run(["fc-list", ":family=Roboto:style=Bold"],
                             capture_output=True, text=True, check=False).stdout
        if out.strip():
            return "Roboto"
    for item in candidates:
        low = item.lower()
        if "roboto" in low and ("bold" in low or "robotobold" in low or "roboto-bold" in low):
            if "italic" not in low and "condensed" not in low:
                return "Roboto"
    return "Arial"

font_name = pick_font()
print("Font phụ đề:", font_name)

lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    f"Style: Sub,{font_name},80,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,420,1", "",
    "[Events]", "Format: Layer, Start, End, Style, Text"]

for c, ch in enumerate(chunks):
    limit = words[chunks[c + 1][0]]["start"] if c + 1 < len(chunks) else duration
    end = min(words[ch[-1]]["end"] + 0.3, limit)
    for j, i in enumerate(ch):
        a = words[i]["start"]
        b = words[ch[j + 1]]["start"] if j + 1 < len(ch) else end
        text = " ".join(r"{\c&H00FFFF&}" + script[x] + r"{\c&HFFFFFF&}" if x == i else script[x] for x in ch)
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,{text}")
    print(f"{words[ch[0]]['start']:5.2f}  " + " ".join(script[x] for x in ch))

project.subtitles.write_text("\n".join(lines), encoding="utf-8-sig")
print("Đã tạo:", project.subtitles)
if args.ass_only:
    sys.exit(0)

mix = Path("audio/mix_denpho.wav")
output_audio = mix if mix.is_file() else project.voice
print("Nguồn tiếng video:", output_audio)

preprocess = "acompressor=threshold=0.03:ratio=3:attack=2:release=100,"
measurement = subprocess.run(
    ["ffmpeg", "-hide_banner", "-nostats", "-i", str(output_audio),
     "-af", preprocess + "loudnorm=I=-14:TP=-1.8:LRA=11:print_format=json", "-f", "null", "-"],
    capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
match = re.search(r'\{\s*"input_i".*?\}', measurement.stderr, re.S)
if not match:
    sys.exit("Không đọc được kết quả đo loudnorm.")
levels = json.loads(match.group())
for key in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset"):
    if not math.isfinite(float(levels[key])):
        sys.exit("Giá trị loudnorm không hợp lệ: " + key)
print("Lượt đo loudnorm:", levels["input_i"], "LUFS,", levels["input_tp"], "dBTP")
normalization = (
    preprocess + "loudnorm=I=-14:TP=-1.8:LRA=11"
    f":measured_I={levels['input_i']}:measured_TP={levels['input_tp']}"
    f":measured_LRA={levels['input_lra']}:measured_thresh={levels['input_thresh']}"
    f":offset={levels['target_offset']}:linear=true"
)

subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(project.clip),
    "-i", str(output_audio), "-map", "0:v", "-map", "1:a",
    "-vf", f"scale=1080:1920,ass={project.subtitles.as_posix()}",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-af", normalization, "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
    "-t", str(duration), str(project.final)], check=True)
print("Done:", project.final, duration, "s")
