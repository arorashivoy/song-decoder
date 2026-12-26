"""Write a self-contained practice page from a tab file."""

import json
from pathlib import Path

from .tab import load


def render(path: Path) -> Path:
    song = load(path)
    data = json.dumps(song, ensure_ascii=False).replace("</", "<\\/")
    template = (Path(__file__).parent / "page.html").read_text()
    out = path.parent / "breakdown.html"
    out.write_text(template.replace("__TITLE__", f"{song['title']} lead guitar").replace("__SONG__", data))
    return out
