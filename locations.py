"""Tọa độ [x, z, góc quay] và độ cao sàn của workspace.ITT_Models (đo từ Studio).

yaw 0 nhìn về -Z, -90 nhìn +X, 90 nhìn -X.
"""
LOCATIONS = {
    "phố": {"hero": [474, 10, 0], "friend": [469, 12, 0], "double": [478, 16, 0]},
    "hiên nhà": {"hero": [449.8, -11, -90], "friend": [455.2, -8, 90], "double": [454, -14, -90]},
    # double đứng ngoài đường, nhìn vào cửa sổ
    "trong nhà có cửa sổ": {"hero": [446, 5, -90], "friend": [446, 8, -90], "double": [470, 5, 90]},
    "trạm xe buýt": {"hero": [460, 25, -90], "friend": [460, 29, -90], "double": [472, 27, 90]},
}

# (x0, x1, z0, z1, mặt sàn Y); vùng đứng trước được ưu tiên
FLOORS = (
    (447.8, 457.2, -20.2, -1.8, 1.6),  # hiên
    (434.8, 449.2, -1.2, 11.2, 1.6),   # phòng
    (455, 462, 19.5, 32.5, 1.0),       # trạm xe
    (464, 488, -180, 180, 0.7),        # đường
    (444, 464, -180, 180, 0.9),        # vỉa hè tây
    (488, 504, -180, 180, 0.9),        # vỉa hè đông
)


def floor_y(x, z):
    return next((y for x0, x1, z0, z1, y in FLOORS if x0 <= x <= x1 and z0 <= z <= z1), 0.0)
