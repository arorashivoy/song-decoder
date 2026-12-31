# Read a tab from a video

Use these scripts if the video shows the tab on the screen. Run each one from the project folder with
`uv run --with opencv-python-headless python tools/tab_video/<script>`. The scripts write to `work/<song>`.

## A tab that moves with a coloured cursor (Mr. Tabs videos)

1. `pages.py <video> <folder> <top> <height> <fps>` saves one clean picture for each tab page, and the cursor times. The top and the height must be even numbers.
2. `tabocr.py <folder>` reads the numbers with the pictures in `digits/`. Set `Y0` to the height of the first tab line in the picture. Set `NOSPLIT=1` if the video never shows two tabs next to each other.
3. `tabnotes.py <folder>` gives each number a time and finds slides, hammer-ons and vibrato. Set `ARC=34` if it misses hammer-ons.
4. `tab2yaml.py` turns the result into note lines. Add the bends by hand from the pictures.

## Two fixed lines with a green marker (GuitarZero2Hero videos)

1. `marker.py <video> <folder> <limit> <y0> <y1> <y2> <y3>` follows the marker and saves one picture for each pass over the page. The four heights are the top and the bottom of the two lines. The limit is 4 for a faint marker and 8 for a clear one.
2. `unique.py <folder>` finds the different pages. Read them by eye.
3. `stops.py <folder>` lists the time and the place of each marker stop. In the two songs that used it, the sound came 0.09 s after the marker.

## Check

`pitch_check.py <song.yaml> <folder>` compares the pitch of each note with `mono.wav` in the folder. It prints the share of notes that agree in each section.
