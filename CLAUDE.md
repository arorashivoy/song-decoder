# Decode a song for Shivoy

Follow the steps in `README.md`. These rules come from the first song.

- Use the plot and the frames together. The plot gives the pitch, and the frames give the string and the fret.
- Read frets from the inlays. A finger presses just behind the fret wire, on the body side.
- The visible fingertip looks about one string too high, because the finger curves over the string.
- A pitch that glides up while the hand stays still is a bend. A pitch that glides while the hand moves is a slide.
- Look at both hands. A picking hand over the neck in a fast run means tapping.
- Basic Pitch misses fast runs. For notes under 0.12 s, use the template fit in `tab.py` with short frames.
- Mark each note `sure: high` only if the plot and the frames agree. If not, use `medium`.
- The pedal is a Zoom G1 Four or G1X Four. A patch holds 5 effects. Use only names and parameters from the
  [Zoom effects list](https://zoomcorp.com/documents/44/E_G1FOUR_FX-list.pdf).
- Say which settings are measured and which are a guess.
- Write page text in Simplified Technical English.
- Add every new song to the one Song library artifact. Do not make a new artifact for a song. `README.md` gives the link and the steps.
- If the video shows a tab, read the strings and frets from it. Take the times from the recording, not from the marker on the screen.
- Find the beat first (drums and bass notes), then put the notes on the sixteenth-note or triplet grid of that beat.
