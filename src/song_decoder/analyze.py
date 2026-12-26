"""Measure tuning offset, key, tempo and notes from the stems."""

import json
from pathlib import Path

import numpy as np

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
MINOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]


def note_name(midi: float) -> str:
    midi = int(round(midi))
    return f"{NAMES[midi % 12]}{midi // 12 - 1}"


def rank_keys(chroma) -> list:
    """Correlate a 12-bin pitch profile with the Krumhansl key profiles."""
    scores = []
    for tonic in range(12):
        for mode, profile in (("major", MAJOR), ("minor", MINOR)):
            r = np.corrcoef(np.roll(profile, tonic), chroma)[0, 1]
            scores.append((f"{NAMES[tonic]} {mode}", round(float(r), 3)))
    return sorted(scores, key=lambda s: -s[1])


def contour(path: Path, fmin: float, fmax: float):
    """Return times, MIDI pitch (nan if unvoiced) and voicing probability."""
    import librosa

    y, sr = librosa.load(path, sr=22050)
    f0, _, prob = librosa.pyin(y, sr=sr, fmin=fmin, fmax=fmax, frame_length=2048, hop_length=256)
    return librosa.times_like(f0, sr=sr, hop_length=256), librosa.hz_to_midi(f0), prob


def transcribe(path: Path) -> list:
    """Return polyphonic note guesses from Basic Pitch."""
    from basic_pitch.inference import predict

    _, _, events = predict(str(path), onset_threshold=0.5, frame_threshold=0.3,
                           minimum_note_length=80)
    return [
        {"t": round(float(a), 3), "dur": round(float(b - a), 3), "midi": int(p),
         "note": note_name(p), "level": round(float(v), 2)}
        for a, b, p, v, _ in sorted(events)
    ]


def analyze(folder: Path) -> dict:
    import librosa

    guitar, bass = folder / "stems/lead.wav", folder / "stems/bass.wav"
    mix, sr = librosa.load(folder / "audio.wav", sr=22050)
    drums, _ = librosa.load(folder / "stems/drums.wav", sr=22050)
    chroma = sum(
        librosa.feature.chroma_cqt(y=librosa.load(p, sr=22050)[0], sr=sr).mean(axis=1)
        for p in (guitar, bass)
    )
    times, midi, prob = contour(guitar, 70, 1400)
    voiced = midi[(prob > 0.5) & ~np.isnan(midi)]
    # The median distance from the nearest semitone. Bends spread it but do not move it much.
    cents = float(np.median((voiced - np.round(voiced)) * 100)) if len(voiced) else 0.0
    result = {
        "tuning_offset_cents": round(cents, 1),
        "keys": rank_keys(chroma)[:4],
        "tempo_mix": round(float(np.atleast_1d(librosa.beat.beat_track(y=mix, sr=sr)[0])[0]), 1),
        "tempo_drums": round(float(np.atleast_1d(librosa.beat.beat_track(y=drums, sr=sr)[0])[0]), 1),
        "guitar": transcribe(guitar),
        "bass": transcribe(bass),
    }
    np.savez(folder / "contour.npz", t=times, midi=midi, prob=prob)
    (folder / "analysis.json").write_text(json.dumps(result, indent=1))
    return result


def plot(folder: Path, start: float, end: float, out: Path, low: int = 45, high: int = 85) -> None:
    """Draw the guitar pitch contour on a semitone grid, for reading by eye."""
    import librosa
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    y, sr = librosa.load(folder / "stems/lead.wav", sr=22050)
    cqt = np.abs(librosa.cqt(y, sr=sr, hop_length=256, fmin=librosa.midi_to_hz(40),
                             n_bins=60 * 3, bins_per_octave=36))
    data = np.load(folder / "contour.npz")
    fig, ax = plt.subplots(figsize=(20, 10))
    t = np.arange(cqt.shape[1]) * 256 / sr
    keep = (t >= start) & (t <= end)
    ax.pcolormesh(t[keep], 40 + np.arange(180) / 3, librosa.amplitude_to_db(cqt[:, keep], ref=np.max),
                  cmap="magma", vmin=-50)
    sel = (data["t"] >= start) & (data["t"] <= end) & (data["prob"] > 0.1)
    ax.plot(data["t"][sel], data["midi"][sel], "c.", ms=3)
    ax.set_yticks(range(45, 88), [note_name(m) for m in range(45, 88)], fontsize=8)
    ax.set_xticks(np.arange(np.ceil(start * 10) / 10, end, 0.1))
    ax.tick_params(axis="x", rotation=90)
    ax.grid(alpha=0.25)
    ax.set_ylim(low - 0.5, high + 0.5)
    ax.set_xlim(start, end)
    onsets = librosa.onset.onset_detect(y=y, sr=sr, hop_length=256, units="time")
    for t0 in onsets[(onsets >= start) & (onsets <= end)]:
        ax.axvline(t0, color="lime", lw=0.8, ls=":")
    fig.tight_layout()
    fig.savefig(out, dpi=80)
    plt.close(fig)
