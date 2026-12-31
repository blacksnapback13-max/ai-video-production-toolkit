# Installation

Run the toolkit from an extracted source archive or a Git checkout. The Python code uses only the standard library. No installer, service, browser extension or pip dependency is required.

## Prerequisites

- Python 3.10 or newer. Check with `python3 --version`.
- FFprobe for source metadata. FFmpeg with the libx264 encoder for rendering and the demo. The AAC encoder is needed for sources with sound.
- A browser with local file and JavaScript support for the dashboard.
- Optional [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and a compatible local model for speech recognition. You can skip both when using SRT or JSON.
- Optional Final Cut Pro for importing FCPXML. Keep the linked source in place.

Install missing tools from a trusted distribution. On macOS with Homebrew, `brew install python ffmpeg` supplies the base tools. On Ubuntu 24.04, use `sudo apt install python3 ffmpeg git`. If your machine already has a compatible installation, keep it.

## Quick start

**Without Git**

[Download v0.2.0 as a ZIP](https://github.com/blacksnapback13-max/ai-video-production-toolkit/archive/refs/tags/v0.2.0.zip), extract the folder and open a terminal inside `ai-video-production-toolkit-0.2.0`. Check that you can see the `toolkit` and `examples` folders. Skip the two Git checkout steps below.

**With Git**

Get the latest source and enter the repository.

```sh
git clone https://github.com/blacksnapback13-max/ai-video-production-toolkit.git
cd ai-video-production-toolkit
```

**For both options**, run these commands in the folder you opened.

```sh
python3 -m toolkit doctor
python3 -m toolkit demo demo
```

The doctor command reports availability. For this demo, expect `ffprobe`, `ffmpeg` and `libx264` to be true. A missing `whisper-cli` is fine. Open `demo/review.html` with your browser. On macOS, `open demo/review.html` is a shortcut.

A successful demo reports `3 cuts · 144 frames`. Each command that writes files requires a **new** output directory. Pick another name to repeat a step.

## Verify your copy

Run `python3 -m unittest discover -v` from the extracted folder or checkout. Contributors using Git can also run `python3 scripts/check_docs.py` to check links against the tracked file list. The ZIP omits the Git metadata required by that script.

The local DTD test runs when Final Cut Pro's 1.13 DTD and xmllint are available. XML validation alone cannot confirm a successful import in the editor.

Continue with the [workflow and configuration guide](documentation/usage.md) or [troubleshooting](documentation/faq.md).
