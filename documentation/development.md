# Developer guide

Run `python3 -m toolkit --help` for the CLI. The interchange contract is a UTF-8 JSON document, version 1. There is no network API.

## Data contract

| Field | Rule |
| --- | --- |
| `version` | Integer 1. Unknown fields and duplicate keys are rejected. |
| `fps` | Reduced fraction as a string, such as `"25"` or `"30000/1001"`. Match `inspect` exactly. |
| `cuts` | One to 32 entries in output order. Repeats and overlapping ranges are intentional. |
| `start` and `end` | Integer source frames. Start is inclusive. End is exclusive and at most the source frame count. |
| `text` | Optional single-line caption, up to 500 Unicode characters. Blank text keeps the duration without a cue. |

JSON input is limited to 128 KiB and source SRT to 8 MiB. Plans deliberately omit file paths. Match the recording yourself. Another recording may have the same rate and length.

## Validate a plan without media

Run this from the checkout with Python 3.10 or newer. The command reads only the plan and uses the same validation rules as the exporters. It requires no FFmpeg, model, credentials or source recording.

```sh
python3 -m toolkit validate examples/plan.json --fps 24 --frames 216
```

```json
{"valid": true, "fps": "24", "cuts": 3, "total_frames": 144, "duration": "6"}
```

Supply the source frame count, including frames outside your cuts. Use an integer or fraction from 1 to 120 fps, such as `30000/1001`. The output counts repeats and gives the exact duration in seconds as a string, such as `"1001/500"`. A valid plan exits with status 0 and writes JSON to stdout. A rejected plan exits with status 2 and writes a JSON object with `valid: false` and an `error` message to stderr. Captions are omitted from both responses.

This checks the metadata you supply. Use `inspect` to confirm the actual recording before you render. To test error handling, substitute [this out-of-bounds example](../tests/fixtures/validate/beyond-source.json) for the plan above.

## Python example

Run this from a checkout after generating the demo.

```python
from pathlib import Path
from toolkit.core import parse_plan, probe
from toolkit.cutflow import fcpxml
from toolkit.reels import subtitles

source = Path("demo/source.mp4")
media = probe(source)
cuts = parse_plan(Path("examples/plan.json").read_text(encoding="utf-8"), media)
assert len(cuts) == 3
assert b'duration="6s"' in fcpxml(source, media, cuts)
assert "00:00:06,000" in subtitles(media, cuts)
```

The [core](../toolkit/core.py) handles media metadata and plan checks. [Transcription](../toolkit/transcript.py) imports cues. [The CLI](../toolkit/__main__.py) creates fresh output directories and calls the three modules. Python interfaces can evolve while the version 1 data format stays explicit.

## Test a change

Run `python3 -m unittest discover -v` and `python3 scripts/check_docs.py`. Include a test at a fractional frame rate for timing changes. For browser changes, generate a demo, reorder a row, change its caption and disable a row. Download the plan and rebuild. Check a narrow screen and keyboard navigation.

A useful timing fixture gives every frame a distinct luma value. The [decoder test](../tests/test_reels.py) reads the rendered pixels, so a correct duration cannot hide a one-frame seek error. To check an editor import, record the Final Cut Pro version, source timecode, first and last frames per cut and any relink prompts in a synthetic reproduction.

## Test the SRT trimmer

Run `node scripts/check_srt.cjs` for clip boundaries, overlapping cues, UTF-8 and error handling. Run `node scripts/check_srt_browser.cjs` with the same browser setup as the demo below to check local file import and download offline. Use synthetic captions only. [The trimmer](https://blacksnapback13-max.github.io/ai-video-production-toolkit/trim-srt.html) takes a single range in milliseconds. Its boundaries are independent of the frame rates used for video plans.

## Check the browser demo

If you have Chrome, Node.js and the optional [Playwright](https://github.com/microsoft/playwright) package available to Node, run `node scripts/check_demo.cjs`. The script opens the local page with networking disabled, compares its download to the [sample](../examples/plan.json), verifies the 108-frame edit and checks caption changes, reordering and reset. The Python toolkit does not depend on Node.

The preview uses the original 144 frames in a 12 × 12 WebP sheet. To rebuild it in a fresh checkout with FFmpeg and cwebp, use a new demo folder and compare the output before replacing `docs/frames.webp`.

```sh
python3 -m toolkit demo demo
ffmpeg -n -i demo/reel.mp4 -vf "scale=189:336:flags=lanczos,tile=12x12" -frames:v 1 -update 1 demo/tiles.png
cwebp -m 5 -q 95 demo/tiles.png -o demo/frames.webp
```
