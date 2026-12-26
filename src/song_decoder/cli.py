"""Command line: decode run | plot | frames | check | library."""

import argparse
import os
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")


def main() -> None:
    parser = argparse.ArgumentParser(prog="decode", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("run", help="fetch a link, split the stems and analyze them")
    p.add_argument("source", help="a video link or a local file")
    p.add_argument("--slug", help="the folder name under work/")

    p = sub.add_parser("plot", help="draw the pitch contour of the guitar stem")
    p.add_argument("folder", type=Path)
    p.add_argument("start", type=float)
    p.add_argument("end", type=float)
    p.add_argument("--low", type=int, default=45, help="lowest MIDI note")
    p.add_argument("--high", type=int, default=85, help="highest MIDI note")

    p = sub.add_parser("frames", help="make a sheet of fretboard frames")
    p.add_argument("folder", type=Path)
    p.add_argument("times", help="comma-separated seconds, or start:end:step")
    p.add_argument("--crop", required=True, help="width:height:x:y in source pixels")
    p.add_argument("--columns", type=int, default=2)

    p = sub.add_parser("check", help="compare a tab file with the recording")
    p.add_argument("song", type=Path, help="songs/<slug>/song.yaml")
    p.add_argument("folder", type=Path)

    p = sub.add_parser("library", help="build the song library from all tab files")
    p.add_argument("--songs", type=Path, default=Path("songs"))
    p.add_argument("--out", type=Path, default=Path("library"))

    args = parser.parse_args()
    if args.command == "run":
        from . import analyze, media

        folder = media.fetch(args.source, args.slug)
        print(f"Fetched into {folder}. The stem split takes about one minute.")
        media.separate(folder)
        result = analyze.analyze(folder)
        print({k: v for k, v in result.items() if k not in ("guitar", "bass")})
    elif args.command == "plot":
        from .analyze import plot

        out = args.folder / f"plot_{args.start:g}_{args.end:g}.png"
        plot(args.folder, args.start, args.end, out, args.low, args.high)
        print(out)
    elif args.command == "frames":
        import numpy as np

        from .frames import sheet

        if ":" in args.times:
            a, b, step = map(float, args.times.split(":"))
            times = list(np.arange(a, b, step))
        else:
            times = [float(t) for t in args.times.split(",")]
        out = args.folder / f"frames_{times[0]:.2f}_{times[-1]:.2f}.jpg"
        sheet(args.folder, times, args.crop, out, args.columns)
        print(out)
    elif args.command == "check":
        from .tab import check

        check(args.song, args.folder)
    elif args.command == "library":
        from .render import build

        for path in build(args.songs, args.out):
            print(path)
