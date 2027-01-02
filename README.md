![839 Studio AI Video Production Toolkit. One edit plan for FCPXML, reels and captions.](assets/banner.png)

[![Tests](https://github.com/blacksnapback13-max/ai-video-production-toolkit/actions/workflows/test.yml/badge.svg)](https://github.com/blacksnapback13-max/ai-video-production-toolkit/actions/workflows/test.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-182129)](LICENSE)
[![Python 3.10 or newer](https://img.shields.io/badge/python-3.10%2B-28584e)](INSTALLATION.md)

# 839 Studio AI Video Production Toolkit

Turn a transcript into an editable Final Cut Pro timeline, a vertical MP4 and timed captions. Keep the edit decisions in [one small JSON file](examples/plan.json). When an editor drops a sentence, the remaining cuts and subtitles move together.

Run everything locally. Start with an existing SRT file, mark frames by hand or transcribe speech with an optional local Whisper model. No account, API key or media upload is required.

**[Try the six-second edit in your browser →](https://blacksnapback13-max.github.io/ai-video-production-toolkit/)** Uncheck shot 02. The last caption moves to 2.00 seconds and the sequence shrinks from 144 to **108 frames**. Download the updated plan or SRT. The sample runs without installing software or uploading a file.

14-second walkthrough (MP4) · [Phone](https://github.com/blacksnapback13-max/ai-video-production-toolkit/releases/download/v0.2.0/first-edit-mobile.mp4) · [Desktop](https://github.com/blacksnapback13-max/ai-video-production-toolkit/releases/download/v0.2.0/first-edit.mp4) · [Build the revised video locally](documentation/first-run.md) · [Tell us where you got stuck](https://github.com/blacksnapback13-max/ai-video-production-toolkit/issues/new?template=first-run.yml)

**[Trim your own SRT to a clip](https://blacksnapback13-max.github.io/ai-video-production-toolkit/trim-srt.html)** Open a numbered UTF-8 subtitle file or paste its text. Set two times and download captions for that range, starting the clip clock at zero. Everything runs in your tab. The tool accepts up to 1 MiB and 10,000 captions.

## Run the full demo locally

Use Python 3.10+ and FFmpeg with FFprobe and libx264. See [installation](INSTALLATION.md) for prerequisites. Run from the repository root.

```sh
python3 -m toolkit doctor
python3 -m toolkit demo demo
```

Open **`demo/review.html`** in your browser. Three cuts from a nine-second landscape make a six-second sequence at 24 fps. The files in `demo/` include the source, plan, FCPXML, MP4 and SRT. Final Cut Pro is optional.

[![Offline dashboard showing the three cuts, source frames, captions and portrait render](assets/dashboard.png)](assets/review.gif)

**Try a revision.** Uncheck the second cut. Choose **Save plan** and put `reviewed.json` in a new `local/` folder. The preview shows the last render. Build the revised files in a fresh directory.

```sh
python3 -m toolkit build demo/source.mp4 local/reviewed.json local/recut
```

Expect **108 frames, or 4.5 seconds**. [Watch the review controls](assets/review.gif) or [see the original six-second reel](assets/reel.gif).

## Three tools, one plan

| Tool | What you can do independently | Command |
| --- | --- | --- |
| [839 AI Dashboard](toolkit/dashboard.py) | Check local dependencies, select cuts, reorder them, edit captions and save a plan in your browser. | `dashboard` |
| [839 CutFlow](toolkit/cutflow.py) | Create a linked 1080 × 1920 FCPXML 1.13 project with rational frame times and source timecode. | `cutflow` |
| [839 Reels Engine](toolkit/reels.py) | Render a center-cropped 540 × 960 H.264 MP4, preserve optional audio and retime an SRT sidecar. | `reels` |

Use `build` for all three. To check a plan without media or FFmpeg, run [`validate`](documentation/development.md) with the source frame rate and length. The [command guide](documentation/usage.md) covers source captions, local transcription and independent exports. The [plan format](documentation/development.md) is the integration point for other editors and agents.

## Why the shared clock matters

A volunteer translating a talk can review the text before encoding. An editor can revise a documentary excerpt in Final Cut Pro using the original media. A developer can reproduce a timing problem with the generated footage, without requesting a client's recording.

The demo cuts start at source frames 12, 84 and 144. They land at output frames 0, 48 and 84. The [integration test](tests/test_workflow.py) checks the timeline, video and subtitle duration. The [render tests](tests/test_reels.py) decode a luminance ramp to verify the actual frame order at 30000/1001 fps.

## Verification

The [CI workflow](.github/workflows/test.yml) runs the suite on Linux and rebuilds the demo from its source SRT. It compares the plans, subtitle text and timeline XML byte for byte. [View the runs](https://github.com/blacksnapback13-max/ai-video-production-toolkit/actions/workflows/test.yml).

On macOS with FFmpeg 8.1, the demo passed on Python 3.10, 3.11 and 3.14. A separate smoke test used whisper.cpp 1.8.4 and a local multilingual small model to transcribe two synthesized English sentences and build a 125-frame sequence. The Apple 1.13 DTD accepted the synthetic XML fixtures. In-app import remains unverified.

## Scope and privacy

This early release handles a single constant-frame-rate source. The AI step is optional speech recognition. Editors choose the story and check the crop. Live editor control, multicam assembly, semantic highlight ranking and cloud hosting are outside this release. See [limits and troubleshooting](documentation/faq.md).

Use trusted media. **FCPXML includes an absolute path to the original file.** Review pages, subtitles and plans can contain sensitive dialogue. Read the [security policy](SECURITY.md) before sharing a reproduction.

## Maintainer

Founded and maintained by [Kirill](https://github.com/blacksnapback13-max), founder of [839 Studio LLC](https://839studio.shtunda13.com), a US video production company registered in New Mexico. Kirill works as a video editor and develops AI-assisted workflows for documentary, real estate, multilingual and short-form production.

The toolkit brings selected workflows from the studio's internal dashboard, timeline exporter and earlier [Auto Reels Pipeline](https://github.com/blacksnapback13-max/auto-reels-pipeline) into a new public implementation. The earlier repository keeps its own history. [Architecture and provenance](ARCHITECTURE.md) describe what is shared and what stays separate.

## Get involved

A useful first contribution is a small synthetic example that exposes a timing or caption problem. Include the frame rate and the first unexpected frame. See [contributing](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and the [six-month roadmap](ROADMAP.md).

[Change log](CHANGELOG.md) · [Developer guide](documentation/development.md) · [Third-party tools](documentation/dependencies.md) · [MIT license](LICENSE)
