from studio import Studio
from cast import BUILD

s = Studio()
try:
    print("BUILD:", s.luau(BUILD))
    print("INFO:", s.luau('local c = workspace.CurrentCamera return "parts=" .. #workspace.ITT_Cast:GetDescendants() .. " viewport=" .. tostring(c.ViewportSize) .. " running=" .. tostring(game:GetService("RunService"):IsRunning())'))
    s.capture([10, 5.5, -13], [10, 3, 0], "test.jpg")
finally:
    s.close()
