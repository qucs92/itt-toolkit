# shot.py: dua frame(t) vao Studio, chup moi goc may 1 anh -> preview\shots.jpg
import math, shutil, subprocess, time
from pathlib import Path
from project import current, select_cli
if __name__ == "__main__":
    select_cli()
from studio import Studio
from rig import BUILD, POSE
from locations import floor_y
from props import PROPS
from location_check import SETUP as PLACE_SETUP, APPLY_MODE
from timeline import SHOTS, END, frame
import anim
import walk

SETUP = """
assert(workspace:FindFirstChild("ITT_Models"), "Khong thay workspace.ITT_Models: mo town_t11.rbxl")
local L = game:GetService("Lighting")
for _, name in ipairs({"ITT_Day", "ITT_CC", "ITT_Air"}) do
    local e = L:FindFirstChild(name) if e then e:Destroy() end
end
local old = workspace:FindFirstChild("ITT_Set") if old then old:Destroy() end
local set = Instance.new("Folder") set.Name = "ITT_Set" set.Parent = workspace
local lamp = Instance.new("Part") lamp.Name = "Lamp" lamp.Anchored = true lamp.CanCollide = false
lamp.Transparency = 1 lamp.Parent = set
local light = Instance.new("PointLight") light.Range = 9 light.Brightness = 0.35
light.Color = Color3.fromRGB(255, 220, 180) light.Parent = lamp
return "setup ok"
"""

SCENE = """
local night = "%s" == "night"
for name, d in pairs({Hero = {%.3f, %.3f, %.3f, %.3f, %.3f, %.3f, %.3f}, Friend = {%.3f, %.3f, %.3f, %.3f, %.3f, %.3f, %.3f}}) do
    local m = workspace.ITT_Rig[name]
    m.HumanoidRootPart.CFrame = CFrame.new(d[1], d[7] + 3, d[2]) * CFrame.Angles(0, math.rad(d[3]), 0)
    m.Torso.Neck.C0 = CFrame.new(0, 1, 0) * CFrame.fromEulerAnglesYXZ(math.rad(d[4]), math.rad(d[5]), math.rad(d[6]))
        * CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
end
local lamp = workspace.ITT_Set.Lamp
lamp.Position = workspace.ITT_Rig.Friend.Head.Position + Vector3.new(2, 1.5, -4)
lamp.PointLight.Enabled = night
lamp.PointLight.Color = Color3.fromRGB(215, 222, 255)
return "ok"
"""

WALK = """
local m = workspace.ITT_Rig["%s"]
local swing, kr, kl = %.3f, %.3f, %.3f
for _, s in ipairs({1, -1}) do
    local n = s == 1 and "Right" or "Left"
    local Q = CFrame.new(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0)
    local function X(a) return CFrame.Angles(math.rad(a), 0, 0) end
    m.Torso[n .. " Hip"].C0 = CFrame.new(s, -1, 0) * X(s * swing) * Q
    m[n .. " Leg"][n .. " Knee"].C0 = CFrame.new(0, -0.5, 0) * X(-(s == 1 and kr or kl))
    m.Torso[n .. " Shoulder"].C0 = CFrame.new(s, 0.5, 0)
        * CFrame.fromEulerAnglesYXZ(math.rad(-0.7 * s * swing), 0, math.rad(s * 5)) * Q
    m[n .. " Arm"][n .. " Elbow"].C0 = CFrame.new(0, -0.5, 0) * X(15)
end
return "ok"
"""

# Chinh them sau APPLY_MODE: dem bot vang, xanh hon
NIGHT_TUNE = """
local L = game:GetService("Lighting")
L.OutdoorAmbient = Color3.fromRGB(55, 72, 125)
L.Ambient = Color3.fromRGB(40, 52, 95)
L.ExposureCompensation = -0.2
L.ITT_LocNight.TintColor = Color3.fromRGB(180, 195, 240)
for _, d in ipairs(workspace.ITT_Models:GetDescendants()) do
    if d.Name == "ITT_WarmLight" and d:IsA("PointLight") then
        d.Brightness = d.Brightness * 0.65
        d.Color = Color3.fromRGB(255, 205, 140)
    end
end
return "ok"
"""

WALKERS = """
for _, w in ipairs({{"Walker1", "Friend", Color3.fromRGB(60, 160, 90), Color3.fromRGB(60, 60, 70)},
        {"Walker2", "Hero", Color3.fromRGB(140, 90, 190), Color3.fromRGB(190, 170, 130)}}) do
    local name, src, shirt, pants = table.unpack(w)
    local o = workspace.ITT_Rig[src]
    local m = o:Clone() m.Name = name
    local top, bottom = o.Torso.Color, o["Left Leg"].Color
    for _, p in ipairs(m:GetDescendants()) do
        if p:IsA("BasePart") then
            if p.Color == top then p.Color = shirt elseif p.Color == bottom then p.Color = pants end
        end
    end
    m.HumanoidRootPart.CFrame = CFrame.new(200, 3, 200)
    m.Parent = workspace.ITT_Rig
end
return "walkers ok"
"""

