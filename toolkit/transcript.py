"""Import local captions or transcribe speech offline with whisper.cpp."""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from .core import Cut, Media


def from_srt(data: str, media: Media) -> list[Cut]:
    def frame(stamp: str) -> int:
        match = re.fullmatch(r"(\d+):([0-5]\d):([0-5]\d),(\d{3})", stamp)
        if not match:
            raise ValueError(f"Invalid SRT timestamp: {stamp!r}")
        h, m, s, ms = map(int, match.groups())
        return round(((h * 3600 + m * 60 + s) * 1000 + ms) * media.fps / 1000)

    cuts = []
    for index, block in enumerate(re.split(r"\n[ \t]*\n+", data.lstrip("\ufeff").strip().replace("\r\n", "\n")), 1):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].isdigit() or lines[1].count("-->") != 1:
            raise ValueError(f"Expected a numbered SRT cue at block {index}.")
        start, end = (frame(t.strip()) for t in lines[1].split("-->"))
        if not 0 <= start < end <= media.frames:
            raise ValueError(f"Check cue {index}. It must span at least one frame inside the video.")
        cuts.append(Cut(start, end, " ".join(" ".join(lines[2:]).split())))
    return cuts


def transcribe(source: Path, model: Path, out: Path) -> Path:
    if not model.is_file():
        raise ValueError("Supply a local whisper.cpp model with --model or WHISPER_MODEL.")
    with TemporaryDirectory(dir=out) as staging:
        wav = str(Path(staging).resolve() / "audio.wav")
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
            "-format_whitelist", "mov", "-i", str(source.resolve()), "-map", "0:a:0",
            "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav,
        ], check=True)
        subprocess.run([
            "whisper-cli", "-m", str(model.resolve()), "-f", wav, "-l", "auto", "-ng",
            "-osrt", "-of", str(out.resolve() / "transcript"),
        ], stdout=subprocess.DEVNULL, check=True)
    return out / "transcript.srt"
