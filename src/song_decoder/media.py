"""Fetch a video, extract its audio and split the audio into stems."""

import json
import re
import subprocess
from pathlib import Path

WORK = Path("work")


def slugify(text: str) -> str:
    text = re.sub(r"#\w+", "", text)
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "song"


def fetch(source: str, slug: str | None = None) -> Path:
    """Get a link or a local file into work/<slug>/ as video.mp4 and audio.wav."""
    from yt_dlp import YoutubeDL

    local = Path(source).expanduser()
    if local.is_file():
        info = {"title": local.stem, "webpage_url": str(local)}
    else:
        with YoutubeDL({"quiet": True, "noplaylist": True}) as ydl:
            info = ydl.extract_info(source, download=False)
    folder = WORK / (slug or slugify(info.get("title") or "song"))
    folder.mkdir(parents=True, exist_ok=True)
    video = folder / "video.mp4"
    if local.is_file():
        video.write_bytes(local.read_bytes())
    elif not video.exists():
        options = {
            "quiet": True,
            "noplaylist": True,
            "format": "bv*[height<=1920]+ba/b",
            "merge_output_format": "mp4",
            "outtmpl": str(folder / "video.%(ext)s"),
        }
        with YoutubeDL(options) as ydl:
            ydl.download([source])
    keep = ("title", "uploader", "webpage_url", "duration", "description", "track", "artist")
    (folder / "info.json").write_text(json.dumps({k: info.get(k) for k in keep}, indent=2))
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(video), "-ac", "2", "-ar", "44100",
         str(folder / "audio.wav")],
        check=True,
    )
    return folder


def separate(folder: Path) -> None:
    """Split audio.wav into guitar, bass, drums, vocals, piano and other, plus lead."""
    import soundfile as sf
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    out = folder / "stems"
    if (out / "lead.wav").exists():
        return
    out.mkdir(exist_ok=True)
    samples, rate = sf.read(folder / "audio.wav", always_2d=True)
    mix = torch.tensor(samples.T, dtype=torch.float32)
    mean, std = mix.mean(), mix.std()
    model = get_model("htdemucs_6s")
    stems = apply_model(model, ((mix - mean) / std)[None], device="cpu")[0] * std + mean
    for name, stem in zip(model.sources, stems):
        sf.write(out / f"{name}.wav", stem.T.numpy(), rate)
    # The model often moves parts of a lead guitar into other stems.
    # lead.wav keeps everything except drums and bass, so that no guitar note is lost.
    lead = sum(s for n, s in zip(model.sources, stems) if n not in ("drums", "bass"))
    sf.write(out / "lead.wav", lead.T.numpy(), rate)
