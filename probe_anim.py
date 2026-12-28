# probe_anim.py: doc keyframe cua animation R6 tu Roblox Studio -> anim_keys.json
# Chi viet, chua chay Studio trong T17.
import json
from pathlib import Path
from studio import Studio

ASSETS = {
    "walk": 180426354,
    "idle": 180435571,
}
OUT_PATH = Path(__file__).resolve().parent / "anim_keys.json"

PROBE_LUA = """
local HttpService = game:GetService("HttpService")
local InsertService = game:GetService("InsertService")
local KSP = game:GetService("KeyframeSequenceProvider")

local assetId = %d
local seq, owner, source

local ok, res = pcall(function()
    return KSP:GetKeyframeSequenceAsync("rbxassetid://" .. tostring(assetId))
end)
if ok and res and res:IsA("KeyframeSequence") then
    seq, owner, source = res, res, "KeyframeSequenceProvider"
else
    local ok2, model = pcall(function()
        return InsertService:LoadAsset(assetId)
    end)
    if ok2 and model then
        local found = model:FindFirstChildWhichIsA("KeyframeSequence", true)
        if found then
            seq, owner, source = found, model, "InsertService"
        else
            model:Destroy()
        end
    end
    assert(seq, "Khong lay duoc KeyframeSequence cho asset " .. tostring(assetId)
        .. " (KSP: " .. tostring(res) .. ", Insert: " .. tostring(model) .. ")")
end

local kfs = seq:GetKeyframes()
table.sort(kfs, function(a, b) return a.Time < b.Time end)

local frames = {}
local maxTime = 0
for _, kf in ipairs(kfs) do
    if kf.Time > maxTime then maxTime = kf.Time end
    local poses = {}
    for _, inst in ipairs(kf:GetDescendants()) do
        if inst:IsA("Pose") and inst.Weight > 0 then
            local cf = {inst.CFrame:GetComponents()}
            local rx, ry, rz = inst.CFrame:ToEulerAnglesYXZ()
            poses[inst.Name] = {
                weight = inst.Weight,
                easing = inst.EasingStyle.Name,
                direction = inst.EasingDirection.Name,
                cf = cf,
                pos = {cf[1], cf[2], cf[3]},
                deg = {math.deg(rx), math.deg(ry), math.deg(rz)},
            }
        end
    end
    table.insert(frames, {
        time = kf.Time,
        name = kf.Name,
        poses = poses,
    })
end

local out = {
    id = assetId,
    name = seq.Name,
    source = source,
    loop = seq.Loop,
    priority = seq.Priority.Name,
    length = maxTime,
    keyframes = frames,
}
owner:Destroy()
return HttpService:JSONEncode(out)
"""


def probe(studio, asset_id):
    text = studio.luau(PROBE_LUA % asset_id)[0]["text"]
    return json.loads(text)


def main():
    result = {}
    s = Studio()
    try:
        for kind, asset_id in ASSETS.items():
            data = probe(s, asset_id)
            result[kind] = data
            print("%s (%d): %d keyframes, %.3f s, loop=%s (%s)" % (
                kind, asset_id, len(data["keyframes"]), data["length"],
                data["loop"], data["source"]))
    finally:
        s.close()
    OUT_PATH.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Da ghi " + str(OUT_PATH))


if __name__ == "__main__":
    main()
