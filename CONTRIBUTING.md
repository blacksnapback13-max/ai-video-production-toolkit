# Contributing to the toolkit

Editors can help by describing a cut that lands on the wrong frame. Developers can turn that example into a regression test. Both start with a small, reproducible edit.

## Try the demo

From the repository root, use Python 3.10 or newer with FFmpeg, the libx264 encoder, and FFprobe on your path. The demo uses synthetic material and needs no model or credentials.

```sh
python3 -m unittest discover -v
python3 -m toolkit demo demo
```

Use a fresh output directory for each run. Open `demo/review.html` locally. Check which tests ran and which were skipped. If you test an import in Final Cut Pro, use a scratch library and record the app version.

## Report a problem

- Search existing issues first. For a security concern, use [private reporting](SECURITY.md).
- Start from the [sample plan](examples/plan.json). Give the smallest change that reproduces the problem, plus your OS, Python and FFmpeg versions.
- Identify the exact discrepancy. For example, at 24 fps, source frames 12 through 59 contribute 48 frames. The next cut should begin at two seconds in the output.
- Replace paths, captions and filenames with invented values. Keep client media, raw logs, generated XML and credentials out of issues.

## Send a change

1. Fork the repository and create a branch for one change. Discuss changes to the shared plan format in an issue first so contributors can check compatibility across all three tools.
2. Add a regression test for a bug or a small synthetic case for a new behavior. For timing changes, check the video, captions and timeline against the same frame counts.
3. Run the commands above. Update examples and documentation if a command or output changes.
4. Inspect the staged diff, including binary files. Open a pull request with the user-visible result, tests run, skips and any remaining limitations.

Follow the [code of conduct](CODE_OF_CONDUCT.md). Submit only work you have the right to contribute under the project's [MIT license](LICENSE). Identify any third-party material and its license in the pull request.
