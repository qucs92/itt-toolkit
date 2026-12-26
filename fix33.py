# fix33: khop vai, khuyu tay, bieu cam thay doi + cu dong dau, anh ghep de kiem tra
from pathlib import Path
import os, shutil

os.chdir(Path(__file__).parent)
files = {n: Path(n).read_text(encoding="utf-8-sig") for n in ("cast2.py", "render31.py")}
if "FIX33" in files["render31.py"]:
    raise SystemExit("DA VA ROI, khong can chay lai.")

def swap(name, old, new):
    if files[name].count(old) != 1:
        raise SystemExit("KHONG KHOP trong %s: %s" % (name, old))
    files[name] = files[name].replace(old, new)

C, R = "cast2.py", "render31.py"
# 6 lat mong bit khe khuyu tay, an khoi tru cu
swap(C, 'part(m, "Arm" .. side .. "L", V(1, 1, 1), skin)', '''part(m, "Arm" .. side .. "L", V(1, 1, 1), skin)
        m["Arm" .. side .. "J"].Transparency = 1
        for i = 1, 6 do part(m, "Arm" .. side .. "F" .. i, V(0.99, 0.35, 0.98), shirt) end''')

# vai cao bang than, khuyu gap quanh mep trong
swap(R, "root * CFrame.new(s * (1.5 - 0.3 * k), 3.5, 0)", "root * CFrame.new(s * 1.5, 3.5, 0)")
swap(R, 'm["Arm" .. side .. "U"].CFrame = shoulder * CFrame.new(0, -0.5, 0)',
        'm["Arm" .. side .. "U"].CFrame = shoulder')
swap(R, 'local elbow = shoulder * CFrame.new(0, -1, 0)', 'local elbow = shoulder * CFrame.new(s * 0.5, -0.5, 0)')
swap(R, 'm["Arm" .. side .. "L"].CFrame = elbow * CFrame.Angles(0, 0, math.rad(s * (low - up))) * CFrame.new(0, -0.5, 0)',
        '''m["Arm" .. side .. "L"].CFrame = elbow * CFrame.Angles(0, 0, math.rad(s * (low - up))) * CFrame.new(-s * 0.5, -0.5, 0)
        for i = 1, 6 do
            m["Arm" .. side .. "F" .. i].CFrame = elbow * CFrame.Angles(0, 0, math.rad(s * (low - up) * (i - 1) / 5))
                * CFrame.new(-s * 0.5, 0, 0)
        end''')

# cu dong dau
swap(R, "local function place(", "--EX\nlocal function place(")
swap(R, "local neck = root * CFrame.new(0, 4.1, 0) * CFrame.Angles(0, 0, math.rad(tilt))",
        "local e = EX[name]\n    local neck = root * CFrame.new(0, 4.1 + e[4], 0) * CFrame.Angles(math.rad(e[1]), math.rad(e[2]), math.rad(tilt + e[3]))")
swap(R, "lamp.Position = (workspace.ITT_Cast.Friend.Head.CFrame * CFrame.new(2, 1.5, -4)).Position",
        "lamp.Position = workspace.ITT_Cast.Friend.Head.Position + Vector3.new(2, 1.5, -4)")

# lich bieu cam: (phan tram canh, mat)
swap(R, "def state(t):", '''# FIX33
TIMELINE = [
    ([(0, "neutral"), (.4, "happy")], [(0, "happy")]),
    ([(0, "happy"), (.7, "neutral")], [(0, "neutral"), (.3, "happy")]),
    ([(0, "neutral"), (.4, "scared")], [(0, "happy"), (.6, "creepy")]),
    ([(0, "scared")], [(0, "neutral"), (.45, "happy")]),
    ([(0, "scared")], [(0, "neutral"), (.35, "happy"), (.7, "creepy")]),
    ([(0, "scared"), (.5, "sad")], [(0, "happy")]),
    ([(0, "scared")], [(0, "sad"), (.35, "neutral"), (.65, "happy")]),
    ([(0, "neutral"), (.5, "scared")], [(0, "neutral"), (.5, "creepy")]),
    ([(0, "scared")], [(0, "neutral"), (.3, "angry"), (.65, "creepy")]),
]

def act(keys, t, start, end):
    at, mood = start, keys[0][1]
    for frac, name in keys:
        if t >= start + frac * (end - start):
            at, mood = start + frac * (end - start), name
    dt = t - at
    k = smooth(dt / 0.25)
    wave = lambda hz: math.sin(2 * math.pi * hz * t)
    pitch, yaw, roll = {
        "happy": (4, 0, 6 * wave(1.2)),
        "neutral": (0, 7 * wave(0.4), 0),
        "scared": (9, 0, 3 * wave(8)),
        "sad": (-15, 0, 7),
        "angry": (-9, 6 * wave(3), 0),
        "creepy": (-6, 0, 15),
    }[mood]
    hop = 0.22 * math.sin(math.pi * dt / 0.3) if at > start and dt < 0.3 else 0.0
    return mood, [pitch * k, yaw * k, roll * k, hop]

def state(t):''')
swap(R, 'arm_angle("Hero", t), MOODS[i][0]', 'arm_angle("Hero", t), hm')
swap(R, 'arm_angle("Friend", t), tilt, MOODS[i][1])', '''arm_angle("Friend", t), tilt, fm)
    code = code.replace("--EX", "local EX = {Hero = {%.2f, %.2f, %.2f, %.3f}, Friend = {%.2f, %.2f, %.2f, %.3f}}" % (*he, *fe))''')
swap(R, "    code = FRAME % (", '''    hm, he = act(TIMELINE[i][0], t, start, end)
    fm, fe = act(TIMELINE[i][1], t, start, end)
    code = FRAME % (''')

# che do test: 1 anh ghep duy nhat (cot = canh, hang = dau/giua/cuoi)
swap(R, '''        for i in range(len(shots)):
            a, b = shot_range(i)
            shoot(s, (a + b) / 2, frames / ("canh%d.jpg" % (i + 1)))
''', '''        for r, u in enumerate((0.2, 0.55, 0.9)):
            for i in range(len(shots)):
                a, b = shot_range(i)
                shoot(s, a + (b - a) * u, frames / ("t%02d.jpg" % (r * len(shots) + i)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "preview/t%02d.jpg",
            "-vf", "crop=trunc(ih*9/16):ih,scale=180:320,tile=9x3", "-frames:v", "1", "preview/tam.jpg"], check=True)
''')

for name, text in files.items():
    shutil.copy(name, name + ".bak33")
    Path(name).write_text(text, encoding="utf-8")
print("DA VA cast2.py va render31.py")
