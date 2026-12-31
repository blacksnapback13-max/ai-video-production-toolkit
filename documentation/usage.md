# Workflow and configuration

Use these commands from the checkout after [installation](../INSTALLATION.md). Give every export a new folder. Keep sensitive work outside the checkout or under a private `local/` directory.

## Start with a local file

```sh
python3 -m toolkit inspect local/interview.mov
```

Check the dimensions, source frame count, rational frame rate and timecode. Use trusted constant-rate MOV or MP4 footage with square pixels and rotation baked in. Streams must start at zero. The supported layout is one video with either no audio or one mono or stereo stream.

### Option A · Existing source subtitles

Try this with the synthetic source from the demo.

```sh
python3 -m toolkit from-srt demo/source.mp4 examples/source.srt local/import
python3 -m toolkit build demo/source.mp4 local/import/plan-001.json local/rebuild
```

The [sample SRT](../examples/source.srt) uses **source** time. The output SRT uses **sequence** time. Each numbered UTF-8 cue becomes one draft cut, rounded to the nearest frame. Multiline text becomes one line. Gaps are cut out and overlaps replay the shared frames. Review the result before publishing. Use standard comma-separated milliseconds without cue positioning tags.

### Option B · Local speech recognition

Install `whisper-cli` from [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and supply a trusted compatible multilingual model. Use your own file paths.

```sh
export WHISPER_MODEL="$PWD/local/ggml-small.bin"
python3 -m toolkit transcribe local/interview.mov local/draft
python3 -m toolkit dashboard local/interview.mov local/draft/plan-001.json local/review
```

The command extracts 16 kHz mono audio into a temporary folder under the output directory and runs Whisper on CPU with automatic language detection. It keeps `transcript.srt` and numbered draft plans. You can override `WHISPER_MODEL` with `--model PATH`. Both import paths group up to 32 cues per plan in transcript order. Check names, translations, context and timing manually. Speech recognition does not choose highlights.

### Option C · Manual or agent-generated plan

Copy the [example](../examples/plan.json) and set the frame rate and ranges to match your source. An agent can propose a plan from public or synthetic text using the [format contract](development.md). Inspect its output before rendering.

## Review and export

Open `local/review/review.html` after the dashboard command. Select cuts, adjust their order and correct captions. Save the download as `local/reviewed.json`. The page is local and edits live in the browser until you save them. The standalone dashboard has no video preview.

```sh
python3 -m toolkit build local/interview.mov local/reviewed.json local/final
```

Open `local/final/review.html` to watch the completed render. Keep the files together. If you revise the plan again, use a fresh destination for the next build.

## Independent commands

Each of these works with the original demo source and the same plan.

```sh
python3 -m toolkit dashboard demo/source.mp4 examples/plan.json local/decisions
python3 -m toolkit cutflow demo/source.mp4 examples/plan.json local/edit
python3 -m toolkit reels demo/source.mp4 examples/plan.json local/portrait
```

Import `timeline.fcpxml` in a test library using Final Cut Pro's XML import command. Keep the source at its original location. Check the framing, edit points and sync. Captions are an external SRT file produced by `reels` or `build`. They are neither burned into the MP4 nor embedded in the XML.

## Credentials

The toolkit needs no API keys and does not read `.env` files. [The example](../.env.example) documents a local model path. If you build a separate provider adapter, give that process its own key through your OS secret store or a scoped environment variable. Keep keys out of plans, prompts, logs, recordings, HTML and Git. Review provider terms, cost and permission to share content before sending anything.