ANIM_JOINTS = """
local m = workspace.ITT_Rig["%s"]
local CF, rad = CFrame.new, math.rad
local function E(x, y, z) return CFrame.fromEulerAnglesYXZ(rad(x), rad(y), rad(z)) end
local R = CF(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
local function Q(s) return CF(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0) end
%s
return "ok"
"""

def _anim_data():
    """Doc anim_keys.json qua cache cua anim.py; khong co file thi tra None."""
    if not anim.DEFAULT_PATH.is_file():
        return None
    return anim._load(anim.DEFAULT_PATH)

def _anim_length(data, kind):
    info = data[kind]
    if "length" in info:
        return float(info["length"])
    return max((float(k["time"]) for k in info.get("keyframes", [])), default=0.0)

def _is_rest_arm(arm):
    """True khi tay o tu the nghi (idle + tho nhe trong timeline.py)."""
    fwd, out, elbow, twist = arm
    return (abs(fwd) <= 3.0 and -1.0 <= out <= 11.0
            and 1.0 <= elbow <= 16.0 and abs(twist) <= 3.0)

def _walk_phase_amp(walk):
    """Khoi phuc (phase, amp) tu [swing, kr, kl] cua timeline.py."""
    swing, kr, kl = walk
    sy, cx = swing / 28.0, (kr - kl) / 45.0
    amp = min(math.hypot(sy, cx), 1.0)
    ph = math.atan2(sy, cx) % (2 * math.pi)
    return ph, amp

def _anim_walk_luau(name, data, ph, amp, kr, kl, lean=0.0, drop=0.0, arms=("right", "left")):
    length = _anim_length(data, "walk")
    t_anim = (ph / (2 * math.pi)) % 1.0 * length
    pose = anim.sample("walk", t_anim, data=data)
    if not pose:
        return None
    lines = []
    if "RootJoint" in pose:
        rx, ry, rz = (a * amp for a in pose["RootJoint"])
        lines.append("m.HumanoidRootPart.RootJoint.C0 = CF(0, %.4f, 0) * E(%.4f, 0, 0) "
                     "* CF(0, 1, 0) * R * E(%.4f, %.4f, %.4f)" % (drop - 1.0, lean, rx, ry, rz))
    for s, side, knee in ((1, "Right", kr), (-1, "Left", kl)):
        hip = side + " Hip"
        if hip in pose:
            rx, ry, rz = (a * amp for a in pose[hip])
            lines.append('m.Torso["%s"].C0 = CF(%d, -1, 0) * Q(%d) * E(%.4f, %.4f, %.4f)'
                         % (hip, s, s, rx, ry, rz))
        lines.append('m["%s Leg"]["%s Knee"].C0 = CF(0, -0.5, 0) * E(%.4f, 0, 0)'
                     % (side, side, -knee))
        if side.lower() in arms:
            sh = side + " Shoulder"
            if sh in pose:
                rx, ry, rz = (a * amp for a in pose[sh])
                lines.append('m.Torso["%s"].C0 = CF(%d, 0.5, 0) * Q(%d) * E(%.4f, %.4f, %.4f)'
                             % (sh, s, s, rx, ry, rz))
            lines.append('m["%s Arm"]["%s Elbow"].C0 = CF(0, -0.5, 0) * E(15, 0, 0)'
                         % (side, side))
    return ANIM_JOINTS % (name, "\n".join(lines)) if lines else None

def _anim_idle_luau(name, key, c, t, data):
    offset = 0.0 if key == "hero" else 2.1
    pose = anim.sample("idle", t + offset, data=data)
    if not pose:
        return None
    lines = []
    standing = abs(c["thigh"]) < 1e-2 and abs(c["knee"]) < 1e-2
    if standing and "RootJoint" in pose:
        rx, ry, rz = pose["RootJoint"]
        lines.append("m.HumanoidRootPart.RootJoint.C0 = CF(0, %.4f, 0) * E(%.4f, 0, 0) "
                     "* CF(0, 1, 0) * R * E(%.4f, %.4f, %.4f)"
                     % (c["drop"] - 1.0, c["lean"], rx, ry, rz))
    for s, side in ((1, "Right"), (-1, "Left")):
        if standing:
            hip = side + " Hip"
            if hip in pose:
                rx, ry, rz = pose[hip]
                lines.append('m.Torso["%s"].C0 = CF(%d, -1, 0) * Q(%d) * E(%.4f, %.4f, %.4f)'
                             % (hip, s, s, rx, ry, rz))
        if _is_rest_arm(c[side.lower()]):
            sh = side + " Shoulder"
            if sh in pose:
                rx, ry, rz = pose[sh]
                lines.append('m.Torso["%s"].C0 = CF(%d, 0.5, 0) * Q(%d) * E(%.4f, %.4f, %.4f)'
                             % (sh, s, s, rx, ry, rz))
    return ANIM_JOINTS % (name, "\n".join(lines)) if lines else None

