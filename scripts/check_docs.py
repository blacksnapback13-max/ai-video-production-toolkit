"""Check local Markdown links in a checkout or an extracted source ZIP."""
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
tracked = None
if (root / ".git").exists():
    tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0"))
    pages = [root / name for name in tracked if name.endswith(".md")]
else:
    # Limit the archive check to the bundled guides and templates, without scanning media folders.
    pages = [page for pattern in ("*.md", "documentation/*.md", ".github/**/*.md")
             for page in root.glob(pattern) if page.is_file() and page.resolve().is_relative_to(root)]

count = 0
for page in sorted(pages):
    name = page.relative_to(root)
    for href in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
        url = urlsplit(href)
        if url.scheme == "https" or href.startswith("#"):
            continue
        target = (page.parent / unquote(url.path)).resolve()
        if (not target.is_relative_to(root) or not target.is_file()
                or (tracked is not None and str(target.relative_to(root)) not in tracked)):
            raise SystemExit(f"{name} has a broken link to {href}")
        count += 1
print(f"Checked {count} local links.")
