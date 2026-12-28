"""Tạo ảnh bìa dọc từ một ảnh bằng FFmpeg."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unicodedata


def wrap_title(title):
    """Chia tiêu đề thành tối đa hai dòng cân đối."""
    def width(word):
        total = 0.0
        for char in unicodedata.normalize("NFD", word):
            if unicodedata.combining(char):
                continue
            if char in " ilI.,:!|'":
                total += 0.35
            elif char in "MWmw@%":
                total += 1.05
            elif char.isupper():
                total += 0.78
            else:
                total += 0.65
        return total

    words = title.split()
    if len(words) == 2:
        lines = [" ".join(words)]
    else:
        splits = [(" ".join(words[:i]), " ".join(words[i:]))
                  for i in range(1, len(words))]
        lines = min(splits, key=lambda pair: max(width(s) for s in pair))
    return lines, max(width(line) for line in lines)


def default_font():
    """Ưu tiên Roboto Bold trong thư mục font Windows."""
    folders = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"]
    if os.environ.get("LOCALAPPDATA"):
        folders.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts")
    for folder in folders:
        if folder.is_dir():
            for path in sorted(folder.iterdir()):
                name = path.stem.lower().replace(" ", "").replace("-", "").replace("_", "")
                if name == "robotobold" and path.suffix.lower() in (".ttf", ".otf"):
                    return path
    return folders[0] / "arialbd.ttf"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Ảnh đầu vào")
    parser.add_argument("output", type=Path, help="Ảnh bìa PNG hoặc JPG")
    parser.add_argument("--title", required=True, help="Tiêu đề tiếng Việt")
    parser.add_argument("--font", type=Path, help="Đường dẫn font đậm hỗ trợ tiếng Việt")
    parser.add_argument("--overwrite", action="store_true", help="Ghi đè ảnh đầu ra")
    args = parser.parse_args()
    source, output = args.input.resolve(), args.output.resolve()
    title = unicodedata.normalize("NFC", args.title).strip()
    if not source.is_file():
        parser.error(f"Không tìm thấy ảnh: {source}")
    if source == output:
        parser.error("Ảnh đầu ra phải khác ảnh đầu vào.")
    if not 2 <= len(title.split()) <= 4:
        parser.error("Tiêu đề cần từ 2 đến 4 từ.")
    if output.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        parser.error("Đầu ra phải là PNG hoặc JPG.")
    font = args.font or default_font()
    if not font.is_file():
        parser.error("Không tìm thấy font. Hãy truyền --font tới font đậm hỗ trợ tiếng Việt.")

    lines, widest = wrap_title(title)
    # Giới hạn cả chiều rộng và chiều cao vùng tiêu đề.
    size = max(1, min(220, int(900 / widest), int(400 / (1.45 * len(lines)))))
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        shutil.copyfile(font, work / "font.ttf")
        (work / "title.txt").write_text("\n".join(lines), encoding="utf-8")
        filters = (
            "scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,setsar=1,"
            f"drawtext=fontfile=font.ttf:textfile=title.txt:expansion=none:"
            f"fontsize={size}:fontcolor=white:borderw=8:bordercolor=black:"
            "line_spacing=12:text_align=center:x=(w-text_w)/2:y=1344-text_h/2"
        )
        subprocess.run([
            "ffmpeg", "-hide_banner", "-v", "error", "-y" if args.overwrite else "-n",
            "-i", str(source), "-vf", filters, "-frames:v", "1", "-update", "1",
            str(output),
        ], cwd=work, check=True)
    print(f"Đã xuất {output} (1080x1920)")


if __name__ == "__main__":
    main()
