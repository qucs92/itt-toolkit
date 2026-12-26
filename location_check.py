# location_check.py: chup 6 goc workspace.ITT_Models -> preview\location.jpg
import re, shutil, subprocess, time
from pathlib import Path
from studio import Studio

ROOT_PATH = 'workspace.ITT_Models["Small Town Street - Free Set"]["Small Town Street"]'

# (ten, pos, look, mode)
# mode: "day" | "dusk" | "night"
SHOTS = [
    ("01_rong_ngay",         [466, 13,  -38], [502, 13,   8],  "day"),
    ("02_doc_via_he",        [487.5, 5.6, -34], [494, 6.5, 10], "day"),
    ("03_tiem_banh_sach",    [466, 9,   -15], [496, 11, -15],  "day"),
    ("04_ghe_dai_hoang_hon", [468, 5.8,  -5], [495, 7.5, -5],  "dusk"),
    ("05_dem_doc_pho",       [486.5, 5.6, -34], [494, 7.0, 12], "night"),
    ("06_dem_toan_canh",     [466, 14,  -38], [502, 13,   8],  "night"),
]

SETUP = """
local L = game:GetService("Lighting")
local bp = workspace:FindFirstChild("Baseplate")
local backup = {
    ClockTime = L.ClockTime,
    Brightness = L.Brightness,
    ExposureCompensation = L.ExposureCompensation,
    OutdoorAmbient = {L.OutdoorAmbient.R, L.OutdoorAmbient.G, L.OutdoorAmbient.B},
    Ambient = {L.Ambient.R, L.Ambient.G, L.Ambient.B},
    BaseplateTransparency = bp and bp.Transparency or nil,
}
if bp then
    bp.Transparency = 1
end
local function effect(name)
    local e = L:FindFirstChild(name) or Instance.new("ColorCorrectionEffect")
    e.Name = name
    e.Enabled = false
    e.Parent = L
    return e
end
local dayCC = effect("ITT_LocDay")
dayCC.Saturation = 0.16 dayCC.Contrast = 0.1 dayCC.TintColor = Color3.fromRGB(255, 246, 236)
local duskCC = effect("ITT_LocDusk")
duskCC.Saturation = 0.12 duskCC.Contrast = 0.12 duskCC.TintColor = Color3.fromRGB(255, 228, 200)
local nightCC = effect("ITT_LocNight")
nightCC.Saturation = -0.15 nightCC.Contrast = 0.18 nightCC.TintColor = Color3.fromRGB(145, 170, 230)
local air = L:FindFirstChild("ITT_LocAir") or Instance.new("Atmosphere")
air.Name = "ITT_LocAir" air.Density = 0.28 air.Offset = 0.2 air.Haze = 1.2 air.Parent = L
workspace.CurrentCamera.FieldOfView = 70
pcall(function() game:GetService("Selection"):Set({}) end)
local root = """ + ROOT_PATH + """
for _, d in ipairs(root:GetDescendants()) do
    if d:IsA("BasePart") and (d.Name == "Lamp light" or d.Name == "Shop light" or d.Name == "Lamp shade") then
        local old = d:FindFirstChild("ITT_TempLight")
        if old then old:Destroy() end
        local pl = Instance.new("PointLight")
        pl.Name = "ITT_TempLight"
        pl.Color = Color3.fromRGB(255, 200, 120)
        pl.Range = (d.Name == "Lamp light") and 34 or 22
        pl.Brightness = (d.Name == "Lamp light") and 3.0 or 1.6
        pl.Shadows = true
        pl.Enabled = false
        pl.Parent = d
    end
end
return game:GetService("HttpService"):JSONEncode(backup)
"""

