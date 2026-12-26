import re
from pathlib import Path

t = Path("render30.py").read_text(encoding="utf-8-sig")

def swap(old, new):
    global t
    if old not in t:
        raise SystemExit("KHONG TIM THAY: " + old)
    t = t.replace(old, new)

PLACE = '''local function place(name, x, z, yaw, wave, tilt, mood)
    local m = workspace.ITT_Cast[name]
    local root = CFrame.new(x, 0, z) * CFrame.Angles(0, math.rad(yaw), 0)
    local neck = root * CFrame.new(0, 4.1, 0) * CFrame.Angles(0, 0, math.rad(tilt))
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
        local shoulder = root * CFrame.new(s * (1.5 - 0.3 * k), 3.5, 0) * CFrame.Angles(0, 0, math.rad(s * up))
        local elbow = shoulder * CFrame.new(0, -1, 0)
        m["Arm" .. side .. "U"].CFrame = shoulder * CFrame.new(0, -0.5, 0)
        m["Arm" .. side .. "J"].CFrame = elbow * CFrame.Angles(0, math.rad(90), 0)
        m["Arm" .. side .. "L"].CFrame = elbow * CFrame.Angles(0, 0, math.rad(s * (low - up))) * CFrame.new(0, -0.5, 0)
    end
end
'''

swap("from cast import BUILD", "from cast2 import BUILD")
t, a = re.subn(r"for name, x in pairs\(\{Hero.*?(?=local f = Instance)", "", t, flags=re.S)
t, b = re.subn(r'local function place.*?(?=place\("Hero")', lambda m: PLACE, t, flags=re.S)
if a != 1 or b != 1:
    raise SystemExit("KHONG TIM THAY phan dung nhan vat")
swap('place("Hero", %.3f, %.3f, %.2f, %.2f, 0)', 'place("Hero", %.3f, %.3f, %.2f, %.2f, 0, "%s")')
swap('place("Friend", %.3f, %.3f, %.2f, %.2f, %.2f)', 'place("Friend", %.3f, %.3f, %.2f, %.2f, %.2f, "%s")')
swap('*hero, arm_angle("Hero", t), *friend, arm_angle("Friend", t), tilt)',
     '*hero, arm_angle("Hero", t), MOODS[i][0], *friend, arm_angle("Friend", t), tilt, MOODS[i][1])')
swap("def state(t):", '''MOODS = [("happy", "happy"), ("happy", "happy"), ("scared", "happy"),
    ("scared", "happy"), ("scared", "creepy"), ("scared", "happy"),
    ("scared", "neutral"), ("scared", "creepy"), ("scared", "creepy")]

def state(t):''')
Path("render31.py").write_text(t, encoding="utf-8")
print("DA TAO render31.py")
