import json, math, shutil, subprocess, sys, time
from pathlib import Path
from studio import Studio
from cast import BUILD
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
for name, x in pairs({Hero = Vector3.new(10, 0, 0), Friend = Vector3.new(6.8, 0, 5)}) do
    for _, p in ipairs(workspace.ITT_Cast[name]:GetChildren()) do
        p:SetAttribute("Rel", CFrame.new(x):ToObjectSpace(p.CFrame))
    end
end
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
cc.TintColor = Color3.fromRGB(150, 170, 235)
return "ok"
"""

FRAME = """
local L = game:GetService("Lighting")
local mode = "%s"
if mode == "night" then
    L.ClockTime = 0 L.Brightness = 0.6
    L.OutdoorAmbient = Color3.fromRGB(50, 60, 100) L.Ambient = Color3.fromRGB(28, 32, 58)
else
    L.ClockTime = mode == "morning" and 8 or L:GetAttribute("DayClock")
    L.Brightness = L:GetAttribute("DayBright")
    L.OutdoorAmbient = L:GetAttribute("DayOut") L.Ambient = L:GetAttribute("DayAmb")
end
workspace.ITT_Cast.Lamp.PointLight.Enabled = mode == "night"
L.ITT_CC.Enabled = mode == "night"
for _, p in ipairs(workspace.ITT_Cast.Window:GetChildren()) do p.Transparency = %d end
local function place(name, x, z, yaw, arm, tilt)
    local root = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(yaw), 0)
    local neck = CFrame.new(0, 4.1, 0)
    for _, p in ipairs(workspace.ITT_Cast[name]:GetChildren()) do
        local rel = p:GetAttribute("Rel")
        if p.Name == "ArmR" then
            p.Size = Vector3.new(1, 2, 1.04)
            local k = math.clamp((arm - 30) / 100, 0, 1)
            rel = CFrame.new(1.5 - 0.3 * k * k * (3 - 2 * k), 3.5, 0)
                * CFrame.Angles(0, 0, math.rad(arm)) * CFrame.new(0, -0.5, 0)
        elseif p.Name == "Head" or p.Name == "Eye" or p.Name == "Mouth" or p.Name == "Hair" then
            rel = neck * CFrame.Angles(0, 0, math.rad(tilt)) * neck:Inverse() * rel
        end
        p.CFrame = root * rel
    end
end
place("Hero", %.3f, %.3f, %.2f, %.2f, 0)
place("Friend", %.3f, %.3f, %.2f, %.2f, %.2f)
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

def state(t):
    i = max(k for k, sh in enumerate(shots) if sh["start"] <= t)
    sh = shots[i]
    start, end = shot_range(i)
    u = smooth((t - start) / (end - start))
    hero = sh.get("hero", HOME["hero"])
    friend = sh.get("friend", HOME["friend"])
    friend = mix(friend, sh.get("friend_to", friend), u)
    tilt = sh.get("tilt", 0) * smooth((t - start) / 0.8)
    code = FRAME % (sh.get("time", "day"), 0 if sh.get("window") else 1,
        *hero, arm_angle("Hero", t), *friend, arm_angle("Friend", t), tilt)
    return code, mix(sh["from"][0], sh["to"][0], u), mix(sh["from"][1], sh["to"][1], u)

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
    s.luau(BUILD)
    s.luau(TOWN)
    s.luau(SETUP % (",".join(map(str, win[0])), ",".join(map(str, win[1]))))
    shoot(s, 0, "warmup.jpg")
    if PREVIEW:
        for i in range(len(shots)):
            a, b = shot_range(i)
            shoot(s, (a + b) / 2, frames / ("canh%d.jpg" % (i + 1)))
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
