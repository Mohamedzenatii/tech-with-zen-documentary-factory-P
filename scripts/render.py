#!/usr/bin/env python3
"""Render a 15-second Arabic vertical video from an Agnes clip using Piper + FFmpeg."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "output"
MODELS = ROOT / "models"

VIDEO = ASSETS / "agnes_scene.mp4"
SCRIPT = ROOT / "script.txt"
VOICE = MODELS / os.getenv("PIPER_MODEL", "ar_JO-kareem-medium.onnx")
VOICE_WAV = OUTPUT / "voice.wav"
SRT = OUTPUT / "captions.srt"
FINAL = OUTPUT / "tech_with_zen_v1.mp4"
MUSIC = ASSETS / "music.mp3"
DURATION = 15
WIDTH, HEIGHT = 1080, 1920
FIT_MODE = os.getenv("FIT_MODE", "crop").lower()

def run(cmd, *, input_text=None):
    print("+", " ".join(map(str, cmd)))
    subprocess.run(cmd, input=input_text, text=True, check=True)

def require_file(path, hint):
    if not path.is_file():
        raise FileNotFoundError(f"Missing {path}\n{hint}")

def make_voice(text):
    require_file(VOICE, f"Download Piper model and config: {VOICE} and {VOICE}.json")
    run(["piper", "--model", str(VOICE), "--output_file", str(VOICE_WAV)], input_text=text)

def make_srt(text):
    caption = text.replace("\n", " ").strip()
    SRT.write_text(f"1\n00:00:00,300 --> 00:00:14,700\n{caption}\n", encoding="utf-8")

def render():
    require_file(VIDEO, "Put the Agnes-generated video at assets/agnes_scene.mp4")
    require_file(SCRIPT, "Create script.txt with Arabic narration.")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    text = SCRIPT.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError("script.txt is empty")
    make_voice(text)
    make_srt(text)

    subtitle_filter = f"subtitles={SRT.as_posix()}"
    if FIT_MODE == "pad":
        vf = (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
            f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black,"
            f"setsar=1,fps=30,{subtitle_filter}"
        )
    else:
        vf = (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},setsar=1,fps=30,{subtitle_filter}"
        )

    base = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(VIDEO), "-i", str(VOICE_WAV)]
    if MUSIC.is_file():
        cmd = base + [
            "-stream_loop", "-1", "-i", str(MUSIC),
            "-filter_complex",
            "[1:a]volume=1.0[voice];[2:a]volume=0.12[music];"
            "[voice][music]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v:0", "-map", "[aout]"
        ]
    else:
        cmd = base + ["-map", "0:v:0", "-map", "1:a:0"]

    cmd += [
        "-vf", vf, "-t", str(DURATION), "-r", "30",
        "-c:v", "libx264", "-preset", "medium", "-crf", "21",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", str(FINAL)
    ]
    run(cmd)
    print(f"\nDONE: {FINAL}")

if __name__ == "__main__":
    try:
        render()
    except (FileNotFoundError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
