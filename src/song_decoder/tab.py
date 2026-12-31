"""Read a tab file and compare its notes with the recording."""

from pathlib import Path

import numpy as np
import yaml

from .analyze import NAMES, note_name


def note_to_midi(name: str) -> int:
    pitch = name.rstrip("0123456789")
    return NAMES.index(pitch) + 12 * (int(name[len(pitch):]) + 1)


def expand(entry: dict) -> list[dict]:
    """Turn a strummed chord into notes with the same time. Other notes stay as they are.

    `shape` gives one fret for each string, from string 6 to string 1. An `x` is a string that does not sound.
    An up stroke (`stroke: U`) sounds only strings 4 to 1.
    """
    if "shape" not in entry:
        return [entry]
    shape = str(entry["shape"])
    if len(shape) != 6:
        raise ValueError(f"{entry['t']} s: the shape {shape} must have 6 characters")
    low = 4 if entry.get("stroke") == "U" else 6
    frets = [(6 - i, int(f)) for i, f in enumerate(shape) if f != "x" and 6 - i <= low]
    notes = [{"t": entry["t"], "s": s, "f": f, "sure": entry["sure"]} for s, f in reversed(frets)]
    # The first note of the chord holds the labels.
    notes[0] |= {k: entry[k] for k in ("chord", "stroke") if k in entry}
    return notes


def load(path: Path) -> dict:
    """Load song.yaml and add the MIDI pitch, the length and the beat of each note."""
    song = yaml.safe_load(path.read_text())
    for section in song["sections"]:
        section["notes"] = [note for entry in section["notes"] for note in expand(entry)]
    strings = [note_to_midi(n) for n in song["tuning"]]
    changes = song.setdefault("changes", [{"bar": 1, "t": song["bar_one"], "bpm": song["bpm"], "beats": song["beats_per_bar"]}])
    notes = [n for section in song["sections"] for n in section["notes"]]
    for index, note in enumerate(notes):
        # Notes with the same time are one chord, so the length goes to the next later note.
        following = next((n for n in notes[index + 1 :] if n["t"] != note["t"]), None)
        note["midi"] = strings[note["s"] - 1] + note["f"]
        note["sounds"] = note["midi"] + note.get("bend", 0)
        note["dur"] = round((following["t"] if following else note["t"] + 0.7) - note["t"], 3)
        if note["dur"] <= 0:
            raise ValueError(f"Notes are out of order at {note['t']} s")
        # A song with one tempo has one entry in `changes`. A note can start a tenth of a beat before its bar.
        now = [c for c in changes if note["t"] >= c["t"] - 6 / c["bpm"]][-1:] or changes[:1]
        beats = (note["t"] - now[0]["t"]) * now[0]["bpm"] / 60
        bar = int((beats + 0.1) // now[0]["beats"])
        note["bar"] = bar + now[0]["bar"]
        note["beat"] = round(beats - bar * now[0]["beats"] + 1, 2)
    return song


def check(path: Path, folder: Path) -> list:
    """Fit harmonic templates to the lead stem and find each tab note in the result.

    A note passes if its pitch is one of the strongest pitches for a fifth of the time that it sounds.
    This finds wrong pitches. It cannot find a wrong string, because two strings can give one pitch.
    """
    import librosa
    from scipy.optimize import nnls

    song = load(path)
    y, sr = librosa.load(folder / "stems/lead.wav", sr=22050)
    hop, size = 441, 2048
    spectrum = np.abs(librosa.stft(y, n_fft=size, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=size)
    keep = (freqs > 140) & (freqs < 4000)
    pitches = list(range(48, 90))
    templates = []
    for midi in pitches:
        f0 = librosa.midi_to_hz(midi)
        shape = sum(np.exp(-0.5 * ((freqs - h * f0) / 14) ** 2) * 0.75 ** (h - 1) for h in range(1, 7))
        templates.append(shape / np.linalg.norm(shape))
    matrix = np.array(templates).T[keep]
    failed = []
    total = 0
    for section in song["sections"]:
        for note in section["notes"]:
            if note.get("tech") in ("dive", "x"):
                continue
            total += 1
            first = int((note["t"] + 0.01) * sr / hop)
            last = max(first + 2, int((note["t"] + min(note["dur"], 0.9)) * sr / hop))
            frames = [nnls(matrix, spectrum[keep, i])[0] for i in range(first, last)]
            # A chord needs more places in the list: two, and one more for each other note that sounds with it.
            others = sum(n["t"] == note["t"] and n is not note for n in section["notes"])
            hits = sum(note["sounds"] in [pitches[k] for k in np.argsort(-f)[: 2 + 2 * others]] for f in frames)
            if hits < max(1, 0.2 * len(frames)):
                heard = note_name(pitches[int(np.argmax(np.sum(frames, axis=0)))])
                failed.append(note)
                print(f"{note['t']:6.2f} s  tab {note_name(note['sounds'])}, recording {heard}")
    print(f"{total - len(failed)} of {total} notes agree with the recording.")
    return failed
