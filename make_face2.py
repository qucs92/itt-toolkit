import re
from pathlib import Path

t = Path("demo_face.py").read_text(encoding="utf-8-sig")

def swap(old, new):
    global t
    if old not in t:
        raise SystemExit("KHONG TIM THAY: " + old)
    t = t.replace(old, new)

new_gui = """local g = Instance.new("SurfaceGui") g.Face = Enum.NormalId.Front
    g.CanvasSize = Vector2.new(264, 347) g.LightInfluence = 1 g.Parent = head
    local holder = Instance.new("Frame") holder.BackgroundTransparency = 1
    holder.AnchorPoint = Vector2.new(0.5, 0.5) holder.Position = UDim2.fromScale(0.5, 0.5)
    holder.Size = U(300, 300) holder.Parent = g"""
t, n = re.subn(r"local plate = part.*?g\.Parent = plate", lambda m: new_gui, t, flags=re.S)
if n != 1:
    raise SystemExit("KHONG TIM THAY phan mat")

swap("f.Parent = parent or g", "f.Parent = parent or holder")
swap("box.Parent = g", "box.Parent = holder")
swap("w / 11, 13", "w / 7, 12")
swap("""local h = part(V(2, 1, 1), head, skin)
    local m = Instance.new("SpecialMesh") m.MeshType = Enum.MeshType.Head m.Scale = V(1.25, 1.25, 1.25) m.Parent = h""",
"""local front = part(V(0.95, 1.25, 1.25), head, skin)
    part(V(1.25, 1.25, 0.95), head, skin)
    for _, a in ipairs({-0.475, 0.475}) do
        for _, b in ipairs({-0.475, 0.475}) do
            local c = part(V(1.25, 0.3, 0.3), head * CF(a, 0, b) * CFrame.Angles(0, 0, math.rad(90)), skin)
            c.Shape = Enum.PartType.Cylinder
        end
    end""")
swap("face(head, mood)\nend", "face(front, mood)\nend")
swap('s.capture([0, 3.2, -5.5], [0, 2.7, 0], "faces.jpg")',
     's.capture([0, 3.2, -5.5], [0, 2.7, 0], "faces.jpg")\n    s.capture([5.5, 3.3, -3.5], [1.5, 2.9, 0], "side.jpg")')
Path("demo_face2.py").write_text(t, encoding="utf-8")
print("DA TAO demo_face2.py")
