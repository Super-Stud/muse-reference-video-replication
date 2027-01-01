#!/usr/bin/env python3
"""Build a source-versus-generated comparison image at matching timestamps."""

from __future__ import annotations

import argparse
import math
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# Keep the skill directory free of generated Python cache files.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from analyze_ref import draw_center, extract_frame, font, probe, scaled
    from PIL import Image, ImageDraw
except ImportError as exc:
    sys.exit(f"Missing dependency: {exc}. Install Pillow and keep both scripts in the same directory.")


def parse_times(value):
    result = []
    try:
        for part in value.split(","):
            t = float(part.strip())
            if not math.isfinite(t) or t < 0:
                raise ValueError
            result.append(t)
    except ValueError:
        raise argparse.ArgumentTypeError("use comma-separated non-negative seconds, e.g. 0.5,1.2,2.5,3.2")
    if not result:
        raise argparse.ArgumentTypeError("at least one timestamp is required")
    if len(result) > 24:
        raise argparse.ArgumentTypeError("use at most 24 timestamps per comparison")
    return result


def positive_int(value):
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be an integer")
    if n < 120 or n > 1920:
        raise argparse.ArgumentTypeError("must be between 120 and 1920")
    return n


def fmt(t):
    return f"{t:g}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Source/reference video")
    parser.add_argument("--generated", required=True, help="Generated video")
    parser.add_argument("--times", required=True, type=parse_times,
                        help="Comma-separated timestamps in seconds, e.g. 0.5,1.2,2.5,3.2")
    parser.add_argument("--generated-times", type=parse_times,
                        help="Optional different timestamps for the generated video (same count as --times)")
    parser.add_argument("--out", default="compare.jpg", help="Output .jpg, .jpeg, or .png (default: compare.jpg)")
    parser.add_argument("--height", type=positive_int, default=480,
                        help="Frame height in pixels (default: 480)")
    args = parser.parse_args()

    try:
        missing = [n for n in ("ffmpeg", "ffprobe") if shutil.which(n) is None]
        if missing:
            raise RuntimeError("Missing required executable(s): " + ", ".join(missing) + ". Install FFmpeg.")
        out = Path(args.out)
        if out.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            raise RuntimeError("--out must end in .jpg, .jpeg, or .png")
        if any(out.resolve() == Path(p).resolve() for p in (args.source, args.generated)):
            raise RuntimeError("Output would overwrite an input video.")

        src_times = args.times
        gen_times = args.generated_times if args.generated_times is not None else args.times
        if len(src_times) != len(gen_times):
            raise RuntimeError("--generated-times must contain the same number of timestamps as --times")

        clips = [("src", args.source, src_times), ("gen", args.generated, gen_times)]
        infos = []
        for label, path, times in clips:
            info = probe(path)
            for t in times:
                if t >= info["duration"]:
                    raise RuntimeError(
                        f"Timestamp {fmt(t)}s is outside {label} video {path} "
                        f"(duration {info['duration']:.3f}s)"
                    )
            infos.append(info)

        rows = []
        with tempfile.TemporaryDirectory(prefix="compare_clips_") as temp:
            for (label, path, times), info in zip(clips, infos):
                def grab(t, path=path, info=info):
                    return scaled(extract_frame(path, info, t, temp), args.height)
                with ThreadPoolExecutor(max_workers=4) as pool:
                    rows.append(list(pool.map(grab, times)))

        count = len(src_times)
        columns = [max(rows[r][c].width for r in range(2)) for c in range(count)]
        gap = 8
        header = max(42, round(args.height * 0.1))

        # Ensure narrow portrait tiles have enough room for their timestamp headers.
        header_font_size = max(16, min(30, round(header * 0.52)))
        min_width = 160
        columns = [max(w, min_width) for w in columns]

        width = sum(columns) + gap * (count + 1)
        height = 2 * (header + args.height) + gap * 3
        canvas = Image.new("RGB", (width, height), (18, 20, 24))
        d = ImageDraw.Draw(canvas)

        for r, (label, _, times) in enumerate(clips):
            y = gap + r * (header + args.height + gap)
            x = gap
            for c, t in enumerate(times):
                cw = columns[c]
                d.rectangle([x, y, x + cw - 1, y + header - 1], fill=(35, 38, 45))
                text = f"{label} t={fmt(t)}s"
                size = header_font_size
                fnt = font(size, bold=True)
                while size > 8 and d.textlength(text, font=fnt) > cw - 12:
                    size -= 1
                    fnt = font(size, bold=True)
                draw_center(d, (x, y, x + cw, y + header), text, fnt, (255, 224, 70))
                im = rows[r][c]
                canvas.paste(im, (x + (cw - im.width) // 2, y + header))
                x += cw + gap

        out.parent.mkdir(parents=True, exist_ok=True)
        if out.suffix.lower() == ".png":
            canvas.save(out, format="PNG")
        else:
            canvas.save(out, format="JPEG", quality=94, subsampling=0)
        print(f"Saved {out} ({width}x{height})")
        print(f"Top: source {args.source} | Bottom: generated {args.generated}")
        print("Source times: " + ", ".join(f"{fmt(t)}s" for t in src_times))
        print("Generated times: " + ", ".join(f"{fmt(t)}s" for t in gen_times))
        return 0
    except (RuntimeError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
