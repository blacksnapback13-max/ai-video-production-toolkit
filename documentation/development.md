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
