# Dependencies and attribution

The [MIT license](../LICENSE) covers this repository's original work. Install external programs separately. Their code, binaries, model weights and editor resources are outside this distribution.

| Component | Role and license |
| --- | --- |
| [Python](https://docs.python.org/3/license.html) | Standard library runtime under the PSF license and applicable notices. |
| [FFmpeg and FFprobe](https://ffmpeg.org/legal.html) | External executables. The applicable LGPL or GPL terms depend on build flags and included libraries. The tested local FFmpeg 8.1 build reported GPL v3 or later. |
| [x264](https://www.videolan.org/developers/x264.html) | H.264 encoder used through FFmpeg. GPL or a separate commercial license. |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp/blob/master/LICENSE) | Optional MIT-licensed local speech engine. Check the source and license of your chosen weights separately. |
| Final Cut Pro | Optional proprietary editor from Apple. A local DTD test reads installed resources when available. No Apple files are copied here. |
| [checkout](https://github.com/actions/checkout/blob/main/LICENSE) and [setup-python](https://github.com/actions/setup-python/blob/main/LICENSE) | MIT-licensed GitHub Actions pinned to commits in the [test workflow](../.github/workflows/test.yml). |

No external MCP server or hosted provider is part of this release. The [demo generator](../toolkit/sample.py) draws original synthetic frames. The banner, preview, screenshots and animations use those frames and the local dashboard. No customer recordings, stock footage, music or third-party font files are included.
