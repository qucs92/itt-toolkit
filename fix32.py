# fix32: nap truoc 6 mat, sang ban dem, an SpawnLocation, bo chon vat the
from pathlib import Path
import os, shutil

os.chdir(Path(__file__).parent)
files = {n: Path(n).read_text(encoding="utf-8-sig") for n in ("cast2.py", "render31.py")}
if "FIX32" in files["render31.py"]:
    raise SystemExit("DA VA ROI, khong can chay lai.")

def swap(name, old, new):
    if files[name].count(old) != 1:
        raise SystemExit("KHONG KHOP trong %s: %s" % (name, old))
    files[name] = files[name].replace(old, new)

swap("cast2.py", 'workspace.CurrentCamera.FieldOfView = 70\nreturn "ok"', '''workspace.CurrentCamera.FieldOfView = 70
local list, done = {}, {}
for mood, t in pairs(tex) do
    local d = Instance.new("Decal") d.Name = mood d.Texture = t table.insert(list, d)
end
game:GetService("ContentProvider"):PreloadAsync(list, function(_, status) table.insert(done, status.Name) end)
for _, d in ipairs(list) do d:Destroy() end
return "nap mat: " .. table.concat(done, ",")''')

R = "render31.py"
# an SpawnLocation, bo chon
swap(R, 'cc.TintColor = Color3.fromRGB(150, 170, 235)\nreturn "ok"', '''cc.TintColor = Color3.fromRGB(185, 200, 245)
cc.Brightness = 0 cc.Saturation = -0.1
for _, p in ipairs(workspace:GetDescendants()) do
    if p:IsA("SpawnLocation") then
        p.Transparency = 1
        for _, d in ipairs(p:GetChildren()) do if d:IsA("Decal") then d.Transparency = 1 end end
    end
end
pcall(function() game:GetService("Selection"):Set({}) end)
return "ok"  -- FIX32''')

# dem sang hon
swap(R, "L.ClockTime = 0 L.Brightness = 0.6", "L.ClockTime = 0 L.Brightness = 1.5")
swap(R, "Color3.fromRGB(50, 60, 100) L.Ambient = Color3.fromRGB(28, 32, 58)",
        "Color3.fromRGB(105, 120, 170) L.Ambient = Color3.fromRGB(75, 85, 125)")
swap(R, 'L.ITT_CC.Enabled = mode == "night"', 'L.ITT_CC.Enabled = mode == "night"\nL.ITT_Day.Enabled = mode ~= "night"')
# den di theo nhan vat ao vang
swap(R, '%.2f, %.2f, %.2f, "%s")\nreturn "ok"', '''%.2f, %.2f, %.2f, "%s")
local lamp = workspace.ITT_Cast.Lamp
lamp.Position = (workspace.ITT_Cast.Friend.Head.CFrame * CFrame.new(2, 1.5, -4)).Position
lamp.PointLight.Range = 12 lamp.PointLight.Brightness = 1.2
lamp.PointLight.Color = Color3.fromRGB(255, 220, 180)
return "ok"''')

# in ket qua nap mat, chup thu tung mat
swap(R, "    s.luau(BUILD)\n", '    print(s.luau(BUILD)[0]["text"])\n')
swap(R, '    shoot(s, 0, "warmup.jpg")\n', '''    s.luau(state(0)[0])
    for mood in ("happy", "neutral", "scared", "sad", "angry", "creepy"):
        s.luau('for _, m in ipairs({"Hero", "Friend"}) do local h = workspace.ITT_Cast[m].Head '
               'h.Face.Texture = h:GetAttribute("%s") end return "ok"' % mood)
        for _ in range(2):
            s.capture([10, 4.8, -5], [10, 4.5, 0], str(frames / ("mat_%s.jpg" % mood)))
            time.sleep(1.5)
''')

for name, text in files.items():
    shutil.copy(name, name + ".bak32")
    Path(name).write_text(text, encoding="utf-8")
print("DA VA cast2.py va render31.py")
