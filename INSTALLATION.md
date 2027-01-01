# Installation

Run the toolkit from an extracted source archive or a Git checkout. The Python code uses only the standard library. No installer, service, browser extension or pip dependency is required.

## Prerequisites

- Python 3.10 or newer. Check with `python3 --version`.
- FFprobe for source metadata. FFmpeg with the libx264 encoder for rendering and the demo. The AAC encoder is needed for sources with sound.
- A browser with local file and JavaScript support for the dashboard.
- Optional [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and a compatible local model for speech recognition. You can skip both when using SRT or JSON.
- Optional Final Cut Pro for importing FCPXML. Keep the linked source in place.

Install missing tools from a trusted distribution. On macOS with Homebrew, `brew install python ffmpeg` supplies the base tools. On Ubuntu 24.04, use `sudo apt install python3 ffmpeg`. Only the Git checkout option needs Git.

## Quick start

**Without Git**

[Download the current ZIP](https://github.com/blacksnapback13-max/ai-video-production-toolkit/archive/refs/heads/main.zip) and extract it into a new folder. Open a terminal in `ai-video-production-toolkit-main`, the folder containing `toolkit` and `examples`. If you see `No module named toolkit`, check that you are inside this folder.

On macOS and Ubuntu you can also extract the ZIP with Python. Start in the folder containing the download. Use a new destination to avoid overwriting files and keep the quotes around paths with spaces.

```sh
python3 -m zipfile -e "ai-video-production-toolkit-main.zip" "First edit"
cd "First edit/ai-video-production-toolkit-main"
```

Skip the Git commands below. If you already extracted the [v0.2.0 ZIP](https://github.com/blacksnapback13-max/ai-video-production-toolkit/archive/refs/tags/v0.2.0.zip), open `ai-video-production-toolkit-0.2.0` and use the same demo commands here. The older guide inside that ZIP assumes a Git checkout.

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

Run `python3 -m unittest discover -v` from the extracted folder or checkout. The current ZIP also supports `python3 scripts/check_docs.py` to check local links. In a Git checkout it additionally checks that the targets are tracked. Skip this link check in v0.2.0 archives.

The local DTD test runs when Final Cut Pro's 1.13 DTD and xmllint are available. XML validation alone cannot confirm a successful import in the editor.

Continue with the [workflow and configuration guide](documentation/usage.md) or [troubleshooting](documentation/faq.md).
