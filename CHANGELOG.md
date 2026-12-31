# Change log

## 0.2.0 · Browser demo and offline validation

- Try a six-second sample in the [browser editor](https://blacksnapback13-max.github.io/ai-video-production-toolkit/). Change the order, remove a shot or edit a caption. Download the JSON plan and retimed SRT.
- Check a plan with `python3 -m toolkit validate examples/plan.json --fps 24 --frames 216` without opening video or running FFmpeg.
- Follow the [first edit guide](documentation/first-run.md) to go from 144 to 108 frames and compare browser captions with a local render.

## 0.1.0 · Initial public preview

- Added an offline dashboard to select and reorder cuts, correct captions and download a reusable plan.
- Added frame-based FCPXML 1.13 export with source timecode and portrait fill.
- Added vertical H.264 rendering with optional audio and retimed SRT captions.
- Added SRT import and optional local transcription through whisper.cpp.
- Included generated footage, a sample plan and tests for fractional rates, repeated cuts and output timing.

See [current limitations](documentation/faq.md) and the [roadmap](ROADMAP.md).
