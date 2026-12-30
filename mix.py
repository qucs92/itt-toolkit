"""Mix narration and optional background audio and timed sound effects.

Example cues.json (volume is linear gain, 1.0 is unity):
[
  {"seconds": 1.25, "file": "sfx/door.mp3", "volume": 0.4},
  {"seconds": 4.0, "file": "sfx/steps.wav", "volume": 0.25}
]
Relative sound paths are resolved from the cues.json directory.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path


def duration(path):
    value = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], text=True).strip()
    result = float(value)
    if not math.isfinite(result) or result <= 0:
        raise ValueError(f"Invalid duration: {path}")
    return result


def loudnorm_args(path, target=-14):
    """Measure first, then construct a second-pass loudness filter."""
    base = f"loudnorm=I={target}:TP=-1.8:LRA=11"
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
         "-af", base + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    match = re.search(r'\{\s*"input_i".*?\}', p.stderr, re.S)
    if not match:
        raise ValueError("Cannot read loudnorm measurement")
    data = json.loads(match.group())
    keys = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
    if not all(math.isfinite(float(data[k])) for k in keys):
        raise ValueError("Audio has no measurable loudness")
    return (base + f":measured_I={data['input_i']}:measured_TP={data['input_tp']}"
            f":measured_LRA={data['input_lra']}:measured_thresh={data['input_thresh']}"
            f":offset={data['target_offset']}:linear=true")


def read_cues(path, length):
    if not path:
        return []
    path = Path(path).resolve()
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, list):
        raise ValueError("Cues must be a JSON array")
    cues = []
    for i, cue in enumerate(data):
        t, volume = float(cue["seconds"]), float(cue["volume"])
        sound = (path.parent / cue["file"]).resolve()
        if not math.isfinite(t) or not 0 <= t < length:
            raise ValueError(f"Cue {i}: seconds must be within the voice duration")
        if not math.isfinite(volume) or not 0 <= volume <= 1:
            raise ValueError(f"Cue {i}: volume must be between 0 and 1")
        if not sound.is_file():
            raise FileNotFoundError(sound)
        cues.append((t, sound, volume))
    return cues


def mix(voice, out, music=None, music_volume=0.1, cues=None):
    voice, out = Path(voice).resolve(), Path(out).resolve()
    if voice == out or (music and Path(music).resolve() == out):
        raise ValueError("Output must differ from inputs")
    if not 0 <= music_volume <= 1:
        raise ValueError("Music volume must be between 0 and 1")
    out.parent.mkdir(parents=True, exist_ok=True)
    length = duration(voice)
    effects = read_cues(cues, length)
    if any(sound == out for _, sound, _ in effects) or (cues and Path(cues).resolve() == out):
        raise ValueError("Output must differ from cue inputs")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-v", "error", "-i", str(voice)]
    filters = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[voice]"]
    backgrounds = []
    index = 1
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(Path(music).resolve())]
        filters.append(f"[{index}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                   f"atrim=duration={length},asetpts=PTS-STARTPTS,volume={music_volume},"
                   f"afade=t=in:d={min(1, length)},"
                   f"afade=t=out:st={max(0, length-2.5)}:d={min(2.5, length)}[music]")
        backgrounds.append("[music]")
        index += 1
    for n, (t, sound, volume) in enumerate(effects):
        cmd += ["-i", str(sound)]
        ms = round(t * 1000)
        filters.append(f"[{index}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                       f"atrim=duration={length-t},asetpts=PTS-STARTPTS,"
                       f"volume={volume},adelay={ms}|{ms}[fx{n}]")
        backgrounds.append(f"[fx{n}]")
        index += 1
    if backgrounds:
        if len(backgrounds) == 1:
            filters.append(f"{backgrounds[0]}apad[bg]")
        else:
            filters.append("".join(backgrounds) +
                           f"amix=inputs={len(backgrounds)}:duration=longest:normalize=0,apad[bg]")
        filters.append("[voice]asplit[main][key]")
        filters.append("[bg][key]sidechaincompress=threshold=0.04:ratio=2.5:attack=15:release=400[duck]")
        filters.append("[main][duck]amix=inputs=2:duration=first:normalize=0[mixed]")
    else:
        filters.append("[voice]anull[mixed]")
    filters.append("[mixed]alimiter=limit=0.95:level=disabled:latency=1[out]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "[out]"]
    subprocess.run(cmd + ["-t", str(length), "-ar", "48000", "-ac", "2",
                          "-c:a", "pcm_s16le", str(out)], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--voice", required=True, type=Path)
    p.add_argument("--music", type=Path)
    p.add_argument("--music-volume", type=float, default=0.1)
    p.add_argument("--cues", type=Path, help="JSON array of timed sound effects")
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    mix(a.voice, a.out, a.music, a.music_volume, a.cues)
    print("Wrote", a.out)


if __name__ == "__main__":
    main()
