# walk.py: dang di tinh bang Python, ban chan bam dat; tay trai giu vali
import math

STRIDE, DUTY, REACH = 2.8, 0.55, 0.77  # stud/chu ky, ti le cham dat, nua sai chan
HIGH, BOB, LIFT, FULL = 1.98, 0.14, 0.45, 1.999

def _ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def pose(done, total=None):
    """Goc (do) tu quang duong da di. total=None: di mai, khong ramp."""
    amp = 1.0 if total is None else _ease(min(done, total - done) / 0.6)
    p = done / STRIDE % 1.0
    height = HIGH - BOB * (0.5 + 0.5 * math.cos(4 * math.pi * (p - 0.025)))
    height = 2 - (2 - height) * amp
    out = {"drop": height - 2, "legs": [], "feet": [], "arms": []}
    for q in (p, (p + 0.5) % 1.0):  # phai, trai
        if q < DUTY:  # cham dat: lui deu dung bang toc do di
            f, up = REACH - 2 * REACH * q / DUTY, 0.0
        else:  # nhac chan dua ve truoc
            u = (q - DUTY) / (1 - DUTY)
            f, up = -REACH + 2 * REACH * _ease(u), LIFT * math.sin(math.pi * u)
        f, up = f * amp, up * amp
        r = min(math.hypot(f, height - up), FULL)
        knee = 2 * math.acos(r / 2)
        thigh = math.atan2(f, height - up) + knee / 2
        out["legs"].append((math.degrees(thigh), math.degrees(knee)))
        out["feet"].append((f, up))
    for f, _ in out["feet"]:  # tay danh nguoc voi chan cung ben
        swing = -20 * f / REACH
        out["arms"].append((swing, 12 + 0.6 * max(swing, 0)))
    out["twist"] = -3 * amp * math.cos(2 * math.pi * p)
    out["roll"] = 1.5 * amp * math.sin(2 * math.pi * p)
    return out

HEAD = """
local m = workspace.ITT_Rig["%s"]
local CF, rad = CFrame.new, math.rad
local function X(a) return CFrame.Angles(rad(a), 0, 0) end
local function Q(s) return CF(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0) end
local R = CF(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
"""

def luau(name, walk, lean, drop, right_free, left_free):
    g = pose(*walk)
    lines = ["m.HumanoidRootPart.RootJoint.C0 = CF(0, %.4f, 0) * X(%.3f) * CFrame.Angles(0, rad(%.3f), rad(%.3f)) * CF(0, 1, 0) * R"
             % (drop + g["drop"] - 1, lean, g["twist"], g["roll"]),
             "m.Torso.Neck.C1 = CF(0, -0.5, 0) * CFrame.Angles(0, rad(%.3f), 0) * R" % g["twist"]]
    for i, (side, s, free) in enumerate((("Right", 1, right_free), ("Left", -1, left_free))):
        thigh, knee = g["legs"][i]
        lines.append('m.Torso["%s Hip"].C0 = CF(%d, -1, 0) * CFrame.Angles(0, rad(%.3f), rad(%.3f)) * X(%.3f) * Q(%d)'
                     % (side, s, -g["twist"], -g["roll"], thigh - lean, s))
        lines.append('m["%s Leg"]["%s Knee"].C0 = CF(0, -0.5, 0) * X(%.3f)' % (side, side, -knee))
        if free:
            swing, elbow = g["arms"][i]
            lines.append('m.Torso["%s Shoulder"].C0 = CF(%d, 0.5, 0) * X(%.3f) '
                         '* CFrame.Angles(0, 0, rad(%d)) * Q(%d)' % (side, s, swing, s * 4, s))
            lines.append('m["%s Arm"]["%s Elbow"].C0 = CF(0, -0.5, 0) * X(%.3f)' % (side, side, elbow))
    return HEAD % name + "\n".join(lines) + '\nreturn "ok"'

# tay cam vali: xoay vai va gap khuyu de ban tay dat dung tay nam
HOLD = HEAD + """
local torso = m.Torso
local P = Vector3.new(-1.5, 0.5, 0)
local root = m.HumanoidRootPart
local t = root.CFrame * root.RootJoint.C0 * root.RootJoint.C1:Inverse()
local v = t:PointToObjectSpace(root.CFrame:PointToWorldSpace(Vector3.new(-1.85, -0.5, -0.8))) - P
local e = math.acos(math.clamp((v.Magnitude ^ 2 - 1.25), -1, 1))
local h = Vector3.new(0, -0.5 - math.cos(e), -math.sin(e))
local axis = h.Unit:Cross(v.Unit)
local turn = CF()
if axis.Magnitude > 1e-4 then
    turn = CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(h.Unit:Dot(v.Unit), -1, 1)))
end
torso["Left Shoulder"].C0 = CF(P) * turn * CF(0.5, 0, 0) * Q(-1)
m["Left Arm"]["Left Elbow"].C0 = CF(0, -0.5, 0) * CFrame.Angles(e, 0, 0)
return "ok"
"""

def hold(name):
    return HOLD % name
