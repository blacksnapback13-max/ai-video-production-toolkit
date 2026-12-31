"""Check local Markdown links offline, including on forks."""
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0"))
count = 0
for name in sorted(tracked):
    if not name.endswith(".md"):
        continue
    page = root / name
    for href in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
        url = urlsplit(href)
        if url.scheme == "https" or href.startswith("#"):
            continue
        target = (page.parent / unquote(url.path)).resolve()
        if not target.is_relative_to(root) or str(target.relative_to(root)) not in tracked or not target.is_file():
            raise SystemExit(f"{name} has a broken link to {href}")
        count += 1
print(f"Checked {count} local links.")
