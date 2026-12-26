import json, math, shutil, subprocess, sys, time
from pathlib import Path
from studio import Studio
from cast2 import BUILD
from town import TOWN

FPS = 30
PREVIEW = "test" in sys.argv
SECONDS = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
    "format=duration", "-of", "csv=p=0", "audio/voice.wav"]).decode().strip())
scene = json.loads(Path("scene30.json").read_text(encoding="utf-8-sig"))
shots = scene["shots"]
HOME = {"hero": [10, 0, 0], "friend": [6.8, 5, 0]}

SETUP = """
local L = game:GetService("Lighting")
if L:GetAttribute("DayClock") == nil then
    L:SetAttribute("DayClock", L.ClockTime) L:SetAttribute("DayBright", L.Brightness)
    L:SetAttribute("DayOut", L.OutdoorAmbient) L:SetAttribute("DayAmb", L.Ambient)
end
if L:GetAttribute("DayExpo") == nil then L:SetAttribute("DayExpo", L.ExposureCompensation) end
local f = Instance.new("Folder") f.Name = "Window" f.Parent = workspace.ITT_Cast
local cam = CFrame.lookAt(Vector3.new(%s), Vector3.new(%s))
local function bar(w, h, x, y)
    local p = Instance.new("Part") p.Anchored = true p.CanCollide = false
    p.Size = Vector3.new(w, h, 0.05) p.CFrame = cam * CFrame.new(x, y, -2)
    p.Color = Color3.fromRGB(70, 45, 30) p.Material = Enum.Material.Wood p.Parent = f
end
bar(0.16, 3, 0.69, 0) bar(0.16, 3, -0.69, 0)
bar(1.55, 0.16, 0, 1.3) bar(1.55, 0.3, 0, -1.2) bar(1.55, 0.05, 0, 0.7)
local lamp = Instance.new("Part") lamp.Name = "Lamp" lamp.Anchored = true lamp.CanCollide = false
lamp.Transparency = 1 lamp.Position = Vector3.new(9, 9, 2) lamp.Parent = workspace.ITT_Cast
local light = Instance.new("PointLight") light.Range = 14 light.Brightness = 0.8 light.Parent = lamp
local cc = L:FindFirstChild("ITT_CC") or Instance.new("ColorCorrectionEffect")
cc.Name = "ITT_CC" cc.Parent = L
cc.Brightness = -0.04 cc.Contrast = 0.1 cc.Saturation = -0.25
cc.TintColor = Color3.fromRGB(185, 200, 245)
cc.Brightness = 0 cc.Saturation = -0.1
for _, p in ipairs(workspace:GetDescendants()) do
    if p:IsA("SpawnLocation") then
        p.Transparency = 1
        for _, d in ipairs(p:GetChildren()) do if d:IsA("Decal") then d.Transparency = 1 end end
    end
end
pcall(function() game:GetService("Selection"):Set({}) end)
local info = {"expo=" .. L:GetAttribute("DayExpo")}
for _, e in ipairs(L:GetChildren()) do
    if e:IsA("PostEffect") then table.insert(info, e.Name .. ":" .. e.ClassName .. "=" .. tostring(e.Enabled)) end
end
return "anh sang: " .. table.concat(info, ", ")  -- FIX38
"""

