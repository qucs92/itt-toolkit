"""Tọa độ [x, z, góc quay] dùng cho cảnh Đèn phố.

Hiên, cửa sổ và trạm xe là vị trí tạm. Thay tại đây khi dựng địa điểm thật.
"""
LOCATIONS = {
    "phố": {
        "hero": [9, 10, 0], "friend": [7, 12, 0], "double": [11, 16, 0],
    },
    "hiên nhà": {  # Tạm
        "hero": [4.8, 16, 90], "friend": [4.2, 17.5, -90], "double": [4.8, 18, 90],
    },
    "trong nhà có cửa sổ": {  # Tạm
        "hero": [5.5, 16, 90], "friend": [4.5, 18, -90], "double": [6.5, 16, 90],
    },
    "trạm xe buýt": {  # Tạm
        "hero": [13.5, 32, 0], "friend": [12, 33, 0], "double": [10, 34, 0],
    },
}
