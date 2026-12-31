"""Run from a checkout with python3 -m toolkit."""
import argparse
from dataclasses import asdict
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from .core import Media, parse_plan, plan_data, probe, validate
from .cutflow import fcpxml
from .dashboard import dashboard, inventory
from .reels import render, subtitles
from .sample import sample
from .transcript import from_srt, transcribe


PLAN_LIMIT = 128 * 1024


def read_text(path, limit):
    if not path.is_file():
        raise ValueError("Expected a regular input file.")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Input exceeds {limit} bytes.")
    return data.decode("utf-8-sig")


def write_plan(path, cuts, media):
    validate(cuts, media)
    path.write_text(json.dumps(plan_data(cuts, media), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_plan(args):
    if not re.fullmatch(r"[1-9][0-9]{0,9}(?:/[1-9][0-9]{0,9})?", args.fps):
        raise ValueError("--fps requires a positive integer or fraction, such as 30000/1001.")
    fps = Fraction(args.fps)
    if not 1 <= fps <= 120:
        raise ValueError("--fps must be between 1 and 120.")
    if not re.fullmatch(r"[1-9][0-9]{0,19}", args.frames):
        raise ValueError("--frames requires a positive integer source frame count.")
    # The shared parser uses only the source clock and frame count.
    media = Media(width=0, height=0, fps=fps, frames=int(args.frames))
    try:
        cuts = parse_plan(read_text(args.plan, PLAN_LIMIT), media)
    except (OSError, UnicodeError) as exc:
        raise ValueError("Cannot read the plan. Supply a readable UTF-8 file.") from exc
    frames = sum(c.end - c.start for c in cuts)
    return {"valid": True, "fps": str(fps), "cuts": len(cuts),
            "total_frames": frames, "duration": str(frames / fps)}


def run(args):
    action = args.command
    if action == "validate":
        try:
            print(json.dumps(check_plan(args)))
        except ValueError as exc:
            print(json.dumps({"valid": False, "error": str(exc)}), file=sys.stderr)
            raise SystemExit(2) from None
        return
    if action == "doctor":
        print(json.dumps(inventory(), indent=2))
        return
    if action == "inspect":
        print(json.dumps(asdict(probe(args.source)), default=str, indent=2))
        return
    out = args.out
    if action == "demo":
        out.mkdir(mode=0o700, parents=True)
        source = out / "source.mp4"
        sample(source)
        plan = Path(__file__).resolve().parents[1] / "examples" / "plan.json"
        action = "build"
    else:
        source = args.source
    media = probe(source)
    if action in {"transcribe", "from-srt"}:
        if action == "transcribe":
            if not media.channels:
                raise ValueError("Transcription needs an audio stream.")
            if not args.model or not args.model.is_file():
                raise ValueError("Provide a local model with --model or WHISPER_MODEL.")
            out.mkdir(mode=0o700, parents=True)
            srt = transcribe(source, args.model, out)
        else:
            srt = args.srt
        cues = from_srt(read_text(srt, 8 * 1024 * 1024), media)
        if action == "from-srt":
            out.mkdir(mode=0o700, parents=True)
        for i in range(0, len(cues), 32):
            write_plan(out / f"plan-{i // 32 + 1:03}.json", cues[i:i+32], media)
        print(f"Review {len(cues)} cues in {out} before rendering.")
        return
    if args.command != "demo":
        plan = args.plan
    cuts = parse_plan(read_text(plan, PLAN_LIMIT), media)
    if args.command != "demo":
        out.mkdir(mode=0o700, parents=True)
    write_plan(out / "plan.json", cuts, media)
    if action in {"build", "cutflow"}:
        (out / "timeline.fcpxml").write_bytes(fcpxml(source, media, cuts))
    if action in {"build", "reels"}:
        render(source, media, cuts, out / "reel.mp4")
        srt = subtitles(media, cuts)
        if srt:
            (out / "reel.srt").write_text(srt, encoding="utf-8")
    if action in {"build", "dashboard"}:
        html = dashboard(media, cuts, preview=action == "build")
        (out / "review.html").write_text(html, encoding="utf-8")
    print(f"{len(cuts)} cuts · {sum(c.end - c.start for c in cuts)} frames · {out}")


def main():
    parser = argparse.ArgumentParser(description="839 Studio • AI Video Production Toolkit")
    commands = parser.add_subparsers(required=True, dest="command")
    check = commands.add_parser("validate", help="Check a JSON plan without opening media")
    check.add_argument("plan", type=Path)
    check.add_argument("--fps", required=True, help="Source frame rate, such as 24 or 30000/1001")
    check.add_argument("--frames", required=True, help="Total frames in the source")
    commands.add_parser("doctor", help="Check local editing tools")
    commands.add_parser("demo", help="Generate a nine-second source and build a sample").add_argument("out", type=Path)
    for name, description in (
        ("inspect", "Read source properties"),
        ("from-srt", "Convert source captions to draft plans"),
        ("transcribe", "Generate draft plans with local whisper.cpp"),
        ("dashboard", "Review a plan offline"),
        ("cutflow", "Write a linked FCPXML project"),
        ("reels", "Render a portrait MP4 and optional SRT"),
        ("build", "Run all three tools"),
    ):
        sub = commands.add_parser(name, help=description)
        sub.add_argument("source", type=Path)
        if name == "inspect":
            continue
        if name == "transcribe":
            sub.add_argument("--model", type=Path, default=os.environ.get("WHISPER_MODEL"))
        else:
            sub.add_argument("srt" if name == "from-srt" else "plan", type=Path)
        sub.add_argument("out", type=Path, help="New output directory")
    try:
        run(parser.parse_args())
    except FileExistsError:
        parser.error("Output already exists. Choose a fresh directory.")
    except FileNotFoundError as exc:
        parser.error(f"Missing input or executable: {exc.filename}")
    except subprocess.SubprocessError as exc:
        parser.error(f"Failed to run {exc.cmd[0]}. Check your tools and media.")
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
