
import math, shutil, subprocess, sys, time
from pathlib import Path
from project import select_cli
project = select_cli()
from studio import Studio
from rig import BUILD
from town import TOWN
from timeline import SHOTS, frame
from shot import SETUP, apply, is_black

FPS = 30

class Batch:
    def __init__(self):
        self.code = []
    def luau(self, c):
        self.code.append("do local function f()\n" + c + "\nend f() end")

def state(s, t):
    f, b = frame(t), Batch()
    apply(b, f)
    s.luau("\n".join(b.code) + '\nreturn "ok"')
    return f

seconds = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
    "format=duration", "-of", "csv=p=0", str(project.voice)]).decode().strip())
out = project.frames
RESUME = "resume" in sys.argv
if not RESUME:
    shutil.rmtree(out, ignore_errors=True)
out.mkdir(exist_ok=True)
win = next(x for x in SHOTS if x.get("window"))["cam"]
s = Studio()
try:
    s.luau(BUILD)
    s.luau(TOWN)
    s.luau(SETUP % tuple(",".join(map(str, p)) for p in win))
    state(s, 0)
    for mood in ("happy", "neutral", "scared", "sad", "angry", "creepy"):
        s.luau('for _, m in ipairs(workspace.ITT_Rig:GetChildren()) do '
               'm.Head.Face.Texture = m.Head:GetAttribute("%s") end return "ok"' % mood)
        s.capture([10, 4.8, -5], [10, 4.5, 0], str(project.warm))
        time.sleep(1.5)
    total, begin = math.ceil(FPS * seconds), time.time()
    for i in range(total):
        if RESUME and (out / ("f%04d.jpg" % i)).exists():
            continue
        f = state(s, i / FPS)
        path = out / ("f%04d.jpg" % i)
        for _ in range(10):
            try:
                s.capture(*f["cam"], str(path))
                if not is_black(path):
                    break
            except RuntimeError as e:
                print("Chup loi khung %d, thu lai: %s" % (i, str(e)[:100]), flush=True)
            time.sleep(1)
        else:
            raise SystemExit("DUNG: chup hong khung " + str(i))
        if (i + 1) % 30 == 0:
            print("Khung %d/%d, %.2f giay/khung" % (i + 1, total, (time.time() - begin) / (i + 1)), flush=True)
    state(s, 0)
finally:
    s.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(out / "f%04d.jpg"),
    "-vf", "crop=trunc(ih*9/16):ih,scale=1080:1920:flags=lanczos",
    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(project.clip)], check=True)
