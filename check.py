
import shutil, subprocess, sys, time
from pathlib import Path
from studio import Studio
from timeline import SHOTS, frame
from shot import setup, apply

times = [float(x) for x in sys.argv[1:]]
out = Path("preview") / "at"
shutil.rmtree(out, ignore_errors=True)
out.mkdir(parents=True)
s = Studio()
try:
    setup(s)
    apply(s, frame(times[0]))
    s.capture(*frame(times[0])["cam"], str(out / "warm.jpg"))
    time.sleep(3)
    for n, t in enumerate(times):
        f = frame(t)
        apply(s, f)
        s.capture(*f["cam"], str(out / ("a%02d.jpg" % n)))
    apply(s, frame(0))
finally:
    s.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "preview/at/a%02d.jpg",
    "-vf", "crop=trunc(ih*9/16):ih,scale=360:640,tile=3x2", "-frames:v", "1", "preview/at.jpg"], check=True)
