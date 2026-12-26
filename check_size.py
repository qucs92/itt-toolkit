from studio import Studio
s = Studio()
try:
    r = s.luau("local v = workspace.CurrentCamera.ViewportSize return v.X .. 'x' .. v.Y")
    print("VIEWPORT:", r[0]["text"])
finally:
    s.close()
