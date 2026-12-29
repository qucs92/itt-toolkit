# anim.py: ham thuan sample(kind, t) noi suy goc khop R6 tu anim_keys.json.
# Khong goi Studio. Ten khop theo Motor6D trong rig.py.
import json, math
from pathlib import Path

# Spring easing adapted from bounce/core/ease.py (keyed, soft preset):
# https://github.com/CocajolaOffical/town-story-engine
# MIT License
# Copyright (c) 2026 Town Story Engine contributors
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

DEFAULT_PATH = Path(__file__).resolve().parent / "anim_keys.json"

# Map ten Pose R6 (Part1 trong KeyframeSequence) -> ten Motor6D trong rig.py.
# Goc tra ve la goc Euler YXZ (do) cua Pose.CFrame (he toa do Transform: C0_rest * Transform).
JOINT_MAP = {
    "Torso": "RootJoint",
    "Head": "Neck",
    "Right Arm": "Right Shoulder",
    "Left Arm": "Left Shoulder",
    "Right Leg": "Right Hip",
    "Left Leg": "Left Hip",
}

_CACHE = {}


def _normalize(q):
    w, x, y, z = q
    n = math.sqrt(w * w + x * x + y * y + z * z)
    if n < 1e-12:
        return (1.0, 0.0, 0.0, 0.0)
    return (w / n, x / n, y / n, z / n)


def _mat_to_quat(m):
    """Ma tran xoay 3x3 row-major (cf[3:12]) -> quaternion don vi (w, x, y, z)."""
    r00, r01, r02, r10, r11, r12, r20, r21, r22 = m
    tr = r00 + r11 + r22
    if tr > 0.0:
        s = math.sqrt(tr + 1.0) * 2.0
        q = (0.25 * s, (r21 - r12) / s, (r02 - r20) / s, (r10 - r01) / s)
    elif r00 > r11 and r00 > r22:
        s = math.sqrt(1.0 + r00 - r11 - r22) * 2.0
        q = ((r21 - r12) / s, 0.25 * s, (r01 + r10) / s, (r02 + r20) / s)
    elif r11 > r22:
        s = math.sqrt(1.0 + r11 - r00 - r22) * 2.0
        q = ((r02 - r20) / s, (r01 + r10) / s, 0.25 * s, (r12 + r21) / s)
    else:
        s = math.sqrt(1.0 + r22 - r00 - r11) * 2.0
        q = ((r10 - r01) / s, (r02 + r20) / s, (r12 + r21) / s, 0.25 * s)
    return _normalize(q)


def _euler_yxz_to_quat(rx_deg, ry_deg, rz_deg):
    """Euler YXZ (do) -> quaternion (w, x, y, z), khop CFrame.fromEulerAnglesYXZ."""
    hx = math.radians(rx_deg) * 0.5
    hy = math.radians(ry_deg) * 0.5
    hz = math.radians(rz_deg) * 0.5
    cx, sx = math.cos(hx), math.sin(hx)
    cy, sy = math.cos(hy), math.sin(hy)
    cz, sz = math.cos(hz), math.sin(hz)
    # q = qy * qx * qz
    w = cy * cx * cz + sy * sx * sz
    x = cy * sx * cz + sy * cx * sz
    y = sy * cx * cz - cy * sx * sz
    z = cy * cx * sz - sy * sx * cz
    return _normalize((w, x, y, z))


def _quat_to_euler_yxz(q):
    """Quaternion (w, x, y, z) -> (rx, ry, rz) theo do, khop CFrame:ToEulerAnglesYXZ."""
    w, x, y, z = _normalize(q)
    r00 = 1.0 - 2.0 * (y * y + z * z)
    r02 = 2.0 * (x * z + w * y)
    r10 = 2.0 * (x * y + w * z)
    r11 = 1.0 - 2.0 * (x * x + z * z)
    r12 = 2.0 * (y * z - w * x)
    r20 = 2.0 * (x * z - w * y)
    r22 = 1.0 - 2.0 * (x * x + y * y)
    sx = max(-1.0, min(1.0, -r12))
    rx = math.asin(sx)
    if abs(sx) < 1.0 - 1e-6:
        ry = math.atan2(r02, r22)
        rz = math.atan2(r10, r11)
    else:
        ry = math.atan2(-r20, r00)
        rz = 0.0
    return (math.degrees(rx), math.degrees(ry), math.degrees(rz))


def _slerp(q0, q1, u):
    w0, x0, y0, z0 = q0
    w1, x1, y1, z1 = q1
    dot = w0 * w1 + x0 * x1 + y0 * y1 + z0 * z1
    if dot < 0.0:
        w1, x1, y1, z1 = -w1, -x1, -y1, -z1
        dot = -dot
    if dot > 0.9995:
        return _normalize((
            w0 + (w1 - w0) * u,
            x0 + (x1 - x0) * u,
            y0 + (y1 - y0) * u,
            z0 + (z1 - z0) * u,
        ))
    theta = math.acos(max(-1.0, min(1.0, dot)))
    sin_t = math.sin(theta)
    s0 = math.sin((1.0 - u) * theta) / sin_t
    s1 = math.sin(u * theta) / sin_t
    return (s0 * w0 + s1 * w1, s0 * x0 + s1 * x1, s0 * y0 + s1 * y1, s0 * z0 + s1 * z1)


