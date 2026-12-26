# Roblox In This Town

Chạy tại thư mục repo trên Windows. Chuẩn bị `audio/voice.wav`, `script.txt`, `story.json`, Python 3.13, ffmpeg/ffprobe và môi trường phụ đề `.venv-sub`. Các bước render cần đúng một cửa sổ Roblox Studio mở và kết nối MCP.

```powershell
# Tạo lại mốc từ khi đổi giọng đọc (cần faster-whisper)
py -3.13 words.py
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
```

Giữ `audio/words.json` nếu mốc từ hiện tại đã khớp giọng đọc. `check.py` nhận các mốc giây để chụp kiểm tra, còn `walkcheck.py` kiểm tra các đoạn đi bộ. Cả hai đều điều khiển Studio.
