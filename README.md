# Roblox In This Town

> Hướng hiện tại: render bằng Blender, xem AGENTS.md. Hướng dẫn Studio bên dưới là cũ.


Chạy tại thư mục repo trên Windows. Chuẩn bị `audio/voice.wav`, `script.txt`, `story.json`, Python 3.13, ffmpeg/ffprobe và môi trường phụ đề `.venv-sub`. Các bước render cần đúng một cửa sổ Roblox Studio mở và kết nối MCP.

```powershell
# Tạo lại mốc từ khi đổi giọng đọc (cần faster-whisper)
.\.venv-sub\Scripts\python.exe words.py
# Kiểm tra neo kịch bản và timeline
py -3.13 timeline.py
# Xem trước các góc quay (tùy chọn)
py -3.13 shot.py
# Render clip.mp4
py -3.13 film.py
# Nếu render bị gián đoạn, chạy tiếp bằng lệnh này
py -3.13 film.py resume
# Ghép phụ đề và giọng đọc thành final_test.mp4
.\.venv-sub\Scripts\python.exe subtitles.py
# Kiểm tra video và âm thanh
py -3.13 qc.py
```

Giữ `audio/words.json` nếu mốc từ hiện tại đã khớp giọng đọc. `check.py` nhận các mốc giây để chụp kiểm tra, còn `walkcheck.py` kiểm tra các đoạn đi bộ. Cả hai đều điều khiển Studio.

Nếu không có lệnh `py`, dùng `.\.venv-sub\Scripts\python.exe` thay cho `py -3.13`. QC yêu cầu 1080x1920, 30 fps, lệch thời lượng tối đa 0,1 giây, âm lượng −14 ±2 LUFS và đỉnh tối đa −1 dBTP. QC báo đoạn đen từ 0,1 giây và đứng hình trên 2 giây. Mã thoát khác 0 khi có lỗi.

## Kịch bản Đèn phố

```powershell
.\.venv-sub\Scripts\python.exe build_story.py
.\.venv-sub\Scripts\python.exe timeline.py --story story/story_denpho.json --script story/giong_doc.txt
```

Khi chưa có `words.json` cạnh tệp kịch bản, timeline ước tính 4 từ/giây. Dùng `--words` để chỉ định mốc thật. Tọa độ nằm trong `locations.py`; hiên, cửa sổ và trạm xe còn tạm. Khi cần chọn kịch bản cho các lệnh render, đặt `ITT_STORY`, `ITT_SCRIPT` và `ITT_WORDS` trong môi trường PowerShell.

## Bộ giọng Đèn phố

Thêm `--preset denpho` cho từng lệnh. Mặc định vẫn dùng bộ cũ.

```powershell
.\.venv-sub\Scripts\python.exe words.py --preset denpho
.\.venv-sub\Scripts\python.exe timeline.py --preset denpho
.\.venv-sub\Scripts\python.exe shot.py --preset denpho
.\.venv-sub\Scripts\python.exe film.py --preset denpho
.\.venv-sub\Scripts\python.exe subtitles.py --preset denpho
.\.venv-sub\Scripts\python.exe qc.py --preset denpho
```

Bộ này dùng `audio/voice_denpho_final.wav` và xuất `audio/words_denpho.json`, `clip_denpho.mp4`, `final_denpho.mp4`. Hai lệnh `shot.py` và `film.py` điều khiển Studio.
