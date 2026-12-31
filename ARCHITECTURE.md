# Architecture

The unit of exchange is an ordered list of half-open source frame ranges. A plan carries no path, media or credentials. The caller selects the source separately.

```mermaid
flowchart LR
  A[Local MOV or MP4] --> B[FFprobe]
  A --> C[Optional whisper.cpp]
  C --> D[Source SRT]
  D --> E[Draft JSON]
  E --> F[839 AI Dashboard]
  F --> G[Reviewed JSON]
  G --> H[Plan validation]
  B --> H
  H --> I[839 CutFlow]
  H --> J[839 Reels Engine]
  I --> K[Linked FCPXML]
  J --> L[Portrait MP4 and optional SRT]
  L --> M[Local review page]
  M --> G
```

## Timing

For each cut, `length = end - start`. Output offset is the sum of preceding lengths. CutFlow adds the source timecode origin to each input start. It writes the output offset separately. Reels Engine seeks once per cut, trims by frame count and concatenates in plan order. Audio boundaries and SRT milliseconds are rounded from cumulative frame positions to limit drift.

A plan at 30000/1001 fps keeps that fraction all the way to the exporters. Drop-frame timecode changes frame labels, not the underlying frame rate. See the [timecode tests](tests/test_cutflow.py).

## Boundaries

The browser receives the plan, technical metadata and tool availability. It cannot select arbitrary local paths or run shell commands. Saving a revision downloads JSON. The CLI makes a new export after validation. `build` also supplies a sibling MP4 for playback. There is no local HTTP server.

Use a new output directory for every attempt. Failed exports may leave partial files there. The CLI does not replace prior work or alter its input. The editor and renderer both use a portrait fill, but use different output dimensions and scaling implementations.

## Provenance

This project starts a separate public history. It adapts studio practices from a local project dashboard, a Python FCPXML workflow and short-form production tools. The [earlier online pipeline](https://github.com/blacksnapback13-max/auto-reels-pipeline) is a separate Node.js project. Its hosted backend, private configuration and Git history are outside this distribution.

The public dashboard focuses on tool checks and review. It does not administer local services, AI accounts or MCP servers. CutFlow builds XML directly with Python. No third-party editor bridge, XML DTD, model weights, font collection or client asset is bundled. See [dependencies](documentation/dependencies.md).
