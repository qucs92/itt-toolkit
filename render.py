import json, math, shutil, subprocess, sys, time
from pathlib import Path
from studio import Studio
from cast import BUILD
from town import TOWN

FPS = 30
PREVIEW = "test" in sys.argv
SECONDS = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
    "format=duration", "-of", "csv=p=0", "audio/voice.wav"]).decode().strip())
scene = json.loads(Path("scene.json").read_text(encoding="utf-8-sig"))
shots = scene["shots"]
ROOTS = {"Hero": (10, 0), "Friend": (6.8, 5)}

ARM = """
do
local arm = workspace.ITT_Cast.%s.ArmR
arm.Size = Vector3.new(1, 2, 1.04)
arm.CFrame = CFrame.new(%.3f, 0, %.3f) * CFrame.new(%.3f, 3.5, 0)
    * CFrame.Angles(0, 0, math.rad(%.3f)) * CFrame.new(0, -0.5, 0)
end
"""

def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def arm_angle(who, t):
    best = 0.0
    for w in scene["waves"]:
        if w["who"] != who or t < w["start"]:
            continue
        u = t - w["start"]
        a = 150 * smooth(u / 0.6) if u < 0.6 else 150 + 18 * math.sin(4 * math.pi * (u - 0.6))
        best = max(best, a * (1 - smooth((t - w["end"]) / 0.4)))
    return best

def pose(t):
    code = ""
    for who, (x, z) in ROOTS.items():
        a = arm_angle(who, t)
        code += ARM % (who, x, z, 1.5 - 0.3 * smooth((a - 30) / 100), a)
    return code + 'return "ok"'

def shot_range(i):
    end = shots[i + 1]["start"] if i + 1 < len(shots) else SECONDS
    return shots[i]["start"], end

def camera(t):
    i = max(k for k, sh in enumerate(shots) if sh["start"] <= t)
    start, end = shot_range(i)
    u = smooth((t - start) / (end - start))
    a, b = shots[i]["from"], shots[i]["to"]
    return tuple([p + (q - p) * u for p, q in zip(a[key], b[key])] for key in ("pos", "look"))

def is_black(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "blackframe=amount=90:threshold=32", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace", check=True)
    return "pblack:" in r.stderr

def shoot(s, t, path, tries=10):
    s.luau(pose(t))
    for n in range(tries):
        s.capture(*camera(t), str(path))
        if not is_black(path):
            return
        print("Khung den: %s, chup lai lan %d" % (path, n + 1))
        time.sleep(1)
    raise SystemExit("DUNG: van den sau %d lan. Dua Studio len tren cung roi chay lai." % tries)

frames = Path("preview" if PREVIEW else "frames")
shutil.rmtree(frames, ignore_errors=True)
frames.mkdir()

s = Studio()
try:
    s.luau(BUILD)
    s.luau(TOWN)
    shoot(s, 0, "warmup.jpg")
    if PREVIEW:
        for i in range(len(shots)):
            a, b = shot_range(i)
            shoot(s, (a + b) / 2, frames / ("canh%d.jpg" % (i + 1)))
    else:
        total = math.ceil(FPS * SECONDS)
        start = time.time()
        for i in range(total):
            shoot(s, i / FPS, frames / ("f%04d.jpg" % i))
            if (i + 1) % 15 == 0:
                print("Khung %d/%d, %.2f giay/khung" % (i + 1, total, (time.time() - start) / (i + 1)))
finally:
    s.close()

if PREVIEW:
    print("XONG: xem thu muc preview")
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", "frames/f%04d.jpg",
        "-vf", "crop=trunc(ih*9/16):ih,scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "clip.mp4"], check=True)
    print("XONG: clip.mp4")
