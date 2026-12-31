# Six-month roadmap

These are proposed milestones from the first public release. Scope may change with real editor reports. [Current behavior](README.md) is documented separately.

| Month | Work | Acceptance check |
| --- | --- | --- |
| 1 | Stabilize onboarding and the plan format. | Run the demo from clean macOS and Linux checkouts. Add five malformed-plan fixtures and publish a compatibility table. |
| 2 | Give local agents a safe validation workflow. | Prototype one read-only MCP tool that validates a plan against supplied metadata. Test malformed input and confirm the tool cannot open media, execute commands or write files. |
| 3 | Verify the Final Cut Pro handoff. | Record manual import results for 24, 25 and 30000/1001 fps with a scratch library. Check timecode, duration, audio sync and relinking. |
| 4 | Improve transcript-based short edits. | Test three languages with synthetic or permission-cleared samples. Compare a pause-aware grouping option against one cut per cue and document corrections needed. |
| 5 | Reduce render overhead. | Benchmark 1, 8 and 32 cuts on a documented machine. Compare peak memory, elapsed time and decoded frame order. Publish a reproducible contributor benchmark. |
| 6 | Prepare a stable release candidate. | Repeat clean installs, audit dependencies and permissions, publish migration notes, run the release checklist and document unresolved compatibility gaps before tagging. |

## First month

The [browser example and local walkthrough](documentation/first-run.md) are available. The [validator](documentation/development.md) covers [six malformed plans](tests/test_validate.py). The next checks are installation from a release archive and an in-app import using a scratch library. A useful [first-run report](https://github.com/blacksnapback13-max/ai-video-production-toolkit/issues/new?template=first-run.yml) names the step you tried and the first unexpected result.

## Maintenance practice

The maintainer will review timing changes against the same synthetic fixtures for both exporters, reproduce incoming issues with sanitized data and record compatibility changes in the change log. Contributions are welcome at any stage. See [how to contribute](CONTRIBUTING.md).
