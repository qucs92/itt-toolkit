# Luật chung cho mọi AI agent (đọc trước khi làm)

## Dự án
Toolkit biến kịch bản + giọng đọc thành video Roblox "In this town..." 9:16, 1080x1920, dài 2-3 phút cho YouTube Shorts.
Tham khảo: https://github.com/laSenu/roblox-in-this-town. Chất lượng mục tiêu: ngang hoặc hơn clip viral (cắt 1,5-2 s, đầu gần như yên, động tác có chủ đích, phụ đề đậm chạy theo giọng).

## Vai trò
- QuocSieu: chủ dự án, chạy thử, duyệt hình.
- Claude (chat): manager, chia việc, viết prompt, review.
- Agent thực thi: chỉ làm đúng việc được giao trong `TASKS.md`.

## Môi trường
- Windows, PowerShell 5.1. Thư mục repo: `C:\AI\roblox-in-this-town\toolkit`.
- Chạy bằng `py -3.13`. Phụ đề dùng `.\.venv-sub\Scripts\python.exe`. Có ffmpeg.
- Nếu không có lệnh `py`, dùng `.\.venv-sub\Scripts\python.exe`.
- `audio\voice.wav` không nằm trong git.
- Studio điều khiển qua MCP (`studio.py`). Mở đúng 1 cửa sổ, không che.

## Code đang dùng
| File | Việc |
|---|---|
| `story.json`, `script.txt` | Kịch bản: cảnh, sự kiện, di chuyển, neo theo cụm từ |
| `words.py` -> `audio/words.json` | Mốc thời gian từng từ |
| `timeline.py` | `frame(t)` thuần, không gọi Studio |
| `rig.py` | Nhân vật R6 có khuỷu, gối; dáng |
| `town.py` | Dựng phố |
| `shot.py` | Đưa `frame(t)` vào Studio, chụp mỗi góc 1 ảnh -> `preview\shots.jpg` |
| `film.py` | Render `clip.mp4` (`resume` để chạy tiếp) |
| `subtitles.py` | Phụ đề và ghép tiếng -> `final_test.mp4` |
| `check.py`, `walkcheck.py` | Ảnh kiểm tại mốc giây, kiểm đi bộ |

File khác là đồ cũ, không dùng làm mẫu.

## Luật
1. Đọc code trước khi sửa. Không bịa API, file, asset ID.
2. Mỗi việc một nhánh git (`t<số>-<tên>`). Không push thẳng vào `main`; user merge sau khi duyệt.
3. Chỉ sửa file thuộc việc của mình.
4. Mỗi lúc chỉ MỘT agent được điều khiển Studio.
5. `frame(t)` phải thuần: cùng t cho cùng kết quả.
6. Không lip sync. Đầu không rời thân, không lắc liên tục. Tay chân không bị kéo dài khi gập.
7. Không thêm dịch vụ trả phí. Không commit mật khẩu, key, file âm thanh, video.
8. Chưa chạy thử thì nói là chưa chạy.
9. Xong việc: báo file đã sửa, lệnh đã chạy, output thật, điều còn chưa chắc.
