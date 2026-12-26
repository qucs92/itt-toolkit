# timeline.py: story.json + giong doc -> frame(t). Khong goi Studio.
import difflib, json, math, os, re, unicodedata
from pathlib import Path
from rig import POSES
from locations import floor_y
from project import current, select_cli

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    select_cli()
project = current()
STORY_PATH = Path(os.environ.get("ITT_STORY", HERE / project.story))
SCRIPT_PATH = Path(os.environ.get("ITT_SCRIPT", HERE / project.script))
DEFAULT_WORDS = HERE / project.words
WORDS_PATH = Path(os.environ.get("ITT_WORDS", SCRIPT_PATH.with_name("words.json")
                                if "ITT_SCRIPT" in os.environ else DEFAULT_WORDS))
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", type=Path, default=STORY_PATH)
    parser.add_argument("--script", type=Path)
    parser.add_argument("--words", type=Path)
    args = parser.parse_args()
    STORY_PATH = args.story
    if args.script is not None:
        SCRIPT_PATH = args.script
        if "ITT_WORDS" not in os.environ:
            WORDS_PATH = (DEFAULT_WORDS if SCRIPT_PATH.resolve() == (HERE / "script.txt").resolve()
                          else SCRIPT_PATH.with_name("words.json"))
    if args.words is not None:
        WORDS_PATH = args.words
EASE = 0.5  # giay de chuyen dang
ANGLES = {"face": (6.5, 0, 4.8, 3.9), "side": (6.8, 35, 5.0, 3.8),
          "low": (6.8, 15, 2.4, 3.9), "high": (6.6, 15, 7.4, 3.6)}

def read(name):
    return (HERE / name).read_text(encoding="utf-8-sig")

def norm(w):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", w).lower())

script = [norm(w) for w in SCRIPT_PATH.read_text(encoding="utf-8-sig").split()]
estimated = not WORDS_PATH.is_file()
heard = ([{"word": w, "start": i / 4, "end": (i + 1) / 4}
          for i, w in enumerate(SCRIPT_PATH.read_text(encoding="utf-8-sig").split())]
         if estimated else json.loads(WORDS_PATH.read_text(encoding="utf-8-sig")))
story = json.loads(STORY_PATH.read_text(encoding="utf-8-sig"))
if not script or not heard:
    raise SystemExit("DUNG: script hoac words rong")
ACTORS = tuple(w for w in ("hero", "friend", "double") if w in story["home"])

# moc thoi gian cho tung tu trong script
known = {}
for a, b, n in difflib.SequenceMatcher(None, script, [norm(w["word"]) for w in heard],
                                       autojunk=False).get_matching_blocks():
    for k in range(n):
        known[a + k] = heard[b + k]["start"]
MATCHED = len(known)
if MATCHED < 0.6 * len(script):
    raise SystemExit("DUNG: chi khop %d/%d tu" % (MATCHED, len(script)))
END = heard[-1]["end"]
xs = [-1] + sorted(known) + [len(script)]
ys = [0.0] + [known[i] for i in sorted(known)] + [END]
for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:]):
    for i in range(max(x0 + 1, 0), x1):
        known[i] = y0 + (y1 - y0) * (i - x0) / (x1 - x0)

def place(items):
    """Doi "at" (cum tu) thanh giay, tim lan luot tu tren xuong."""
    pos = 0
    for it in items:
        key = [norm(w) for w in it["at"].split()]
        for i in range(pos, len(script) - len(key) + 1):
            if script[i:i + len(key)] == key:
                pos, it["t"] = i, known[i]
                break
        else:
            raise SystemExit("KHONG THAY cum tu (hoac sai thu tu): " + it["at"])
    return items

SHOTS = place(story["shots"])
EVENTS = place(story["events"])
MOVES = place(story["moves"])
resets = []
for i, event in enumerate(EVENTS):
    if "hold" not in event:
        continue
    end = event["t"] + event["hold"]
    following = next((e["t"] for e in EVENTS[i + 1:] if e["who"] == event["who"]), END)
    if end < following and end < END:
        resets.append({"who": event["who"], "t": end, "pose": "idle"})
EVENTS = sorted(EVENTS + resets, key=lambda e: e["t"])
SHOTS[0]["t"] = 0.0

def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def mix(a, b, u):
    return [p + (q - p) * u for p, q in zip(a, b)]

def ease(x):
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

