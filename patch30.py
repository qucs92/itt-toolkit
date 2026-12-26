from pathlib import Path

def patch(name, pairs):
    p = Path(name)
    text = p.read_text(encoding="utf-8-sig")
    for old, new in pairs:
        if old not in text:
            raise SystemExit("KHONG TIM THAY trong %s: %s" % (name, old))
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8")

patch("render30.py", [
    ("light.Range = 20 light.Brightness = 1.5 light.Parent = lamp",
     """light.Range = 14 light.Brightness = 0.8 light.Parent = lamp
local cc = L:FindFirstChild("ITT_CC") or Instance.new("ColorCorrectionEffect")
cc.Name = "ITT_CC" cc.Parent = L
cc.Brightness = -0.12 cc.Contrast = 0.1 cc.Saturation = -0.25
cc.TintColor = Color3.fromRGB(150, 170, 235)"""),
    ("L.ClockTime = 0 L.Brightness = 1.5", "L.ClockTime = 0 L.Brightness = 0.3"),
    ("Color3.fromRGB(90, 100, 140) L.Ambient = Color3.fromRGB(50, 55, 85)",
     "Color3.fromRGB(30, 38, 70) L.Ambient = Color3.fromRGB(15, 18, 35)"),
    ('PointLight.Enabled = mode == "night"',
     'PointLight.Enabled = mode == "night"\nL.ITT_CC.Enabled = mode == "night"'),
    ("bar(0.16, 3, 0.76, 0) bar(0.16, 3, -0.76, 0)", "bar(0.16, 3, 0.69, 0) bar(0.16, 3, -0.69, 0)"),
    ("bar(1.7, 0.16, 0, 1.3) bar(1.7, 0.3, 0, -1.2) bar(1.7, 0.05, 0, 0.7)",
     "bar(1.55, 0.16, 0, 1.3) bar(1.55, 0.3, 0, -1.2) bar(1.55, 0.05, 0, 0.7)"),
])
patch("scene30.json", [
    ('"friend": [7,0.4,-35], "friend_to": [8.1,0.2,-35]', '"friend": [7.4,-2.1,-35], "friend_to": [8.5,-2.1,-35]'),
    ('"from": [[9.1,4.8,-6],[9.1,4.3,0]], "to": [[9.1,4.8,-5],[9.1,4.5,0]]',
     '"from": [[9.1,4.8,-6.5],[9.1,4.3,0]], "to": [[9.1,4.8,-6],[9.1,4.5,0]]'),
])
print("DA SUA")