def _apply_actor_anim(s, name, key, c, t, data):
    """Ap dung keyframe walk/idle khi co anim_keys.json; khong co thi giu cach cu."""
    if c.get("walk"):
        s.luau(walk.luau(name, c["walk"], c["lean"], c["drop"],
                         _is_rest_arm(c["right"]), _is_rest_arm(c["left"])))
    elif data and "idle" in data:
        code = _anim_idle_luau(name, key, c, t, data)
        if code is not None:
            s.luau(code)

def walkers(s, f):
    """Nguoi di duong: (x, z luc dau, toc do stud/giay theo +Z)."""
    data = _anim_data()
    for name, x, z0, v in (("Walker1", 463, -52, 1.3), ("Walker2", 469, -34, -1.0)):
        z = (z0 + v * f["t"] + 60) % 120 - 60  # di het pho thi quay vong
        if not f["walkers"]:
            x, z = 200, 200
        s.luau(walk.luau(name, [abs(v) * f["t"], None], 0, 0, True, True))
        s.luau("workspace.ITT_Rig.%s.HumanoidRootPart.CFrame = CFrame.new(%.3f, %.3f, %.3f) "
               "* CFrame.Angles(0, math.rad(%d), 0) return \"ok\""
               % (name, x, floor_y(x, z) + 3, z, 180 if v > 0 else 0))

# An tam cot mong dung chan giua may va nhan vat (chi canh may troi, giu nguyen ca canh)
HIDE = """
local CS = game:GetService("CollectionService")
local key = "%s"
if workspace.ITT_Set:GetAttribute("HideKey") ~= key then
    workspace.ITT_Set:SetAttribute("HideKey", key)
    for _, p in ipairs(CS:GetTagged("ITT_Hidden")) do
        p.Transparency = p:GetAttribute("ITT_Old")
        CS:RemoveTag(p, "ITT_Hidden")
    end
    local cams, targets, names = {%s}, {%s}, {}
    local function hits(p, a, b)
        local o = p.CFrame:PointToObjectSpace(a)
        local d = p.CFrame:PointToObjectSpace(b) - o
        local lo, hi = 0, 0.95
        for _, k in ipairs({"X", "Y", "Z"}) do
            local h = p.Size[k] / 2 + 0.9
            if math.abs(d[k]) < 1e-6 then
                if math.abs(o[k]) > h then return false end
            else
                local t1, t2 = (-h - o[k]) / d[k], (h - o[k]) / d[k]
                lo, hi = math.max(lo, math.min(t1, t2)), math.min(hi, math.max(t1, t2))
                if lo > hi then return false end
            end
        end
        return true
    end
    for _, p in ipairs(workspace.ITT_Models:GetDescendants()) do
        if p:IsA("BasePart") and p.Transparency < 1 then
            local s, cf = p.Size, p.CFrame
            local dims = {s.X, s.Y, s.Z}
            table.sort(dims)
            local axis = s.X == dims[3] and cf.RightVector or s.Y == dims[3] and cf.UpVector or cf.LookVector
            if dims[2] <= 1.8 and dims[3] >= 4 and math.abs(axis.Y) > 0.9 then
                local found = false
                for i, a in ipairs(cams) do
                    found = found or hits(p, a, targets[i])
                end
                if found then
                    p:SetAttribute("ITT_Old", p.Transparency)
                    CS:AddTag(p, "ITT_Hidden")
                    p.Transparency = 1
                    table.insert(names, p.Name)
                end
            end
        end
    end
    print("ITT_HIDE " .. key .. ": " .. #names .. " " .. table.concat(names, ", "))
end
return "ok"
"""

def porch_view(shot):
    return bool(shot.get("glide")) and shot["cam"][1][2] < 0 and shot["friend"][0] < 457

def sight(shot):
    """Cac cap (diem may, diem tren nguoi) cua mot canh."""
    cams = [[a + (b - a) * i / 4 for a, b in zip(shot["cam"][0], shot["to"][0])] for i in range(5)]
    targets = []
    for who in ("hero", "friend"):
        x, z = shot[who][:2]
        targets += [[x, floor_y(x, z) + h, z] for h in (2, 3.5, 4.8)]
    return [(a, b) for a in cams for b in targets]

