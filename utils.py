import sys
from pathlib import Path

def get_ffmpeg_path():
    if getattr(sys, "frozen", False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent

    executable = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"

    return str(base_path / executable)
