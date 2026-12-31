"""Render a reviewed edit list as a vertical reel and optional SRT captions."""

import subprocess
from pathlib import Path

from .core import Cut, Media, validate


def _timestamp(frame: int, media: Media) -> str:
    seconds, ms = divmod(round(frame * 1000 / media.fps), 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def subtitles(media: Media, cuts: list[Cut]) -> str:
    """Retime one optional caption per cut, using cumulative frame boundaries."""
    validate(cuts, media)
    cues = []
    offset = 0
    for cut in cuts:
        end = offset + cut.end - cut.start
        if cut.text.strip():
            timing = f"{_timestamp(offset, media)} --> {_timestamp(end, media)}"
            cues.append(f"{len(cues) + 1}\n{timing}\n{cut.text.strip()}\n\n")
        offset = end
    return "".join(cues)


def render(source: Path, media: Media, cuts: list[Cut], target: Path) -> None:
    """Export ordered half-open frame ranges from a local, validated CFR source."""
    validate(cuts, media)
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    path = str(source.resolve(strict=True))
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
    filters = []
    offset = 0
    for i, cut in enumerate(cuts):
        # Separate seeks allow arbitrary ordering without buffering intervening footage.
        start_us = cut.start * 1_000_000 // media.fps
        frames = cut.end - cut.start
        args += ["-protocol_whitelist", "file", "-format_whitelist", "mov",
                 "-threads", "1", "-ss", f"{start_us}us", "-i", path]
        filters.append(f"[{i}:v:0]trim=end_frame={frames},setpts=PTS-STARTPTS[v{i}]")
        if media.channels:
            rate = media.sample_rate / media.fps
            samples = round((offset + frames) * rate) - round(offset * rate)
            filters.append(
                f"[{i}:a:0]apad=whole_len={samples},atrim=end_sample={samples},"
                f"asetpts=N/SR/TB[a{i}]"
            )
        offset += frames

    n = len(cuts)
    video = "".join(f"[v{i}]" for i in range(n))
    filters.append(
        f"{video}concat=n={n}:v=1:a=0,settb=expr=1/({media.fps}),setpts=N,"
        "scale=540:960:force_original_aspect_ratio=increase,crop=540:960,setsar=1[v]"
    )
    if media.channels:
        audio = "".join(f"[a{i}]" for i in range(n))
        filters.append(f"{audio}concat=n={n}:v=0:a=1[a]")
    args += ["-filter_complex", ";".join(filters), "-map", "[v]",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(media.fps)]
    if media.channels:
        args += ["-map", "[a]", "-c:a", "aac"]
    args += ["-map_metadata", "-1", "-map_metadata:s", "-1", "-map_chapters", "-1",
             "-movflags", "+faststart", "-f", "mp4", str(target.absolute())]
    result = subprocess.run(args, stderr=subprocess.PIPE, text=True)
    if result.returncode:
        raise RuntimeError(f"FFmpeg export failed: {result.stderr.strip()}")
