# face_check.py: chup 5 anh can mat bieu cam R6 (vui, so, sung, gian, buon) + bang ghep.
import subprocess, time
from pathlib import Path
from studio import Studio
from rig import BUILD
from faces import set_face

MOODS = (
    ("happy", "vui"),
    ("scared", "so"),
    ("shocked", "sung"),
    ("angry", "gian"),
    ("sad", "buon"),
)

# Anh sang ban ngay deu mat, dat Hero dung tren Baseplate quay thang ve may (+Z)
LIGHT_AND_PLACE = """
local L = game:GetService("Lighting")
L.ClockTime = 13.5
L.Brightness = 2.5
L.Ambient = Color3.fromRGB(160, 165, 175)
L.OutdoorAmbient = Color3.fromRGB(185, 190, 200)
L.ExposureCompensation = 0
local m = workspace.ITT_Rig.Hero
m.HumanoidRootPart.CFrame = CFrame.new(0, 3, 0) * CFrame.Angles(0, math.rad(180), 0)
m.Torso.Neck.C0 = CFrame.new(0, 1, 0) * CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
return "ok"
"""


def main():
    out = Path(__file__).resolve().parent / "preview" / "faces"
    out.mkdir(parents=True, exist_ok=True)
    s = Studio()
    try:
        print(s.luau(BUILD)[0]["text"])
        s.luau(LIGHT_AND_PLACE)
        # Can mat chinh dien (Head tam tai (0, 4.5, 0), mat huong +Z)
        cam = [0.0, 4.55, 2.7]
        look = [0.0, 4.45, 0.0]
        # Warm-up frame
        s.luau(set_face("Hero", "neutral"))
        s.capture(cam, look, str(out / "warm.jpg"))
        time.sleep(1.0)
        paths = []
        for idx, (mood, label) in enumerate(MOODS, 1):
            s.luau(set_face("Hero", mood))
            # Chup nhap 1 khung de Edit-mode SurfaceGui cap nhat day du truoc khi luu
            s.capture(cam, look, str(out / "warm.jpg"))
            time.sleep(0.5)
            path = out / f"{idx}_{mood}.jpg"
            s.capture(cam, look, str(path))
            paths.append(path)
            print(f"Chup {idx}/5: {mood} ({label}) -> {path.name}")
        # Ghep bang 5 anh canh nhau de xem nhanh
        inputs = []
        for p in paths:
            inputs += ["-i", str(p)]
        filt = "".join(f"[{i}:v]crop=trunc(ih*9/16):ih,scale=360:640[v{i}];" for i in range(5))
        filt += "".join(f"[v{i}]" for i in range(5)) + "hstack=inputs=5[out]"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", "[out]",
             str(out / "faces_sheet.jpg")],
            check=True,
        )
        print("XONG:", out / "faces_sheet.jpg")
    finally:
        s.close()


if __name__ == "__main__":
    main()
