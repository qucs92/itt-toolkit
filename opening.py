# opening.py: dan canh 7 cau dau (3s mo dau: can moc khoa + xich -> hat len mat ao vang)
F = [455.5, -8, -125]   # ao vang truoc hien, xoay 3/4 ve may
H = [461, -8, 125]      # hero doi dien
HOOK_AT = "bao giờ tắt kể"  # ~1.56 s: giua cau 1, cat tu can vat sang hat may len mat
# 2 canh mo dau cho cau 1 (moc khoa + xich dat cung cho tren duong o (474, 0.85, 7.2))
HOOK_SHOTS = (
    ([474.6, 2.3, 4.2], [474.2, 0.85, 7.6], [474.3, 1.9, 5.2], [474.1, 0.85, 7.6], [466, -26, 164], F),
    ([464.0, 2.4, 0.0], [455.5, 2.6, -8.0], [458.6, 6.0, -5.8], [455.5, 5.9, -8.0], [466, -26, 164], F),
)
# cau 2..7: (may dau, nhin dau, may cuoi, nhin cuoi, vi tri hero, vi tri ao vang)
SHOTS = (
    ([464, 5.6, -11.5], [463.3, 4.9, -16.4], [461.9, 5.6, -2.2], [461, 4.9, -8], [461, -8, 164], F),
    ([470, 8.5, 3], [458.5, 4, -8], [466.5, 7.5, 1], [458, 4.2, -8], H, F),
    ([459.5, 8.5, 4], [461, 5.5, -30], [460.5, 8, 2.5], [461, 5.5, -30], H, [455.5, -8, -20]),
    ([458.8, 6.5, 1.5], [459.8, 4.2, -8], [459.6, 6.2, 0], [459.8, 4.2, -8], H, F),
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


def _shot(base, cam, look, cam2, look2, hero, friend, **extra):
    shot = {k: v for k, v in base.items() if k not in ("angle", "who")}
    shot.update(cam=[cam, look], to=[cam2, look2], hero=hero, friend=friend, glide=True, **extra)
    return shot


def apply_opening(data):
    """Mo rong 7 cau dau thanh 8 canh (sau apply_follow de giu dung shots[:7]/[7:] trong follow.py)."""
    anchors = [s["at"] for s in data["shots"][:7]]
    head = [
        _shot(data["shots"][0], *HOOK_SHOTS[0], walkers=False, props="key hook"),
        _shot(dict(data["shots"][0], at=HOOK_AT), *HOOK_SHOTS[1], walkers=False, props="key hook"),
    ]
    for base, spec in zip(data["shots"][1:7], SHOTS):
        head.append(_shot(base, *spec, walkers=spec[0][0] != 464, props="" if spec[0][0] == 464 else "vali"))
    data["shots"] = head + data["shots"][7:]
    mine = [{"at": anchors[i], "who": who, "dur": dur, "from": a, "to": b}
            for i, who, dur, a, b in MOVES]
    data["moves"] = mine + [m for m in data["moves"] if m["at"] not in anchors]
    hook_event = {"at": HOOK_AT, "who": "friend", "pose": "idle", "face": "scared"}
    events = [e for e in data["events"] if e["at"] != HOOK_AT]
    idx = next((i + 1 for i, e in enumerate(events) if e["at"] == anchors[0]), 0)
    data["events"] = events[:idx] + [hook_event] + events[idx:]
    return data
