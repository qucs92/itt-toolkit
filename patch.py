# PATCH 9: phu de chay theo giong, chuyen dong mem hon
import json, os, shutil, subprocess, sys, time
from pathlib import Path

def edit(text, old, new, count=1):
    if text.count(old) != count:
        raise SystemExit("KHONG KHOP, chua sua gi: " + old)
    return text.replace(old, new)

names = ("timeline.py", "story.json", "subtitles.py")
src = {n: Path(n).read_text(encoding="utf-8-sig") for n in names}

t = edit(src["timeline.py"], "EASE = 0.3 ", "EASE = 0.5 ")
t = edit(t, "def vector(key):", '''def ease(x):
    """Vao em, lo qua dich mot chut roi ve."""
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x) + 1.1 * x ** 3 * (1 - x)

def alive(v, who, t):
    """Tho va doi trong tam nhe, dau giu yen."""
    o = 0 if who == "hero" else 2.1
    b = math.sin(2 * math.pi * 0.3 * t + o)
    w = math.sin(2 * math.pi * 0.17 * t + o)
    v = list(v)
    v[1] += 2.5 * b
    v[5] += 2.5 * b
    v[2] += 4 * w
    v[6] -= 4 * w
    v[8] += 1.5 * w
    v[12] -= 1.5 * w
    return v

def moving(c, step):
    if step:
        amp, ph = step
        c["drop"] -= 0.15 * amp * abs(math.sin(ph))
        c["lean"] -= 5 * amp
    return c

def vector(key):''')
t = edit(t, 'old = mix(old, new, smooth((e["t"] - t0) / EASE))',
         'old = mix(old, new, ease((e["t"] - t0) / EASE))')
t = edit(t, '    v = mix(old, new, smooth((t - t0) / EASE))\n',
         '''    v = mix(old, new, ease((t - t0) / EASE))
    v[:8] = mix(old, new, ease((t - t0 - 0.08) / EASE))[:8]  # tay theo sau than
    v = alive(v, who, t)
''')
t = edit(t, '    elif key == "whisper":\n', '''    elif key == "explain":
        right, left, rest, head = (30, 18, 70, -20), POSES["idle"][2], (0, 0, 0, 0), (0, 0)
    elif key == "whisper":
''')
t = edit(t, "    walk = {}\n", "    walk, step = {}, {}\n")
t = edit(t, "            walk[m[\"who\"]] = [", "            step[m[\"who\"]] = (amp, ph)\n            walk[m[\"who\"]] = [")
t = edit(t, '**body(w, t)}', '**moving(body(w, t), step.get(w))}')

story = json.loads(src["story.json"])
events = story["events"]
def find(at, who):
    return next(i for i, e in enumerate(events) if e["at"] == at and e["who"] == who)
events[find("ở đây", "friend")]["pose"] = "explain"
events[find("Sau đó", "friend")]["pose"] = "idle"
i = find("Anh ta nghiêng", "friend")
events[i:i] = [{"at": "anh đứng", "who": "hero", "pose": "point"},
               {"at": "cả đêm", "who": "hero", "pose": "idle"}]

u = edit(src["subtitles.py"], '        text = " ".join(script[x] for x in ch)',
    '        text = " ".join("{\\c&H00FFFF&}" + script[x] + "{\\c&HFFFFFF&}" if x == i else script[x] for x in ch)')

for n in names + ("clip.mp4", "final_test.mp4"):
    if Path(n).exists():
        shutil.copy(n, n + ".bak9")
for n, text in (("timeline.py", t), ("subtitles.py", u),
                ("story.json", json.dumps(story, ensure_ascii=False, indent=1))):
    Path(n).write_text(text, encoding="utf-8")

print("Da va. Bam sang Studio ngay (8 giay)...", flush=True)
time.sleep(8)
subprocess.run([sys.executable, "film.py"], check=True)
subprocess.run([sys.executable, "subtitles.py"], check=True)
os.startfile("final_test.mp4")
print("XONG")
