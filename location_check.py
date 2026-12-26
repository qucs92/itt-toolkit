# location_check.py: chup 6 goc workspace.ITT_Models -> preview\location.jpg
import json, re, shutil, subprocess, time
from pathlib import Path
from studio import Studio

# (ten, pos, look, mode)
# mode: "day" | "dusk" | "night"
SHOTS = [
    ("01_pho_ngay",          [476, 8.2, -52],  [478, 8.2,  10],  "day"),
    ("02_hien_nha",          [471, 6.2, -16],  [448, 6.0, -11],  "dusk"),
    ("03_phong_nhin_ra_pho", [438.5, 6.2, 5.8], [496, 7.2, -2.0], "night"),
    ("04_tram_xe_buyt",      [476, 6.0, 11.5], [459, 6.0, 26.0], "night"),
    ("05_dem_doc_pho",       [477, 5.8, -36],  [479, 7.0,  22],  "night"),
    ("06_toan_canh_co",      [424, 42,  -66],  [482, 6.0,   4],  "day"),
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
dayCC.Saturation = 0.14 dayCC.Contrast = 0.08 dayCC.TintColor = Color3.fromRGB(255, 248, 238)
local duskCC = effect("ITT_LocDusk")
duskCC.Saturation = 0.12 duskCC.Contrast = 0.12 duskCC.TintColor = Color3.fromRGB(255, 224, 192)
local nightCC = effect("ITT_LocNight")
nightCC.Saturation = -0.05 nightCC.Contrast = 0.16 nightCC.TintColor = Color3.fromRGB(192, 198, 224)
local air = L:FindFirstChild("ITT_LocAir") or Instance.new("Atmosphere")
air.Name = "ITT_LocAir" air.Density = 0.24 air.Offset = 0.2 air.Haze = 1.0 air.Parent = L
workspace.CurrentCamera.FieldOfView = 70
pcall(function() game:GetService("Selection"):Set({}) end)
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
    L.ExposureCompensation = -0.55
    L.OutdoorAmbient = Color3.fromRGB(30, 38, 70)
    L.Ambient = Color3.fromRGB(26, 32, 56)
elseif dusk then
    L.ClockTime = 17.7
    L.Brightness = 1.25
    L.ExposureCompensation = -0.2
    L.OutdoorAmbient = Color3.fromRGB(128, 102, 95)
    L.Ambient = Color3.fromRGB(82, 70, 74)
else
    L.ClockTime = 14.5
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
        air.Color = Color3.fromRGB(42, 54, 105) air.Decay = Color3.fromRGB(18, 22, 50)
    elseif dusk then
        air.Density = 0.28 air.Haze = 1.3
        air.Color = Color3.fromRGB(235, 175, 135) air.Decay = Color3.fromRGB(145, 98, 95)
    else
        air.Density = 0.22 air.Haze = 0.9
        air.Color = Color3.fromRGB(190, 215, 240) air.Decay = Color3.fromRGB(120, 150, 200)
    end
end
for _, d in ipairs(workspace.ITT_Models:GetDescendants()) do
    if d.Name == "ITT_WarmLight" and d:IsA("PointLight") then
        local p = d.Parent
        local isStreet = p and p.Name == "Lamp light"
        local isPorch = p and (p.Name == "PorchLamp" or p.Name == "BusLamp")
        local isRoom = p and p.Name == "RoomLampShade"
        if night then
            d.Enabled = true
            d.Color = Color3.fromRGB(255, 184, 78)
            if isStreet then d.Range = 42 d.Brightness = 2.8
            elseif isPorch then d.Range = 26 d.Brightness = 2.2
            elseif isRoom then d.Range = 26 d.Brightness = 2.0
            else d.Range = 20 d.Brightness = 1.2 end
        elseif dusk then
            d.Enabled = true
            d.Color = Color3.fromRGB(255, 192, 92)
            if isStreet then d.Range = 30 d.Brightness = 1.2
            elseif isPorch then d.Range = 22 d.Brightness = 1.1
            elseif isRoom then d.Range = 20 d.Brightness = 0.9
            else d.Range = 16 d.Brightness = 0.55 end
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
for _, d in ipairs(workspace.ITT_Models:GetDescendants()) do
    if d.Name == "ITT_WarmLight" and d:IsA("PointLight") then
        d.Enabled = true
    end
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
