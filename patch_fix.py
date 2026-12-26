import re
from pathlib import Path

p = Path("render30.py")
t = p.read_text(encoding="utf-8-sig")
if "FIX =" not in t:
    new = r'''def is_black(path):
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "crop=trunc(ih*9/16):ih,signalstats,metadata=print", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace", check=True)
    v = dict(re.findall(r"signalstats\.(YLOW|YHIGH)=([\d.]+)", r.stderr))
    return float(v["YHIGH"]) - float(v["YLOW"]) <= 6
'''
    t = re.sub(r"def is_black\(path\):.*?(?=\ndef shoot)", lambda m: new, t, flags=re.S)
    t = t.replace('shutil.rmtree(frames, ignore_errors=True)\nframes.mkdir()',
        '''FIX = "fix" in sys.argv
if FIX:
    BAD = [i for i in range(math.ceil(FPS * SECONDS)) if is_black(frames / ("f%04d.jpg" % i))]
    print("So khung hong:", len(BAD), BAD[:1], BAD[-1:])
else:
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir()''')
    t = t.replace("for i in range(total):", "for i in (BAD if FIX else range(total)):")
    p.write_text(t, encoding="utf-8")

p = Path("subtitles.py")
t = p.read_text(encoding="utf-8-sig")
if "loudnorm" not in t:
    t = t.replace('"-c:a", "aac",', '"-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",')
    p.write_text(t, encoding="utf-8")
print("DA SUA")
