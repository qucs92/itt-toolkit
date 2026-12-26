"""Tạo story JSON từ bảng kịch bản Đèn phố."""
import argparse
import json
import math
from pathlib import Path

from locations import LOCATIONS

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
        target = list(LOCATIONS[location][actor])
        positions[actor] = target
        # Bóng áo đỏ xuất hiện ngoài phố khi Hero nhìn qua cửa sổ ở câu 12.
        if number == "12":
            positions["double"] = list(LOCATIONS["phố"]["double"])
        shot = {"at": anchor, "light": {"ngày": "day", "đêm": "night"}[time],
                **{who: list(pos) for who, pos in positions.items()}}
        if location == "trong nhà có cửa sổ":
            x, z, _ = target
            dx = (-4, -3, 3, -5)[index % 4]
            cam = [[x + dx, 5.2, z - 3], [x, 3.8, z]]
            shot.update(window=True, cam=cam,
                        to=[[x + dx * 0.93, 5.1, z - 2.8], [x, 3.8, z]])
        else:
            shot.update(angle=ANGLES[index % len(ANGLES)], who=actor)
        shots.append(shot)
        event = {"at": anchor, "who": actor, "pose": ACTION[action], "face": FACE[emotion]}
        if action != "đứng":
            event["hold"] = 1.5
        events.append(event)
        if action == "đi":
            start = [target[0], target[1] + 2.4, target[2]]
            moves.append({"at": anchor, "who": actor, "dur": 1.2, "from": start, "to": target})
    return {"home": home, "shots": shots, "events": events, "moves": moves}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "story/kich_ban.md")
    parser.add_argument("--output", type=Path, default=ROOT / "story/story_denpho.json")
    args = parser.parse_args()
    data = build(args.input)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã tạo {args.output}: {len(data['shots'])} cảnh, {len(data['events'])} sự kiện, {len(data['moves'])} di chuyển")