APPLY_MODE = """
local L = game:GetService("Lighting")
local mode = "%s"
local night = mode == "night"
local dusk = mode == "dusk"
if night then
    L.ClockTime = 0
    L.Brightness = 0.25
    L.ExposureCompensation = -0.6
    L.OutdoorAmbient = Color3.fromRGB(28, 36, 68)
    L.Ambient = Color3.fromRGB(22, 28, 52)
elseif dusk then
    L.ClockTime = 17.7
    L.Brightness = 1.2
    L.ExposureCompensation = -0.2
    L.OutdoorAmbient = Color3.fromRGB(125, 100, 95)
    L.Ambient = Color3.fromRGB(80, 68, 72)
else
    L.ClockTime = 14
    L.Brightness = 2.5
    L.ExposureCompensation = 0
    L.OutdoorAmbient = Color3.fromRGB(130, 138, 150)
    L.Ambient = Color3.fromRGB(85, 88, 96)
end
L.ITT_LocDay.Enabled = (mode == "day")
L.ITT_LocDusk.Enabled = dusk
L.ITT_LocNight.Enabled = night
local air = L:FindFirstChild("ITT_LocAir")
if air then
    if night then
        air.Density = 0.34 air.Haze = 1.6
        air.Color = Color3.fromRGB(45, 58, 115) air.Decay = Color3.fromRGB(20, 26, 58)
    elseif dusk then
        air.Density = 0.3 air.Haze = 1.4
        air.Color = Color3.fromRGB(235, 170, 130) air.Decay = Color3.fromRGB(145, 95, 95)
    else
        air.Density = 0.24 air.Haze = 1.0
        air.Color = Color3.fromRGB(190, 215, 240) air.Decay = Color3.fromRGB(120, 150, 200)
    end
end
local root = """ + ROOT_PATH + """
for _, d in ipairs(root:GetDescendants()) do
    if d.Name == "ITT_TempLight" and d:IsA("PointLight") then
        local isLamp = d.Parent.Name == "Lamp light"
        if night then
            d.Enabled = true
            d.Range = isLamp and 32 or 18
            d.Brightness = isLamp and 1.8 or 0.85
        elseif dusk then
            d.Enabled = true
            d.Range = isLamp and 24 or 14
            d.Brightness = isLamp and 0.7 or 0.35
        else
            d.Enabled = false
        end
    end
end
return "ok"
"""

RESTORE = """
local L = game:GetService("Lighting")
L.ClockTime = %.6f
L.Brightness = %.6f
L.ExposureCompensation = %.6f
L.OutdoorAmbient = Color3.new(%.6f, %.6f, %.6f)
L.Ambient = Color3.new(%.6f, %.6f, %.6f)
local bp = workspace:FindFirstChild("Baseplate")
if bp and %s ~= nil then
    bp.Transparency = %s
end
for _, name in ipairs({"ITT_LocDay", "ITT_LocDusk", "ITT_LocNight", "ITT_LocAir"}) do
    local e = L:FindFirstChild(name)
    if e then e:Destroy() end
end
local root = """ + ROOT_PATH + """
for _, d in ipairs(root:GetDescendants()) do
    if d.Name == "ITT_TempLight" then d:Destroy() end
end
return "restored"
"""

def is_black(path):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-vf", "crop=trunc(ih*9/16):ih,signalstats,metadata=print", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace", check=True,
    )
    v = dict(re.findall(r"signalstats\.(YLOW|YHIGH)=([\d.]+)", r.stderr))
    return float(v["YHIGH"]) - float(v["YLOW"]) <= 6

def main():
    import json
    base = Path(__file__).parent / "preview"
    out = base / "location"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    s = Studio()
    backup = None
    try:
        backup = json.loads(s.luau(SETUP)[0]["text"])
        s.luau(APPLY_MODE % SHOTS[0][3])
        s.capture(SHOTS[0][1], SHOTS[0][2], str(out / "warm.jpg"))
        time.sleep(2)
        for n, (label, pos, look, mode) in enumerate(SHOTS):
            s.luau(APPLY_MODE % mode)
            time.sleep(0.5)
            path = out / ("l%02d.jpg" % n)
            for _ in range(5):
                s.capture(pos, look, str(path))
                if not is_black(path):
                    break
                time.sleep(1)
            print("Chup %d/%d: %s (%s)" % (n + 1, len(SHOTS), label, mode))
    finally:
        if backup:
            oa, am = backup["OutdoorAmbient"], backup["Ambient"]
            bp_tr = "nil" if backup["BaseplateTransparency"] is None else ("%.6f" % backup["BaseplateTransparency"])
            s.luau(RESTORE % (backup["ClockTime"], backup["Brightness"], backup["ExposureCompensation"],
                              oa[0], oa[1], oa[2], am[0], am[1], am[2], bp_tr, bp_tr))
        s.close()
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(out / "l%02d.jpg"),
         "-vf", "crop=trunc(ih*9/16):ih,scale=360:640,tile=3x2", "-frames:v", "1",
         str(base / "location.jpg")],
        check=True,
    )
    print("XONG:", base / "location.jpg")

if __name__ == "__main__":
    main()
