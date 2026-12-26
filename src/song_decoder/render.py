"""Build the song library: one page, a list of all songs and one data file for each song."""

import json
import re
import shutil
from pathlib import Path

from .tab import load


def build(songs: Path, out: Path) -> list[Path]:
    """Write the library from every songs/<slug>/song.yaml. The output folder is made again each time."""
    summaries = []
    if out.exists():
        if not (out / "songs.json").exists():
            raise ValueError(f"{out} is not a library folder, so it stays as it is")
        shutil.rmtree(out)
    (out / "songs").mkdir(parents=True)
    for path in sorted(songs.glob("*/song.yaml")):
        slug = path.parent.name
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            raise ValueError(f"{slug}: use only small letters, digits and hyphens in the folder name")
        song = load(path)
        song["added"] = str(song["added"])
        notes = [n for s in song["sections"] for n in s["notes"] if n.get("tech") != "dive"]
        summaries.append(
            {
                "slug": slug,
                **{k: song[k] for k in ("title", "artist", "version", "key", "bpm", "added")},
                "tuning": song["tuning_name"],
                "shape": [[round(n["t"], 2), round(n["dur"], 2), n["midi"]] for n in notes],
            }
        )
        (out / "songs" / f"{slug}.json").write_text(json.dumps(song, ensure_ascii=False))
    summaries.sort(key=lambda s: s["added"], reverse=True)
    lines = ",\n".join(json.dumps(s, ensure_ascii=False) for s in summaries)
    (out / "songs.json").write_text(f"[\n{lines}\n]\n")
    shutil.copy(Path(__file__).parent / "page.html", out / "index.html")
    return sorted(p for p in out.rglob("*") if p.is_file())
