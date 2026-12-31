"""Export a frame-based edit as a single editable portrait FCPXML project."""

from fractions import Fraction
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from .core import Cut, Media, validate


def _origin(timecode: str, fps: Fraction) -> int:
    """Convert a SMPTE label to a frame index, including NTSC drop-frame rules."""
    if not timecode:
        return 0
    match = re.fullmatch(r"([0-9]{2}):([0-5][0-9]):([0-5][0-9])([:;])([0-9]{2,3})", timecode)
    if not match:
        raise ValueError(f"Invalid source timecode: {timecode!r}")
    hours, minutes, seconds, frames = map(int, match.group(1, 2, 3, 5))
    nominal = round(fps)
    if hours >= 24 or frames >= nominal:
        raise ValueError(f"Out-of-range source timecode: {timecode!r}")
    total_minutes = hours * 60 + minutes
    index = (total_minutes * 60 + seconds) * nominal + frames
    if match[4] == ";":
        if fps not in (Fraction(30000, 1001), Fraction(60000, 1001)):
            raise ValueError("Drop-frame timecode requires 29.97 or 59.94 fps")
        # The first two (or four) labels are skipped except every tenth minute.
        skipped = nominal // 15
        if minutes % 10 and seconds == 0 and frames < skipped:
            raise ValueError(f"Nonexistent drop-frame label: {timecode!r}")
        index -= skipped * (total_minutes - total_minutes // 10)
    return index


def fcpxml(source: Path, media: Media, cuts: list[Cut]) -> bytes:
    """Link local media and assemble validated half-open cuts in the supplied order."""
    validate(cuts, media)
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", source.name):
        raise ValueError("The filename contains characters that XML cannot represent")
    fps = Fraction(media.fps)
    origin = _origin(media.timecode, fps)
    display = "DF" if ";" in media.timecode else "NDF"

    def time(frames: int) -> str:
        return f"{frames / fps}s"

    root = ET.Element("fcpxml", version="1.13")
    resources = ET.SubElement(root, "resources")
    ET.SubElement(resources, "format", id="r1", frameDuration=time(1),
                  width=str(media.width), height=str(media.height))
    ET.SubElement(resources, "format", id="r2", frameDuration=time(1), width="1080", height="1920")
    asset = ET.SubElement(resources, "asset", id="r3", format="r1", name=source.name,
                          hasVideo="1", videoSources="1", start=time(origin), duration=time(media.frames))
    if media.channels:
        asset.attrib.update(hasAudio="1", audioSources="1", audioChannels=str(media.channels),
                            audioRate=str(media.sample_rate))
    ET.SubElement(asset, "media-rep", kind="original-media", src=source.resolve().as_uri())

    event = ET.SubElement(root, "event", name="CutFlow")
    project = ET.SubElement(event, "project", name=source.stem)
    sequence = ET.SubElement(project, "sequence", format="r2", tcStart="0s", tcFormat=display)
    if media.channels:
        sequence.set("audioLayout", {1: "mono", 6: "surround"}.get(media.channels, "stereo"))
    spine = ET.SubElement(sequence, "spine")
    offset = 0
    for cut in cuts:
        length = cut.end - cut.start
        clip = ET.SubElement(spine, "asset-clip", ref="r3", name=source.name,
                             offset=time(offset), start=time(origin + cut.start),
                             duration=time(length), tcFormat=display)
        ET.SubElement(clip, "adjust-conform", type="fill")
        offset += length
    sequence.set("duration", time(offset))
    ET.indent(root)
    return (b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n'
            + ET.tostring(root, encoding="utf-8") + b"\n")
