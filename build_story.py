"""Tạo story JSON từ bảng kịch bản Đèn phố."""
import argparse
import json
import math
from pathlib import Path

from locations import LOCATIONS
from opening import apply_opening
from follow import apply_follow

ROOT = Path(__file__).resolve().parent
ACTION = {
    "đứng": "idle", "đi": "idle", "vẫy": "wave", "chỉ": "point",
    "nhún vai": "shrug", "thì thầm": "whisper", "buồn": "sad",
    "giật mình": "startle", "suy nghĩ": "think", "cúi nhặt": "pickup",
    "ăn mừng": "cheer",
}
FACE = {
    "tò mò": "neutral", "háo hức": "happy", "thân thiện": "happy",
    "dè dặt": "neutral", "hoài nghi": "neutral", "căng thẳng": "scared",
    "yên tĩnh": "neutral", "lo sợ": "scared", "rờn rợn": "creepy",
    "lạnh sống lưng": "scared", "bất an": "scared", "sợ hãi": "scared",
    "hoảng hốt": "scared", "kinh hãi": "scared", "liều lĩnh": "neutral",
    "sững sờ": "scared", "hoảng loạn": "scared", "tuyệt vọng": "sad",
    "chán nản": "sad", "vội vã": "scared", "do dự": "neutral",
    "chủ quan": "happy", "kiệt sức": "sad", "thất vọng": "sad",
    "rối bời": "scared", "xót xa": "sad", "nặng nề": "sad",
    "bàng hoàng": "scared", "rùng mình": "scared",
    "trống rỗng": "neutral", "rợn tóc gáy": "creepy", "đắc ý": "happy",
    "cô độc": "sad", "bất lực": "sad", "lạnh lẽo": "creepy",
    "rợn người": "creepy", "cam chịu": "sad",
}
# Người thực hiện hành động ở từng câu, theo thứ tự bản chốt v1.
CAST = """hero hero friend friend hero friend friend hero hero friend
hero hero double hero friend friend hero double hero friend
hero hero hero hero hero hero hero hero hero hero
friend friend hero double hero hero hero double hero friend
friend hero hero hero friend hero""".split()
ANGLES = ("face", "side", "low", "high")
# May trong phong: (vi tri, diem nhin). Nhin qua vai ra cua so that.
WINDOW_CAMS = (
    ([441, 6.4, 8.2], [455, 5.2, 4]),
    ([440, 6.2, 1.8], [455, 5.2, 6]),
    ([441, 6.6, 8.6], [455, 5.0, 4]),
    ([439, 6.4, 2.4], [455, 5.2, 5.5]),
)
FACE_CAM = ([447.6, 6.2, 9.8], [446.6, 4.8, 5])  # tu cua so quay lai mat hero
FACE_ROWS = ("17", "21")
# Câu có bóng áo đỏ: đứng ở cửa sổ, sau lưng hero, hoặc trước mặt hero. Câu khác thì ẩn.
DOUBLE_WINDOW = ("12", "13", "37", "38")
DOUBLE_BEHIND = ("18", "36")
DOUBLE_FRONT = ("33", "34", "35")
FRONT_POS = [474, 3, 180]
ROW_PROPS = {"2": "vali", "43": "vali", "9": "key", "23": "key", "24": "key", "25": "key",
             "26": "key keyhand", "41": "loose"}
for n in (27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 39, 42, 46):
    ROW_PROPS[str(n)] = "chain"
KEY_CAM = ([475.0, 3.4, 2.4], [474, 2.2, 9])
CUSTOM_CAMS = {
    "9": KEY_CAM,
    "23": KEY_CAM,
    "26": ([480.5, 4.4, 6.5], [474, 2.8, 9.3]),  # cúi nhặt, quay ngang
    "33": ([476.8, 6.2, 15], [473.6, 4.0, 4]),   # qua vai hero nhìn bóng
    "35": ([476.8, 6.2, 15], [473.6, 4.0, 4]),
}


def rows(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[0].isdigit():
            yield cells


def build(path):
    table = list(rows(path))
    if len(table) != len(CAST):
        raise ValueError(f"Cần cập nhật phân vai cho {len(table)} câu")
    hidden = [200, 200, 0]
    home = {"hero": LOCATIONS["phố"]["hero"], "friend": LOCATIONS["hiên nhà"]["friend"],
            "double": hidden}
    shots, events, moves = [], [], []
    positions = dict(home)
    for index, (number, sentence, location, action, emotion, time) in enumerate(table):
        actor = CAST[index]
        anchor = " ".join(sentence.split()[:5])
        indoors = location == "trong nhà có cửa sổ"
        target = list(LOCATIONS[location][actor])
        if number in DOUBLE_WINDOW:
            positions["double"] = list(LOCATIONS["trong nhà có cửa sổ"]["double"])
        elif number in DOUBLE_BEHIND:
            positions["double"] = list(LOCATIONS["phố"]["double"])
        elif number in DOUBLE_FRONT:
            positions["double"] = list(FRONT_POS)
        else:
            positions["double"] = hidden
        if actor == "double":
            target = list(positions["double"])
        start = None
        if action == "đi":
            x, z, yaw = target
            a = math.radians(yaw)
            step = 1.2 if location == "hiên nhà" else 2  # hiên hẹp, không lùi vào tường
            start = [round(x + step * math.sin(a), 2), round(z + step * math.cos(a), 2), yaw]
            if location == "trạm xe buýt":  # đi dọc vỉa hè, tránh ghế
                start = [x, z - 2.4, -180]
            if number == "38":  # đi về phía cửa sổ
                start, target = list(target), [x - 6, z, yaw]
        positions[actor] = target
        shot = {"at": anchor, "light": {"ngày": "day", "đêm": "night"}[time],
                **{who: list(pos) for who, pos in positions.items()}}
        if indoors:
            pos, look = FACE_CAM if number in FACE_ROWS else WINDOW_CAMS[index % 4]
            shot.update(cam=[pos, look],
                        to=[[p + (q - p) * 0.06 for p, q in zip(pos, look)], look])
        elif number in CUSTOM_CAMS:
            pos, look = CUSTOM_CAMS[number]
            shot.update(cam=[pos, look], to=[pos, look])
        else:
            shot.update(angle=ANGLES[index % len(ANGLES)], who=actor)
        if number in ROW_PROPS:
            shot["props"] = ROW_PROPS[number]
        shots.append(shot)
        event = {"at": anchor, "who": actor, "pose": ACTION[action], "face": "creepy" if actor == "double" else FACE[emotion]}
        if action != "đứng":
            event["hold"] = 1.5
        events.append(event)
        if start:
            dur = 1.8 if number == "38" else 1.2
            moves.append({"at": anchor, "who": actor, "dur": dur, "from": start, "to": target})
    return {"home": home, "shots": shots, "events": events, "moves": moves}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "story/kich_ban.md")
    parser.add_argument("--output", type=Path, default=ROOT / "story/story_denpho.json")
    args = parser.parse_args()
    data = apply_opening(apply_follow(build(args.input), list(rows(args.input))))
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã tạo {args.output}: {len(data['shots'])} cảnh, {len(data['events'])} sự kiện, {len(data['moves'])} di chuyển")
