
import shutil, subprocess, time
from pathlib import Path
from studio import Studio
from timeline import SHOTS, MOVES, frame
from shot import setup, apply

out = Path("preview") / "walk"
shutil.rmtree(out, ignore_errors=True)
out.mkdir(parents=True)
times = [m["t"] + m["dur"] * (i + 0.5) / 8 for m in MOVES for i in range(8)]
s = Studio()
try:
    setup(s)
    apply(s, frame(times[0]))
    s.capture(*frame(times[0])["cam"], str(out / "warm.jpg"))
    time.sleep(3)
    for n, t in enumerate(times):
        f = frame(t)
        apply(s, f)
        s.capture(*f["cam"], str(out / ("w%02d.jpg" % n)))
        print("Chup %d/%d" % (n + 1, len(times)), flush=True)
    apply(s, frame(0))
finally:
    s.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "preview/walk/w%02d.jpg",
    "-vf", "crop=trunc(ih*9/16):ih,scale=216:384,tile=8x2", "-frames:v", "1", "preview/walk.jpg"], check=True)
