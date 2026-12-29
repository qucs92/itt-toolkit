# follow.py: cau 8-46, may troi, moi cau cat lam 2 canh
# moi may: (vi tri may, diem nhin)
import math
FACE = ([448.8, 5.9, 9], [446, 5.2, 5])
OUT = ([439.5, 6.4, 2.2], [455, 5.2, 5.5])
PORCH = (([466, 7, -1], [456, 4.4, -9]), ([461.5, 6.5, 2.5], [458.3, 4.2, -8]),
         ([465, 8.5, 5], [457.5, 4.4, -9]))
STREET = (([469, 7.5, -3], [473, 4, 11]), ([472, 5.8, 2], [474, 4.4, 10]), ([484, 7, 2], [473, 4, 11]))
FRONT = (([484, 6.8, 6.5], [474, 4, 6.5]), ([476.2, 6, 9], [474, 4.5, 3]))
BEHIND = (([469, 6.8, 2], [475.5, 4.2, 13]), ([471.5, 6, 6], [477, 4.5, 15]))
FAR_DOUBLE = (([459, 6, 2], [470, 4.2, 5]), ([464, 5.6, 6.5], [470, 4.4, 5]))
BUS = (([471, 6.8, 20], [460, 4, 27]), ([465.5, 5.8, 22], [460, 4.4, 26]), ([468, 6.2, 35], [460, 4, 27]))
FEET = ([469.5, 3.6, 4.5], [474, 1.8, 10])
KEEP = ("9", "23", "26", "33", "35")  # can vat, qua vai: giu may cu


def drift(pos, look, side):
    end = [p + (q - p) * 0.09 for p, q in zip(pos, look)]
    end[0] += 0.35 * side
    end[2] += 0.35 * side
    return dict(cam=[pos, look], to=[end, look], glide=True)


def pick(number, place, i):
    n = int(number)
    if place == "trong nhà có cửa sổ":
        return (FACE, OUT)
    if place == "hiên nhà":
        return (PORCH[i % 3], PORCH[(i + 1) % 3])
    if place == "trạm xe buýt":
        return (BUS[i % 3], BUS[(i + 1) % 3])
    if number == "13":
        return FAR_DOUBLE
    if n in (33, 34, 35):
        return FRONT
    if n in (18, 36):
        return BEHIND
    if n in (27, 39):
        return (STREET[i % 3], FEET)
    return (STREET[i % 3], STREET[(i + 1) % 3])


def apply_follow(data, table):
    shots = data["shots"][:7]
    for i, (shot, row) in enumerate(zip(data["shots"][7:], table[7:])):
        number, sentence, place = row[0], row[1], row[2]
        words = sentence.split()
        first, second = pick(number, place, i)
        base = {k: v for k, v in shot.items() if k not in ("angle", "who", "cam", "to")}
        if place == "phố" and row[5] == "ngày":
            base["walkers"] = True
        if place == "phố" and number == "11":
            base["friend"] = [470, 13, -58]
        if place == "hiên nhà":
            base["friend"] = [455.5, -8, -125]
            if number not in ("40", "41", "45"):
                base["hero"] = [461, -8, 125]
                data["moves"] = [m for m in data["moves"]
                                 if not (m["at"] == shot["at"] and m["who"] == "hero")]
        if number in ("40", "41", "45"):  # ao vang mot minh: may nham vao anh ta
            first = ([464, 6.8, 0.5], [455.5, 4, -8])
            second = ([462, 6.4, -1.5], [455.5, 4.2, -8])
        if number in KEEP:
            first = tuple(shot["cam"])
        shots.append(dict(base, **drift(*first, 1)))
        second_shot = dict(base, at=" ".join(words[len(words) // 2:][:4]), **drift(*second, -1))
        if number == "32":
            # Shot 58: quay vai chỉ về cột đèn trên phố, tránh tay xuyên hero.
            x, z, _ = second_shot["friend"]
            yaw = math.degrees(math.atan2(-(474 - x), -(10 - z)))
            second_shot["friend"] = [x, z, round(yaw, 2)]
        shots.append(second_shot)
    data["shots"] = shots
    return data
