"""Build the song library: one page, a list of all songs and one data file for each song."""

import json
import re
import shutil
from pathlib import Path

import yaml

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
        raw = yaml.safe_load(path.read_text())
        if "sections" not in raw:
            # A song to learn that has no tab yet. Its page shows the tutorial and the tone.
            keys = ("title", "artist", "version", "key", "bpm", "level", "tutorial")
            entry = {k: raw[k] for k in keys if k in raw}
            summaries.append({"slug": slug, **entry, "added": str(raw["added"]), "tuning": raw["tuning_name"]})
            raw["added"] = str(raw["added"])
            (out / "songs" / f"{slug}.json").write_text(json.dumps(raw, ensure_ascii=False))
            continue
        song = load(path)
        song["added"] = str(song["added"])
        notes = [n for s in song["sections"] for n in s["notes"] if n.get("tech") not in ("dive", "x")]
        summaries.append(
            {
                "slug": slug,
                **{k: song[k] for k in ("title", "artist", "version", "key", "bpm", "added")},
                "tuning": song["tuning_name"],
                **({"level": song["level"]} if "level" in song else {}),
                "shape": [[round(n["t"], 2), round(n["dur"], 2), n["midi"]] for n in notes],
            }
        )
        (out / "songs" / f"{slug}.json").write_text(json.dumps(song, ensure_ascii=False))
    summaries.sort(key=lambda s: s["added"], reverse=True)
    lines = ",\n".join(json.dumps(s, ensure_ascii=False) for s in summaries)
    (out / "songs.json").write_text(f"[\n{lines}\n]\n")
    plan = songs.parent / "plan.yaml"
    if plan.exists():
        (out / "plan.json").write_text(json.dumps(yaml.safe_load(plan.read_text()), ensure_ascii=False))
    shutil.copy(Path(__file__).parent / "page.html", out / "index.html")
    return sorted(p for p in out.rglob("*") if p.is_file())
