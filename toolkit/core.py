"""The shared contract uses integer source frames and exclusive out points."""
from dataclasses import asdict, dataclass
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import unicodedata


@dataclass(frozen=True)
class Media:
    width: int
    height: int
    fps: Fraction
    frames: int
    channels: int = 0
    sample_rate: int = 48000
    timecode: str = ""


@dataclass(frozen=True)
class Cut:
    start: int
    end: int
    text: str = ""


def validate(cuts: list[Cut], media: Media) -> None:
    if not 1 <= len(cuts) <= 32:
        raise ValueError("Choose 1–32 cuts per sequence.")
    for index, cut in enumerate(cuts, 1):
        if (type(cut.start) is not int or type(cut.end) is not int
                or not 0 <= cut.start < cut.end <= media.frames):
            raise ValueError(f"Cut {index} needs integer frames within 0–{media.frames}.")
        if (not isinstance(cut.text, str) or len(cut.text) > 500
                or any(unicodedata.category(c) in {"Cc", "Cs", "Zl", "Zp"} for c in cut.text)):
            raise ValueError(f"Cut {index} needs a single caption of at most 500 characters.")


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key.")
    return result


def parse_plan(data: str, media: Media) -> list[Cut]:
    try:
        doc = json.loads(data, object_pairs_hook=_unique)
    except RecursionError as exc:
        raise ValueError("Too many levels in the plan.") from exc
    if (not isinstance(doc, dict) or set(doc) != {"version", "fps", "cuts"}
            or type(doc["version"]) is not int or doc["version"] != 1
            or not isinstance(doc["cuts"], list)):
        raise ValueError("Expected a version 1 plan with fps and cuts.")
    if doc["fps"] != str(media.fps):
        raise ValueError(f'Source requires "fps": "{media.fps}".')
    try:
        cuts = [Cut(**item) for item in doc["cuts"]]
    except TypeError as exc:
        raise ValueError("Each cut needs start, end and optional text.") from exc
    validate(cuts, media)
    return cuts


def plan_data(cuts: list[Cut], media: Media) -> dict:
    return {"version": 1, "fps": str(media.fps), "cuts": [asdict(c) for c in cuts]}


def parse_probe(data: dict) -> Media:
    streams = data.get("streams", [])
    videos = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if len(videos) != 1 or len(audio) > 1:
        raise ValueError("Use one video stream and at most one audio stream.")
    video = videos[0]
    try:
        fps = Fraction(video["avg_frame_rate"])
        nominal = Fraction(video["r_frame_rate"])
        frames = int(video["nb_frames"])
        width, height = int(video["width"]), int(video["height"])
        channels = int(audio[0]["channels"]) if audio else 0
        rate = int(audio[0]["sample_rate"]) if audio else 48000
    except (ValueError, ZeroDivisionError, KeyError) as exc:
        raise ValueError("Missing frame or audio metadata. Export a constant-rate MOV or MP4.") from exc
    if not (fps == nominal and 1 <= fps <= 120 and frames > 0 and width > 0 and height > 0):
        raise ValueError("Expected constant frame rate (1–120 fps) and a known frame count.")
    if (video.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A")
            or any(d.get("rotation", 0) for d in video.get("side_data_list", []))
            or int(video.get("tags", {}).get("rotate", 0))):
        raise ValueError("Bake rotation into the pixels and use square pixels.")
    if audio and (channels not in (1, 2) or rate <= 0):
        raise ValueError("Use mono or stereo audio.")
    if any(Fraction(s.get("start_time", "0")) != 0 for s in videos + audio):
        raise ValueError("Export aligned streams starting at zero.")
    tc = next((s["tags"]["timecode"] for s in [video, *streams, data.get("format", {})]
               if s.get("tags", {}).get("timecode")), "")
    return Media(width, height, fps, frames, channels, rate, tc)


def probe(source: Path) -> Media:
    if not source.is_file() or source.suffix.lower() not in {".mov", ".mp4"}:
        raise ValueError("Expected an existing local .mov or .mp4 file.")
    result = subprocess.run([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-format_whitelist", "mov",
        "-show_streams", "-show_format", "-of", "json", str(source.resolve()),
    ], check=True, capture_output=True, timeout=30)
    return parse_probe(json.loads(result.stdout))
