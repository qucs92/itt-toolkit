import subprocess, time
from studio import Studio
from rig import BUILD, POSES, pose

s = Studio()
try:
    print(s.luau(BUILD)[0]["text"])
    cam, look = [14.5, 4.2, -7.5], [10, 2.8, 0]
    s.capture(cam, look, "p_warm.jpg")
    time.sleep(3)
    for i, key in enumerate(POSES):
        for who in ("Hero", "Friend"):
            s.luau(pose(who, key))
        s.capture(cam, look, "p_%d.jpg" % i)
finally:
    s.close()

subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "p_%d.jpg",
    "-vf", "crop=trunc(ih*9/16):ih,scale=270:480,tile=4x2", "-frames:v", "1", "pose.jpg"], check=True)
print("XONG")

