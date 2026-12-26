# opening.py: dan canh 7 cau dau (may troi lien tuc, hai nguoi cung khung)
F = [455.5, -8, -125]   # ao vang truoc hien, xoay 3/4 ve may
H = [461, -8, 125]      # hero doi dien
# moi cau: (may dau, nhin dau, may cuoi, nhin cuoi, vi tri hero, vi tri ao vang)
SHOTS = (
    ([467.5, 5.8, -19.5], [465.8, 4.4, -26], [469, 9, -3], [462.5, 4, -16], [466, -26, 164], F),
    ([469, 9, -3], [462.5, 4, -16], [470, 8.5, 3], [458.5, 4, -8], [461, -8, 164], F),
    ([470, 8.5, 3], [458.5, 4, -8], [466.5, 7.5, 1], [458, 4.2, -8], H, F),
    ([456.5, 8.5, 4], [461, 5.5, -30], [458, 8, 2.5], [461, 5.5, -30], H, [455.5, -8, -20]),
    ([455.5, 6.5, 1.5], [459.8, 4.2, -8], [456.5, 6.2, 0], [459.8, 4.2, -8], H, F),
    ([461.5, 6.5, 2.5], [458.3, 4.2, -8], [460, 6.2, 1], [458.3, 4.2, -8], H, F),
    ([460, 6.2, 1], [458.3, 4.2, -8], [465, 9.5, 6], [458.5, 4.5, -9], H, F),
)
# (cau, nhan vat, so giay, tu, den); tu == den ve vi tri la xoay nguoi
MOVES = (
    (0, "hero", 6.2, [466, -26, 164], [461, -8, 164]),
    (2, "hero", 0.5, [461, -8, 164], H),
    (3, "friend", 0.3, F, [455.5, -8, -20]),
    (4, "friend", 0.1, [455.5, -8, -20], F),
)


def apply_opening(data):
    anchors = [s["at"] for s in data["shots"][:7]]
    for shot, (cam, look, cam2, look2, hero, friend) in zip(data["shots"], SHOTS):
        for key in ("angle", "who"):
            shot.pop(key, None)
        shot.update(cam=[cam, look], to=[cam2, look2], hero=hero, friend=friend,
                    glide=True, walkers=True, props="vali")
    mine = [{"at": anchors[i], "who": who, "dur": dur, "from": a, "to": b}
            for i, who, dur, a, b in MOVES]
    data["moves"] = mine + [m for m in data["moves"] if m["at"] not in anchors]
    return data
