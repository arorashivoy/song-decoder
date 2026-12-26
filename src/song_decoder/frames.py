"""Cut labelled frames of the fretting hand, to see where each note is played."""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw


def sheet(folder: Path, times: list, crop: str, out: Path, columns: int = 2,
          labels: list | None = None, width: int = 900) -> None:
    """crop is an ffmpeg crop: width:height:x:y in source pixels."""
    tiles = []
    for i, t in enumerate(times):
        png = folder / "_frame.png"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(folder / "video.mp4"),
             "-frames:v", "1", "-vf", f"crop={crop},scale={width}:-1:flags=lanczos", str(png)],
            check=True,
        )
        tile = Image.open(png).convert("RGB")
        text = f"{t:.2f}s" + (f"  {labels[i]}" if labels else "")
        draw = ImageDraw.Draw(tile)
        draw.rectangle([0, 0, 12 + 11 * len(text), 26], fill="black")
        draw.text((6, 3), text, fill="yellow", font_size=18)
        tiles.append(tile)
        png.unlink()
    w, h = tiles[0].size
    rows = -(-len(tiles) // columns)
    canvas = Image.new("RGB", (w * columns, h * rows))
    for i, tile in enumerate(tiles):
        canvas.paste(tile, (w * (i % columns), h * (i // columns)))
    canvas.save(out, quality=90)
