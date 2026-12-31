# Song decoder

This project helps you learn a guitar part from a video link.
It finds the tuning, the key, the notes and the tone. Then it adds the song to one song library, with a scrolling staff and tab, a player and Zoom G1 Four settings.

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

   Notes with the same time are one chord. `tech: x` is a hit on muted strings.
   For a strummed chord, write one entry: `{t: 1.5, chord: Am, shape: "x02210", stroke: D, sure: high}`.
   The shape goes from string 6 to string 1. An up stroke (`stroke: U`) sounds strings 4 to 1.
   If a section stands at a different time than in the video, give its real time in `video`.
   If the tempo or the length of the bars changes, add a `changes` list with one entry for each change: `{bar: 27, t: 72.92, bpm: 100, beats: 4}`. See `songs/neon/song.yaml`.
   If the video shows a tab, use the scripts in `tools/tab_video`.
   `check` is strict for chords, so also compare the times of the notes with the recording.

6. Build the library from all songs.

   ```sh
   uv run decode library
   ```

7. Look at the library in a browser. The page reads its data files, so it needs a local server.

   ```sh
   python3 -m http.server -d library
   ```

8. Update the song library artifact. See the next section.

## The song library

All songs are in one artifact: [Song library](https://claude.ai/artifact/GCJU7pK6wGLQTJQXb7eJ8k), slug `7b0d06b0-2fa0-49e4-b68a-648bbc95bc8d`.
Do not make a new artifact for a new song.

| File in `library/` | Content |
| --- | --- |
| `index.html` | The page for the list and for each song. It comes from `src/song_decoder/page.html`. |
| `songs.json` | One summary for each song. |
| `songs/<slug>.json` | One full song. A song without a tab has the tutorial and the tone. |
| `plan.json` | The practice plan. It comes from `plan.yaml`. |

To add a song, Claude does these steps:

1. Pull `main`. The library contains only the songs that are in this folder.
2. Add `songs/<slug>/song.yaml`, with the `added` date. Use small letters, digits and hyphens in the slug.
3. Run `uv run decode library`.
4. Compare `library/songs/` with the files of the artifact (`list_files`). If the artifact has a song that is not here, stop and find its `song.yaml` first.
5. Send `songs.json` and the new `songs/<slug>.json` with `publish_files`, the slug above and the live `base_version`. If `page.html` changed, also send `index.html`.
6. Commit and push the new song folder.

### A song without a tab, and the practice plan

- A `song.yaml` without `sections` is a song to learn. It needs a `tutorial` with `title`, `by`, `url` and `why`. It also needs `pickup_short`, `tone_knob`, `pickup` and `patch`. Its page shows the tutorial and the tone. When the tab is ready, add the `sections`.
- `plan.yaml` holds the practice plan. The page shows it at `#plan`. Send it to the artifact as `plan.json`.

A link to one song is the artifact link with `#<slug>` at the end.

## The practice page

On the page, the space between notes is proportional to time. Thus the play bar moves at a constant speed and meets each note on time.
The stems on the staff do not show the rhythm. The spacing shows it.

The **Sheet PDF** button shows the full part on A4 pages and saves it as a PDF. The button needs an internet connection.
`songs/desperado-lizzie/sheet.pdf` is a saved copy.

## Limits

- `check` finds wrong pitches. It cannot find a wrong string, because two strings can give the same pitch. The video frames show the string.
- The stem split is not perfect. `lead.wav` contains everything except drums and bass.
- The amp settings are a starting point. The tools cannot read the settings of a pedal from a recording.

`work/` holds the downloaded video and audio. Git ignores it. Do not commit it.
Git also ignores `library/`, because `decode library` makes it again.