def hide(s, f):
    shot = SHOTS[f["shot"]]
    key, pairs = str(f["shot"]), []
    if porch_view(shot):  # moi canh hien an cung mot bo cot, khong luc co luc khong
        key = "porch"
        for other in filter(porch_view, SHOTS):
            pairs += sight(other)
            x, z = other["friend"][:2]  # cot dung sat nguoi: bo luon de khong xuyen
            for dx, dz in ((0, 0), (1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3)):
                pairs.append(([x + dx, floor_y(x, z) + 5, z + dz], [x + dx, floor_y(x, z) + 1, z + dz]))
        pairs = list({str(p): p for p in pairs}.values())
    elif shot.get("glide"):
        pairs = sight(shot)
    vec = lambda points: ", ".join("Vector3.new(%.3f, %.3f, %.3f)" % tuple(p) for p in points)
    s.luau(HIDE % (key, vec([a for a, _ in pairs]), vec([b for _, b in pairs])))

def setup(s):
    """Dung nhan vat va anh sang tren dia diem co san."""
    print(s.luau(BUILD)[0]["text"])
    s.luau(PLACE_SETUP)
    print(s.luau(SETUP)[0]["text"])
    s.luau(WALKERS)

def apply(s, f):
    data = _anim_data()
    s.luau(APPLY_MODE % ("night" if f["light"] == "night" else "day"))
    if f["light"] == "night":
        s.luau(NIGHT_TUNE)
    for key, name in (("hero", "Hero"), ("friend", "Friend")):
        c = f[key]
        s.luau(POSE % (name, c["lean"], c["drop"], c["thigh"], c["knee"], *c["head"][:2],
                       *c["right"], *c["left"], c["face"]))
        _apply_actor_anim(s, name, key, c, f["t"], data)
    if "vali" in f["props"] and _is_rest_arm(f["hero"]["left"]):
        s.luau(walk.hold("Hero"))
    if "double" in f:
        c = f["double"]
        s.luau(POSE % ("Double", c["lean"], c["drop"], c["thigh"], c["knee"], *c["head"][:2],
                       *c["right"], *c["left"], c["face"]))
        _apply_actor_anim(s, "Double", "double", c, f["t"], data)
        x, z, yaw = c["at"]
        s.luau("workspace.ITT_Rig.Double.HumanoidRootPart.CFrame = "
               "CFrame.new(%.3f, %.3f, %.3f) * CFrame.Angles(0, math.rad(%.3f), 0) return \"ok\""
               % (x, c["y"] + 3, z, yaw))
    s.luau(SCENE % (f["light"], *f["hero"]["at"], *f["hero"]["head"], f["hero"]["y"],
                    *f["friend"]["at"], *f["friend"]["head"], f["friend"]["y"]))
    s.luau(PROPS % (f["props"], f["age"]))
    walkers(s, f)
    hide(s, f)

def is_black(path):
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "crop=trunc(ih*9/16):ih,signalstats,metadata=print", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace", check=True)
    v = dict(re.findall(r"signalstats\.(YLOW|YHIGH)=([\d.]+)", r.stderr))
    return float(v["YHIGH"]) - float(v["YLOW"]) <= 6

def main():
    out = Path(__file__).resolve().parent / current().preview / "shots"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    s = Studio()
    try:
        setup(s)
        apply(s, frame(0))
        for mood in ("happy", "neutral", "scared", "sad", "angry", "creepy"):
            s.luau('for _, m in ipairs(workspace.ITT_Rig:GetChildren()) do '
                   'm.Head.Face.Texture = m.Head:GetAttribute("%s") end return "ok"' % mood)
            s.capture(*frame(0)["cam"], str(out / "warm.jpg"))
            time.sleep(1.5)
        for n, shot in enumerate(SHOTS):
            end = SHOTS[n + 1]["t"] if n + 1 < len(SHOTS) else END
            f = frame((shot["t"] + end) / 2)
            apply(s, f)
            path = out / ("s%02d.jpg" % n)
            for _ in range(5):
                s.capture(*f["cam"], str(path))
                if not is_black(path):
                    break
                time.sleep(1)
            print("Chup %d/%d" % (n + 1, len(SHOTS)))
        apply(s, frame(0))
    finally:
        s.close()
    columns = 5 if len(SHOTS) <= 15 else 8
    rows = (len(SHOTS) + columns - 1) // columns
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(out / "s%02d.jpg"),
        "-vf", f"crop=trunc(ih*9/16):ih,scale=216:384,tile={columns}x{rows}", "-frames:v", "1",
        str(out.parent / "shots.jpg")], check=True)
    print("XONG")

if __name__ == "__main__":
    main()