def vector(key):
    """Dang trong rig.py -> 15 so. wave la dang them."""
    if key == "wave":
        right, left, rest, head = (0, 130, 30, 0), POSES["idle"][2], (0, 0, 0, 0), (0, 0)
    elif key == "explain":
        right, left, rest, head = (30, 18, 70, -20), POSES["idle"][2], (0, 0, 0, 0), (0, 0)
    elif key == "whisper":
        right, left, rest, head = POSES["idle"][1], POSES["idle"][2], (-12, 0, 0, 0), (0, 0)
    else:
        _, right, left, *rest, head = POSES[key]
    return [*right, *left, *rest, *head, 0]

def body(who, t):
    """Than, tay, dau va mat cua mot nhan vat tai giay t."""
    old = new = vector("idle")
    t0, pose, face = -EASE, "idle", "neutral"
    for e in EVENTS:
        if e["who"] != who or e["t"] > t:
            continue
        face = e.get("face", face)
        if "pose" in e or "head" in e:
            old = mix(old, new, ease((e["t"] - t0) / EASE))
            t0 = e["t"]
            if "pose" in e:
                pose = e["pose"]
                new = vector(pose)[:12] + new[12:]
                new = new[:12] + vector(pose)[12:14] + new[14:]
            if "head" in e:
                new = new[:12] + e["head"]
    v = mix(old, new, ease((t - t0) / EASE))
    v[:8] = mix(old, new, ease((t - t0 - 0.08) / EASE))[:8]  # tay theo sau than
    v = alive(v, who, t)
    if pose == "wave":
        v[1] += 12 * math.sin(2 * math.pi * 1.6 * (t - t0)) * smooth((t - t0) / EASE)
    return {"face": face, "right": v[0:4], "left": v[4:8], "lean": v[8], "drop": v[9],
            "thigh": v[10], "knee": v[11], "head": v[12:15]}

def frame(t):
    """Ham thuan: cung t cho cung ket qua."""
    n = max(i for i, s in enumerate(SHOTS) if s["t"] <= t)
    shot = SHOTS[n]
    end = SHOTS[n + 1]["t"] if n + 1 < len(SHOTS) else END
    u = smooth((t - shot["t"]) / max(end - shot["t"], 1e-6))
    light = [s["light"] for s in SHOTS[:n + 1] if "light" in s][-1]
    place_ = {w: shot.get(w, story["home"][w]) for w in ACTORS}
    if "friend_to" in shot:
        place_["friend"] = mix(place_["friend"], shot["friend_to"], u)
    walk, step = {}, {}
    for m in MOVES:
        k = (t - m["t"]) / m["dur"]
        if 0 <= k < 1:
            place_[m["who"]] = mix(m["from"], m["to"], k)
            total = math.dist(m["from"][:2], m["to"][:2])
            done = total * k
            amp = smooth(min(done, total - done) / 0.6)
            ph = 2 * math.pi * done / 3.8
            step[m["who"]] = (amp, ph)
            walk[m["who"]] = [28 * amp * math.sin(ph), 45 * amp * max(0, math.cos(ph)),
                              45 * amp * max(0, -math.cos(ph))]
    if "angle" in shot:
        dist, off, height, look = ANGLES[shot["angle"]]
        x, z, yaw = place_[shot["who"]]
        yaw = shot.get(shot["who"], story["home"][shot["who"]])[2]  # nguoi quay nguoi, may khong xoay theo
        y = floor_y(x, z)
        a = math.radians(yaw + off)
        d = dist * (1 - 0.08 * u)  # day may vao nhe
        cam = [[x - d * math.sin(a), y + height, z - d * math.cos(a)], [x, y + look, z]]
    else:
        if shot.get("glide"):  # troi deu, khong dung giua hai cau
            u = min(max((t - shot["t"]) / max(end - shot["t"], 1e-6), 0.0), 1.0)
        cam = [mix(shot["cam"][0], shot["to"][0], u), mix(shot["cam"][1], shot["to"][1], u)]
    return {"shot": n, "t": t, "walkers": shot.get("walkers", False), "props": shot.get("props", ""), "age": t - shot["t"], "light": light, "cam": cam,
            **{w: {"at": place_[w], "y": floor_y(*place_[w][:2]), "walk": walk.get(w), **moving(body(w, t), step.get(w))} for w in ACTORS}}

if __name__ == "__main__":
    print("Khop %d/%d tu, dai %.2f s%s" % (MATCHED, len(script), END, " (uoc tinh 4 tu/s)" if estimated else ""))
    for n, s in enumerate(SHOTS):
        f = frame(s["t"] + 0.35)
        print("%2d  %6.2f s  %-16s %-7s hero=%-7s friend=%s" % (
            n + 1, s["t"], s["at"], f["light"], f["hero"]["face"], f["friend"]["face"]))
    assert all(frame(i / 10) == frame(i / 10) for i in range(int(END * 10)))
    print("XONG")
