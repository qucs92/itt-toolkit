import subprocess, time
from pathlib import Path
from studio import Studio

src = Path("test_rig2.py").read_text(encoding="utf-8-sig")
BUILD = src.split('BUILD = """', 1)[1].split('"""', 1)[0]

def swap(old, new):
    global BUILD
    if old not in BUILD:
        raise SystemExit("KHONG KHOP: " + old)
    BUILD = BUILD.replace(old, new)

swap("128777973", "180426354")
swap("V(0.98, 1, 0.98), skin", "V(0.97, 1, 0.97), skin")
swap('local ac = Instance.new("AnimationController")', """for _, n in ipairs({"Right", "Left"}) do
    local cuff = part(n .. " Cuff", V(0.98, 0.45, 0.98), red)
    joint(n .. " CuffJoint", m[n .. " Forearm"], cuff, CF(0, 0.275, 0), CF())
end
local ac = Instance.new("AnimationController")""")

FRAME = """
local m = workspace.ITT_R6
local an = m.AnimationController.Animator
local tr = an:GetPlayingAnimationTracks()[1]
if not tr then return "mat track" end
local function pose(p)
    tr.TimePosition = tr.Length * (p %% 1)
    an:StepAnimations(0)
end
local function forward(n)
    return m.Torso.CFrame:ToObjectSpace(m[n .. " Leg"].CFrame).UpVector.Z
end
local frac = %f
pose(frac + 0.03)
local ahead = {Right = forward("Right"), Left = forward("Left")}
pose(frac)
for _, n in ipairs({"Right", "Left"}) do
    local knee = math.clamp((ahead[n] - forward(n)) * 400, 0, 55) + 5
    m[n .. " Leg"][n .. " Knee"].C0 = CFrame.new(0, -0.5, 0) * CFrame.Angles(math.rad(-knee), 0, 0)
    m[n .. " Arm"][n .. " Elbow"].C0 = CFrame.new(0, -0.5, 0) * CFrame.Angles(math.rad(20), 0, 0)
end
return "ok"
"""

s = Studio()
try:
    print(s.luau(BUILD)[0]["text"])
    s.capture([4.5, 4, -6], [10, 2.8, 0], "w_warm.jpg")
    time.sleep(3)
    for i in range(8):
        r = s.luau(FRAME % (i / 8))[0]["text"]
        if r != "ok":
            print(r)
        s.capture([4.5, 4, -6], [10, 2.8, 0], "w_%d.jpg" % i)
finally:
    s.close()

subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "w_%d.jpg",
    "-vf", "crop=trunc(ih*9/16):ih,scale=270:480,tile=4x2", "-frames:v", "1", "walk.jpg"], check=True)
print("XONG")
