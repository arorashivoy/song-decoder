# Song decoder

This project helps you learn a guitar part from a video link.
It finds the tuning, the key, the notes and the tone. Then it makes a practice page with a scrolling staff and tab, a player and Zoom G1 Four settings.

The tools measure the recording. A person, or Claude, reads the measurements and writes the tab.

## Requirements

- macOS with Apple silicon (tested) and [uv](https://docs.astral.sh/uv/)
- `ffmpeg` and `deno` (`brew install ffmpeg deno`)

## Decode a song

1. Get the video, split the audio and analyze it.

   ```sh
   uv run decode run "https://youtube.com/shorts/fzx-IIQ-J6Q" --slug desperado-lizzie
   ```

   You can also give a local video file, for example a saved Instagram reel.

2. Draw the pitch of the lead guitar for a few seconds.

   ```sh
   uv run decode plot work/desperado-lizzie 14 18
   ```

3. Look at the fretting hand at the time of each note. The crop is `width:height:x:y` in video pixels.

   ```sh
   uv run decode frames work/desperado-lizzie 14.1,14.3,14.6 --crop 480:260:500:1080 --columns 3
   ```

4. Write the notes in `songs/<slug>/song.yaml`. Use `songs/desperado-lizzie/song.yaml` as the example.

5. Compare the tab with the recording.

   ```sh
   uv run decode check songs/desperado-lizzie/song.yaml work/desperado-lizzie
   ```

6. Make the practice page.

   ```sh
   uv run decode render songs/desperado-lizzie/song.yaml
   ```

On the page, the space between notes is proportional to time. Thus the play bar moves at a constant speed and meets each note on time.
The stems on the staff do not show the rhythm. The spacing shows it.

The **Sheet PDF** button shows the full part on A4 pages and saves it as a PDF. The button needs an internet connection.
`songs/desperado-lizzie/sheet.pdf` is a saved copy.

## Limits

- `check` finds wrong pitches. It cannot find a wrong string, because two strings can give the same pitch. The video frames show the string.
- The stem split is not perfect. `lead.wav` contains everything except drums and bass.
- The amp settings are a starting point. The tools cannot read the settings of a pedal from a recording.

`work/` holds the downloaded video and audio. Git ignores it. Do not commit it.