FRAME = """
local L = game:GetService("Lighting")
local mode = "%s"
if mode == "night" then
    L.ClockTime = 0 L.Brightness = 0.5 L.ExposureCompensation = -0.3
    L.OutdoorAmbient = Color3.fromRGB(70, 80, 125) L.Ambient = Color3.fromRGB(55, 62, 100)
else
    L.ClockTime = mode == "morning" and 8 or L:GetAttribute("DayClock")
    L.Brightness = L:GetAttribute("DayBright") L.ExposureCompensation = L:GetAttribute("DayExpo") or 0
    L.OutdoorAmbient = L:GetAttribute("DayOut") L.Ambient = L:GetAttribute("DayAmb")
end
workspace.ITT_Cast.Lamp.PointLight.Enabled = mode == "night"
L.ITT_CC.Enabled = mode == "night"
L.ITT_Day.Enabled = mode ~= "night"
local night = mode == "night"
local town = workspace.ITT_Town
if town:GetAttribute("Night") ~= night then
    town:SetAttribute("Night", night)
    for _, p in ipairs(town:GetDescendants()) do
        if p.Name == "Glass" then
            local lit = night and p:GetAttribute("Lit")
            p.Material = lit and Enum.Material.Neon or Enum.Material.Glass
            p.Color = lit and Color3.fromRGB(255, 190, 90) or Color3.fromRGB(90, 140, 180)
        elseif p.Name == "Bulb" then
            p.Material = night and Enum.Material.Neon or Enum.Material.Glass
            p.PointLight.Enabled = night
        end
    end
    local air = L:FindFirstChild("ITT_Air")
    air.Color = night and Color3.fromRGB(60, 75, 135) or Color3.fromRGB(190, 215, 240)
    air.Decay = night and Color3.fromRGB(30, 35, 75) or Color3.fromRGB(120, 150, 200)
end
for _, p in ipairs(workspace.ITT_Cast.Window:GetChildren()) do p.Transparency = %d end
--EX
local function place(name, x, z, yaw, wave, tilt, mood)
    local m = workspace.ITT_Cast[name]
    local root = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(yaw), 0)
    local e = EX[name]
    local sink = 0.04 + 0.55 * (math.abs(math.sin(math.rad(tilt + e[3]))) + math.abs(math.sin(math.rad(e[1]))))  -- FIX37
    local neck = root * CFrame.new(0, 4.1 + e[4] - sink, 0) * CFrame.Angles(math.rad(e[1]), math.rad(e[2]), math.rad(tilt + e[3]))
    for _, p in ipairs(m:GetChildren()) do
        local rel, top = p:GetAttribute("Rel"), p:GetAttribute("Neck")
        if rel then p.CFrame = root * rel elseif top then p.CFrame = neck * top end
    end
    m.Head.Face.Texture = m.Head:GetAttribute(mood)
    for _, s in ipairs({1, -1}) do
        local side = s == 1 and "R" or "L"
        local a = s == 1 and wave or 0
        local k = math.clamp((a - 30) / 100, 0, 1)
        local up = math.max(6, math.min(a * 0.62, 95))
        local low = math.max(10, a)
        local shoulder = root * CFrame.new(s * 1.5, 3.5, 0) * CFrame.Angles(0, 0, math.rad(s * up))
        local elbow = shoulder * CFrame.new(s * 0.5, -0.5, 0)
        m["Arm" .. side .. "U"].CFrame = shoulder
        m["Arm" .. side .. "J"].CFrame = elbow * CFrame.Angles(0, math.rad(90), 0)
        m["Arm" .. side .. "L"].CFrame = elbow * CFrame.Angles(0, 0, math.rad(s * (low - up))) * CFrame.new(-s * 0.5, -0.5, 0)
        for i = 1, 6 do
            m["Arm" .. side .. "F" .. i].CFrame = elbow * CFrame.Angles(0, 0, math.rad(s * (low - up) * (i - 1) / 5))
                * CFrame.new(-s * 0.5, 0, 0)
        end
    end
end
place("Hero", %.3f, %.3f, %.2f, %.2f, 0, "%s")
place("Friend", %.3f, %.3f, %.2f, %.2f, %.2f, "%s")
local lamp = workspace.ITT_Cast.Lamp
lamp.Position = workspace.ITT_Cast.Friend.Head.Position + Vector3.new(2, 1.5, -4)
lamp.PointLight.Range = 9 lamp.PointLight.Brightness = 0.35
lamp.PointLight.Color = Color3.fromRGB(255, 220, 180)
return "ok"
"""

def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def mix(a, b, u):
    return [p + (q - p) * u for p, q in zip(a, b)]

def arm_angle(who, t):
    best = 0.0
    for w in scene["waves"]:
        if w["who"] != who or t < w["start"]:
            continue
        u = t - w["start"]
        a = 150 * smooth(u / 0.6) if u < 0.6 else 150 + 18 * math.sin(4 * math.pi * (u - 0.6))
        best = max(best, a * (1 - smooth((t - w["end"]) / 0.4)))
    return best

def shot_range(i):
    end = shots[i + 1]["start"] if i + 1 < len(shots) else SECONDS
    return shots[i]["start"], end

MOODS = [("happy", "happy"), ("happy", "happy"), ("scared", "happy"),
    ("scared", "happy"), ("scared", "creepy"), ("scared", "happy"),
    ("scared", "neutral"), ("scared", "creepy"), ("scared", "creepy")]

# FIX33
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
    hop = -0.12 * math.sin(math.pi * dt / 0.3) if at > start and dt < 0.3 else 0.0
    return mood, [pitch * k, yaw * k, roll * k, hop]

# FIX34: (bat dau theo phan tram canh, kieu may, nhan vat)
CUTS = [
    [(0, "base", ""), (.4, "face", "hero")],
    [(0, "base", ""), (.3, "face", "friend"), (.7, "side", "hero")],
    [(0, "base", ""), (.4, "face", "hero"), (.6, "low", "friend")],
    [(0, "base", ""), (.45, "face", "friend")],
    [(0, "base", ""), (.35, "side", "friend"), (.7, "face", "friend")],
    [(0, "base", ""), (.5, "face", "hero")],
    [(0, "base", ""), (.35, "high", "friend"), (.65, "face", "friend")],
    [(0, "base", ""), (.5, "low", "friend")],
    [(0, "base", ""), (.3, "face", "friend"), (.65, "low", "friend")],
]
# kieu: (khoang cach, goc lech, do cao may, do cao diem nhin)
ANGLES = {"face": (3.5, 0, 4.7, 4.3), "side": (4.2, 35, 4.9, 4.2),
          "low": (4.4, -15, 2.4, 4.3), "high": (4.2, 15, 7.2, 4.0)}

