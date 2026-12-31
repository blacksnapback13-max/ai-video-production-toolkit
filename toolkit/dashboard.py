"""Generate a self-contained edit decision page with no local server."""
import json
from pathlib import Path
import shutil
import subprocess

from .core import Cut, Media, plan_data, validate


def inventory() -> dict:
    tools = {name: bool(shutil.which(name)) for name in ("ffprobe", "ffmpeg", "whisper-cli")}
    encoders = ""
    if tools["ffmpeg"]:
        encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True,
                                  text=True, timeout=10, check=True).stdout
    return {**tools, "libx264": " libx264 " in encoders, "aac": " aac " in encoders}


def dashboard(media: Media, cuts: list[Cut], *, preview: bool) -> str:
    validate(cuts, media)
    payload = dict(plan=plan_data(cuts, media), fps=float(media.fps), frames=media.frames,
                   width=media.width, height=media.height, tools=inventory(), preview=preview)
    template = Path(__file__).with_name("review.html.in").read_text(encoding="utf-8")
    return template.replace("__PAYLOAD__", json.dumps(payload).replace("<", r"\u003c"))
