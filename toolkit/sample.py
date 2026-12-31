"""Original animated landscape for a deterministic, rights-free smoke test."""
from math import sin, sqrt
from pathlib import Path
import subprocess


def _frame(n: int) -> bytes:
    width, height = 640, 360
    sky = [(16, 34, 50), (57, 74, 83), (201, 124, 80)][n // 72]
    canvas = bytearray()
    for y in range(height):
        t = min(1.0, y / 245)
        color = bytes(round(a * (1 - t) + b * t) for a, b in zip(sky, (252, 180, 98)))
        canvas.extend(color * width)
    cx, cy = int(308 + 15 * sin(n / 28)), int(164 - 60 * sin(n / 81))
    for y in range(-49, 50):
        radius = round(sqrt(49**2 - y**2))
        start = ((cy + y) * width + cx - radius) * 3
        canvas[start:start + 6 * radius] = b"\xff\xf2\xc6" * (2 * radius)
    for level, shade in enumerate(("bd6744", "77404a", "34364a", "182739", "0b1721")):
        ink = bytes.fromhex(shade)
        for x in range(width):
            p = (x + n * (level + 1) * 0.48) / 61 + level * 4
            top = round(176 + level * 32 + 23 * sin(p) + 13 * sin(1.8 * p) + 3 * sin(p * 7))
            for channel, value in enumerate(ink):
                canvas[3 * (top * width + x) + channel::3 * width] = bytes([value]) * (height - top)
    return bytes(canvas)


def sample(target: Path) -> None:
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "640x360", "-r", "24", "-i", "pipe:0", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", "-crf", "15", str(target.absolute())]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for n in range(216):
            encoder.stdin.write(_frame(n))
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not generate demo footage. Check FFmpeg and libx264.")