def camera(i, t, start, end, base, who):
    cuts = CUTS[i]
    n = max(k for k, c in enumerate(cuts) if t >= start + c[0] * (end - start))
    a = start + cuts[n][0] * (end - start)
    b = start + cuts[n + 1][0] * (end - start) if n + 1 < len(cuts) else end
    kind, name = cuts[n][1], cuts[n][2]
    if kind == "base":
        return base
    dist, off, high, aim = ANGLES[kind]
    x, z, yaw = who[name]
    dist *= 1 - 0.12 * smooth((t - a) / (b - a))
    r = math.radians(yaw + off)
    return [x - math.sin(r) * dist, high, z - math.cos(r) * dist], [x, aim, z]

def state(t):
    i = max(k for k, sh in enumerate(shots) if sh["start"] <= t)
    sh = shots[i]
    start, end = shot_range(i)
    u = smooth((t - start) / (end - start))
    hero = sh.get("hero", HOME["hero"])
    friend = sh.get("friend", HOME["friend"])
    friend = mix(friend, sh.get("friend_to", friend), u)
    tilt = sh.get("tilt", 0) * smooth((t - start) / 0.8)
    hm, he = act(TIMELINE[i][0], t, start, end)
    fm, fe = act(TIMELINE[i][1], t, start, end)
    code = FRAME % (sh.get("time", "day"), 0 if sh.get("window") else 1,
        *hero, arm_angle("Hero", t), hm, *friend, arm_angle("Friend", t), tilt, fm)
    code = code.replace("--EX", "local EX = {Hero = {%.2f, %.2f, %.2f, %.3f}, Friend = {%.2f, %.2f, %.2f, %.3f}}" % (*he, *fe))
    base = (mix(sh["from"][0], sh["to"][0], u), mix(sh["from"][1], sh["to"][1], u))
    pos, look = camera(i, t, start, end, base, {"hero": hero, "friend": friend})
    return code, pos, look

def is_black(path):
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "crop=trunc(ih*9/16):ih,signalstats,metadata=print", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace", check=True)
    v = dict(re.findall(r"signalstats\.(YLOW|YHIGH)=([\d.]+)", r.stderr))
    return float(v["YHIGH"]) - float(v["YLOW"]) <= 6

def shoot(s, t, path, tries=10):
    code, pos, look = state(t)
    s.luau(code)
    for n in range(tries):
        s.capture(pos, look, str(path))
        if not is_black(path):
            return
        print("Khung den: %s, chup lai lan %d" % (path, n + 1))
        time.sleep(1)
    raise SystemExit("DUNG: van den sau %d lan." % tries)

frames = Path("preview" if PREVIEW else "frames")
FIX = "fix" in sys.argv
if FIX:
    BAD = [i for i in range(math.ceil(FPS * SECONDS)) if is_black(frames / ("f%04d.jpg" % i))]
    print("So khung hong:", len(BAD), BAD[:1], BAD[-1:])
else:
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir()
win = next(sh for sh in shots if sh.get("window"))["from"]

s = Studio()
try:
    print(s.luau(BUILD)[0]["text"])
    s.luau(TOWN)
    print(s.luau(SETUP % (",".join(map(str, win[0])), ",".join(map(str, win[1]))))[0]["text"])
    s.luau(state(0)[0])
    for mood in ("happy", "neutral", "scared", "sad", "angry", "creepy"):
        s.luau('for _, m in ipairs({"Hero", "Friend"}) do local h = workspace.ITT_Cast[m].Head '
               'h.Face.Texture = h:GetAttribute("%s") end return "ok"' % mood)
        for _ in range(2):
            s.capture([10, 4.8, -5], [10, 4.5, 0], str(frames / ("mat_%s.jpg" % mood)))
            time.sleep(1.5)
    if PREVIEW:
        mids = []
        for i in range(len(shots)):
            start, end = shot_range(i)
            edges = [c[0] for c in CUTS[i]] + [1]
            mids += [start + (p + q) / 2 * (end - start) for p, q in zip(edges, edges[1:])]
        for n, t in enumerate(mids):
            shoot(s, t, frames / ("t%02d.jpg" % n))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "preview/t%02d.jpg",
            "-vf", "crop=trunc(ih*9/16):ih,scale=180:320,tile=8x3", "-frames:v", "1", "preview/tam.jpg"], check=True)
    else:
        total = math.ceil(FPS * SECONDS)
        start = time.time()
        for i in (BAD if FIX else range(total)):
            shoot(s, i / FPS, frames / ("f%04d.jpg" % i))
            if (i + 1) % 30 == 0:
                print("Khung %d/%d, %.2f giay/khung" % (i + 1, total, (time.time() - start) / (i + 1)))
    s.luau(state(0)[0])
finally:
    s.close()

if not PREVIEW:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", "frames/f%04d.jpg",
        "-vf", "crop=trunc(ih*9/16):ih,scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "clip.mp4"], check=True)
print("XONG")