def _spring_alpha(u):
    """Lò xo nhẹ theo các điểm vượt đích và hồi về, với vận tốc 0 ở mỗi điểm."""
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    # Giảm biên độ so với preset soft để hạn chế rung đầu và khớp.
    points = ((0.0, 0.0), (0.20, -0.03), (0.60, 1.05),
              (0.80, 0.985), (1.0, 1.0))
    for (a, va), (b, vb) in zip(points, points[1:]):
        if u <= b:
            phase = (u - a) / (b - a)
            blend = 0.5 - 0.5 * math.cos(math.pi * phase)
            return va + (vb - va) * blend
    return 1.0


def _ease_alpha(u, style, direction, spring=False):
    u = max(0.0, min(1.0, u))
    if style == "Constant":
        return 0.0 if u < 1.0 else 1.0
    if spring:
        return _spring_alpha(u)
    if style in ("Cubic", "CubicV2"):
        if direction == "In":
            # Trong Roblox PoseEasingDirection, In la dao nguoc (cham dan ve cuoi)
            return 1.0 - (1.0 - u) ** 3
        if direction == "InOut":
            return 4.0 * u ** 3 if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) * 0.5
        return u ** 3
    return u


def _pose_quat(pose):
    if "cf" in pose and len(pose["cf"]) == 12:
        return _mat_to_quat(pose["cf"][3:12])
    rx, ry, rz = pose["deg"]
    return _euler_yxz_to_quat(rx, ry, rz)


def _load(path):
    p = Path(path).resolve()
    key = (str(p), p.stat().st_mtime_ns)
    if key not in _CACHE:
        _CACHE.clear()
        _CACHE[key] = json.loads(p.read_text(encoding="utf-8-sig"))
    return _CACHE[key]


def _track(anim, part_name):
    items = []
    for kf in anim.get("keyframes", []):
        pose = kf.get("poses", {}).get(part_name)
        if not pose or pose.get("weight", 1.0) <= 0:
            continue
        items.append((
            float(kf["time"]),
            _pose_quat(pose),
            pose.get("easing", "Linear"),
            pose.get("direction", "Out"),
        ))
    items.sort(key=lambda x: x[0])
    return items


def _interp_track(track, t, length, loop, spring=False):
    if len(track) == 1:
        return track[0][1]
    if loop and length > 0.0:
        tt = t % length
        if tt < track[0][0]:
            t0, q0, style, direction = track[-1]
            t1, q1, _, _ = track[0]
            span = (t1 + length) - t0
            u = (tt + length - t0) / span if span > 1e-9 else 0.0
            return _slerp(q0, q1, _ease_alpha(u, style, direction, spring))
        if tt >= track[-1][0]:
            t0, q0, style, direction = track[-1]
            t1, q1, _, _ = track[0]
            span = (t1 + length) - t0
            u = (tt - t0) / span if span > 1e-9 else 0.0
            return _slerp(q0, q1, _ease_alpha(u, style, direction, spring))
    else:
        if t <= track[0][0]:
            return track[0][1]
        if t >= track[-1][0]:
            return track[-1][1]
        tt = t
    for (t0, q0, style, direction), (t1, q1, _, _) in zip(track, track[1:]):
        if t0 <= tt <= t1:
            span = t1 - t0
            u = (tt - t0) / span if span > 1e-9 else 0.0
            return _slerp(q0, q1, _ease_alpha(u, style, direction, spring))
    return track[-1][1]


def sample(kind, t, *, data=None, path=DEFAULT_PATH, spring=False):
    """Ham thuan: noi suy goc Euler YXZ (do) tung khop theo ten Motor6D trong rig.py.

    Tra ve dict: {"RootJoint": (rx, ry, rz), "Neck": (...), "Right Shoulder": (...), ...}
    Chi gom cac khop co keyframe (weight > 0) trong animation `kind`.
    Dat spring=True de bat easing lo xo. Mac dinh dung easing cua Roblox.
    """
    source = data if data is not None else _load(path)
    anim = source[kind]
    kfs = anim.get("keyframes", [])
    length = float(anim.get("length", max((float(k["time"]) for k in kfs), default=0.0)))
    loop = bool(anim.get("loop", True))
    out = {}
    for part_name, joint_name in JOINT_MAP.items():
        track = _track(anim, part_name)
        if not track:
            continue
        q = _interp_track(track, float(t), length, loop, spring)
        out[joint_name] = _quat_to_euler_yxz(q)
    return out
