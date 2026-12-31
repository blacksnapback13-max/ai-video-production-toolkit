# FAQ and troubleshooting

### Can I work without an AI provider?

Yes. Use a hand-edited JSON plan or an SRT file. Whisper runs locally if installed. No cloud service runs in the background.

### Why did a pause disappear?

Each SRT cue becomes one cut. A gap between cues is absent from the assembled sequence. Adjust the frame boundaries in JSON to keep room tone or a reaction. Overlapping cues can repeat words.

### Why is the crop wrong?

The MP4 uses a fixed center crop. Check that faces and titles remain in view. For a different composition, adjust the linked clips in Final Cut Pro. The toolkit does not read those edits back.

### The CLI reports mismatched rates or rotation

Export a constant-rate master with square pixels, upright raster, aligned stream starts and a known frame count. FFprobe metadata is a screening check. Matching nominal and average rates cannot prove that all timestamps are evenly spaced. Use the same master for your plan and the final render.

### The plan is too long or a cue fails

Use one numbered plan at a time. Keep at most 32 cuts. Shorten long captions and correct out-of-range or sub-frame SRT timestamps. A failed command can leave a partial output directory. Inspect it and retry in a new directory.

### Playback stutters or a tool is missing

Run `python3 -m toolkit doctor`. Use a build of FFmpeg with libx264 and AAC and check that FFprobe is on PATH. Keep `reel.mp4` beside `review.html`. If local playback is blocked, open the MP4 directly. Rendering opens a decoder per cut. Use smaller batches for high-resolution sources.

### Why does my preview still show the old cut?

Saving a plan changes a JSON file. Run `build` on that file for new media and an updated preview. The separate `dashboard` command only reviews the plan.

### Final Cut Pro needs to relink files

The XML points to the original media by absolute URI. Restore the file or relink in the editor. Test in a scratch library first. XML validation cannot predict every codec, timecode or import issue. Follow the [security policy](../SECURITY.md) before sharing a report.
