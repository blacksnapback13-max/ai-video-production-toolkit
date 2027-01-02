# Shorten a reel without losing caption sync

Remove the middle shot from a six-second edit. The last caption should move with the last shot. You can try the first step in your browser using the sample footage.

Watch the 14-second walkthrough on [mobile](https://github.com/blacksnapback13-max/ai-video-production-toolkit/releases/download/v0.2.0/first-edit-mobile.mp4) or [desktop](https://github.com/blacksnapback13-max/ai-video-production-toolkit/releases/download/v0.2.0/first-edit.mp4). Both videos are silent.

## Try the edit

1. Open the [browser demo](https://blacksnapback13-max.github.io/ai-video-production-toolkit/). Start with all three cuts selected.
2. Uncheck only the second cut. The sequence should shrink from **144 frames to 108 frames**, or **4.5 seconds** at 24 fps.
3. Select **Captions** to save `reviewed.srt`. The second cue should run from `00:00:02,000` to `00:00:04,500`.
4. To render the edit locally, select **Download plan** and save `reviewed.json`. The local build only needs the plan.

[Share first-run feedback](https://github.com/blacksnapback13-max/ai-video-production-toolkit/issues/new?template=first-run.yml) if a step felt unclear or you have a suggestion. One sentence about your own experience is enough. GitHub issues are public. Leave out personal details, files and logs.

## Export the revised edit locally

Follow the [ZIP or Git instructions](../INSTALLATION.md#quick-start) through the demo command. Stay in the folder containing `toolkit` and `examples` and check that `demo/source.mp4` exists. Create a `local` folder if needed and move the downloaded plan into it. Use a fresh output folder for each build.

```sh
python3 -m toolkit validate local/reviewed.json --fps 24 --frames 216
python3 -m toolkit build demo/source.mp4 local/reviewed.json local/recut
python3 -m toolkit inspect local/recut/reel.mp4
```

The first command checks the plan against the nine-second source without opening the video. It should report `108` frames and `"9/2"` seconds. Open `local/recut/review.html` and play the new reel. Check the files in the same folder.

| File | Expected result |
| --- | --- |
| `reel.mp4` | Two shots, 108 frames, 540 × 960 pixels |
| `reel.srt` | The last caption starts at `00:00:02,000` and ends at `00:00:04,500` |
| `timeline.fcpxml` | Two linked clips, with the second starting two seconds into the sequence |

If you have Final Cut Pro, try importing the XML into a scratch library. Leave the demo source in place. [Keep the XML private](../SECURITY.md) because it contains the full path to that file.

## What we tested

| Environment | Evidence for the [v0.1.0 release](https://github.com/blacksnapback13-max/ai-video-production-toolkit/releases/tag/v0.1.0) |
| --- | --- |
| macOS with FFmpeg 8.1 | All 20 tests passed on each of Python 3.10, 3.11 and 3.14, including validation against Apple's FCPXML 1.13 DTD. |
| [Ubuntu 24.04 CI](https://github.com/blacksnapback13-max/ai-video-production-toolkit/actions/runs/52982548043) | Python 3.10 and 3.14 each passed 19 tests. The Apple DTD test was skipped on Linux. |

Import in Final Cut Pro remains unverified. If your result differs, see [troubleshooting](faq.md) or [report a reproducible bug](https://github.com/blacksnapback13-max/ai-video-production-toolkit/issues/new?template=bug_report.md).
