# Working on the toolkit

- Read the affected command, its tests and the [sample plan](examples/plan.json) before editing. Keep the Python runtime dependency-free unless the change explicitly calls for a dependency.
- Treat plan times as integer source frames. Include the start, exclude the end, and preserve the editor's order, including repeats. Keep frame rates rational until converting to an output format.
- Validate plans before export. Pass arguments to media tools as lists. Keep local inputs local, preserve source files and refuse to overwrite existing work.
- Use synthetic media in fresh directories. Keep real captions, private paths, credentials, model files and generated project data out of commits and logs.
- Run `python3 -m unittest discover -v` from the repository root. For workflow changes, also run `python3 -m toolkit demo demo` with a fresh destination and check the outputs.
- Report commands run, failures, skipped checks and platform limits. Distinguish XML validation from a successful import in Final Cut Pro.
- Update documentation and tests when behavior changes. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).
