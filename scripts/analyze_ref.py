#!/usr/bin/env python3
"""Measure a reference video and export frames, a coordinate grid, audio, and a report."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageStat
except ImportError:
    sys.exit("Pillow is required. Install it with: python3 -m pip install Pillow")

MAX_CONTACT_FRAMES = 48
DARK_THRESHOLD = 16.0


def run(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        detail = proc.stderr.strip().splitlines()
        raise RuntimeError(f"{cmd[0]} failed: " + ("\n".join(detail[-6:]) or "unknown error"))
    return proc


def require_tools(names):
    missing = [n for n in names if shutil.which(n) is None]
    if missing:
        raise RuntimeError("Missing required executable(s): " + ", ".join(missing) + ". Install FFmpeg.")


def font(size, bold=False):
    size = max(8, int(size))
    names = (
        ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "Arial Bold.ttf", "Arial Bold.ttf"]
        if bold else ["DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Arial.ttf"]
    )
    dirs = [
        "/usr/share/fonts/truetype/dejavu",
        "/usr/share/fonts/truetype/liberation",
        "/usr/share/fonts/truetype/liberation2",
        "/Library/Fonts",
        "/System/Library/Fonts/Supplemental",
        os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts"),
    ]
    if not bold:
        names.append("arial.ttf")
    else:
        names.append("arialbd.ttf")
    candidates = [str(Path(d) / n) for d in dirs for n in names] + names
    candidates += ["Arial.ttf", "arial.ttf"]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def number(value, default=0.0):
    try:
        result = float(Fraction(str(value)))
        return result if math.isfinite(result) else default
    except (ValueError, ZeroDivisionError, TypeError):
        return default


def probe(path):
    path = Path(path)
    if not path.is_file():
        raise RuntimeError(f"Input video not found: {path}")
    proc = run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path.resolve())
    ])
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    if video is None:
        raise RuntimeError(f"No video stream found: {path}")
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fps = number(video.get("avg_frame_rate"))
    if fps <= 0:
        fps = number(video.get("r_frame_rate"))
    duration = number(video.get("duration"))
    if duration <= 0:
        duration = number(data.get("format", {}).get("duration"))
    if duration <= 0 and fps > 0:
        duration = number(video.get("nb_frames")) / fps
    if duration <= 0:
        raise RuntimeError(f"Could not determine video duration: {path}")
    return {
        "codec": video.get("codec_name"),
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "fps": round(fps, 4),
        "duration": round(duration, 4),
        "video_stream_index": video["index"],
        "has_audio": audio is not None,
        "audio_codec": audio.get("codec_name") if audio else None,
        "audio_stream_index": audio["index"] if audio else None,
    }


def extract_frame(path, info, timestamp, temp, height=None):
    """Extract the first decoded frame at or after timestamp, retrying near the end."""
    timestamp = max(0.0, timestamp)
    step = 1.0 / info["fps"] if info["fps"] > 0 else 0.1
    attempts = [timestamp]
    end = max(0.0, info["duration"] - step)
    if timestamp >= end:
        attempts += [max(0.0, end - k * step) for k in range(4)]
    with tempfile.NamedTemporaryFile(dir=temp, suffix=".png", delete=False) as fh:
        target = Path(fh.name)
    try:
        for t in dict.fromkeys(attempts):
            cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                   "-ss", f"{t:.6f}", "-i", str(Path(path).resolve()),
                   "-map", f"0:{info['video_stream_index']}", "-frames:v", "1",
                   "-an", "-sn", "-update", "1"]
            if height:
                cmd += ["-vf", f"scale=-2:{height}:flags=lanczos"]
            cmd.append(str(target))
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode == 0 and target.stat().st_size > 0:
                with Image.open(target) as im:
                    return im.convert("RGB")
        raise RuntimeError(f"Could not extract a frame at {timestamp:.3f}s from {path}")
    finally:
        target.unlink(missing_ok=True)


def scaled(im, height):
    width = max(1, round(im.width * height / im.height))
    return im.resize((width, height), Image.Resampling.LANCZOS)


def luminance(im):
    small = im.convert("L")
    small.thumbnail((160, 160))
    return ImageStat.Stat(small).mean[0]


def draw_center(draw, box, text, fnt, fill):
    x0, y0, x1, y1 = box
    draw.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=fnt, fill=fill, anchor="mm")


def make_grid(frame):
    # Upscale small inputs so the coordinate labels remain readable.
    scale = 1.0
    if frame.width < 720:
        scale = max(scale, 720 / frame.width)
    if frame.height * scale < 720:
        scale = max(scale, 720 / frame.height)
    base = frame
    if scale != 1.0:
        base = frame.resize((round(frame.width * scale), round(frame.height * scale)),
                            Image.Resampling.LANCZOS)
    w, h = base.size
    unit = max(720, min(w, h))
    label_font = font(max(16, round(unit * 0.026)), bold=True)
    bbox = label_font.getbbox("Y90%")
    margin = max(64, round(unit * 0.065), int(bbox[2] - bbox[0]) + 24)
    line_w = max(1, round(unit / 720))
    canvas = Image.new("RGBA", (w + 2 * margin, h + 2 * margin), (18, 20, 24, 255))
    canvas.paste(base.convert("RGBA"), (margin, margin))

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for p in range(10, 100, 10):
        x = margin + round((w - 1) * p / 100)
        y = margin + round((h - 1) * p / 100)
        major = p == 50
        color = (255, 220, 60, 210) if major else (80, 230, 255, 165)
        d.line([(x, margin), (x, margin + h - 1)], fill=(0, 0, 0, 110), width=line_w + 2)
        d.line([(margin, y), (margin + w - 1, y)], fill=(0, 0, 0, 110), width=line_w + 2)
        d.line([(x, margin), (x, margin + h - 1)], fill=color, width=line_w)
        d.line([(margin, y), (margin + w - 1, y)], fill=color, width=line_w)

        d.text((x, margin / 2), f"{p}%", font=label_font, fill=(255, 230, 100, 255), anchor="mm")
        d.text((x, margin + h + margin / 2), f"{p}%", font=label_font,
               fill=(255, 230, 100, 255), anchor="mm")
        d.text((margin / 2, y), f"Y{p}%", font=label_font, fill=(110, 230, 255, 255), anchor="mm")
        d.text((margin + w + margin / 2, y), f"Y{p}%", font=label_font,
               fill=(110, 230, 255, 255), anchor="mm")
    return Image.alpha_composite(canvas, overlay).convert("RGB")


def make_contact_sheet(frames, times):
    n = len(frames)
    first = frames[0]
    ratio = first.width / first.height
    if ratio <= 1:
        tile_h = 360
    else:
        tile_h = round(360 / ratio)
    tile_h = max(120, tile_h)
    tile_w = max(1, round(tile_h * ratio))
    header = 34
    gap = 8

    best = None
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        width = cols * (tile_w + gap) + gap
        height = rows * (tile_h + header + gap) + gap
        aspect = width / height
        empty = cols * rows - n
        score = abs(math.log(aspect / 1.2)) + 1.5 * empty / n
        if best is None or score < best[0]:
            best = (score, cols, rows)
    _, cols, rows = best

    sheet = Image.new("RGB", (cols * (tile_w + gap) + gap,
                              rows * (tile_h + header + gap) + gap), (18, 20, 24))
    d = ImageDraw.Draw(sheet)
    fnt = font(20, bold=True)
    for i, (im, t) in enumerate(zip(frames, times)):
        x = gap + (i % cols) * (tile_w + gap)
        y = gap + (i // cols) * (tile_h + header + gap)
        d.rectangle([x, y, x + tile_w - 1, y + header - 1], fill=(35, 38, 45))
        draw_center(d, (x, y, x + tile_w, y + header), f"t={t:.2f}s", fnt, (255, 224, 70))
        sheet.paste(im.resize((tile_w, tile_h), Image.Resampling.LANCZOS), (x, y + header))
    return sheet, cols, rows


def classify_audio(has_audio, mean, peak):
    if not has_audio:
        return "silent"
    if peak is None or peak <= -60 or mean is None:
        return "silent"
    if mean <= -80:
        return "silent"
    if mean >= -35 or (peak >= -20 and mean >= -50):
        return "active_audio_check_speech_or_bgm"
    return "low_ambient"


def parse_volume(text, key):
    match = re.search(rf"{key}:\s*(-?inf|-?[0-9]+(?:\.[0-9]+)?)\s*dB", text, re.I)
    if not match:
        return None
    value = float(match.group(1))
    return value if math.isfinite(value) else None


def detect_scenes(path, info):
    proc = run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(Path(path).resolve()),
        "-map", f"0:{info['video_stream_index']}", "-an", "-sn",
        "-vf", "scale=320:-2,select='gt(scene,0.30)',showinfo",
        "-f", "null", "-"
    ])
    cuts = []
    for match in re.finditer(r"pts_time:\s*([0-9]+(?:\.[0-9]+)?)", proc.stderr):
        t = float(match.group(1))
        if t > 0:
            cuts.append(round(t, 3))
    return cuts


def positive(value):
    try:
        v = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a number")
    if not math.isfinite(v) or v <= 0:
        raise argparse.ArgumentTypeError("must be a finite number greater than 0")
    return v


def nonnegative(value):
    try:
        v = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a number")
    if not math.isfinite(v) or v < 0:
        raise argparse.ArgumentTypeError("must be a finite number greater than or equal to 0")
    return v


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_video", help="Reference video file")
    parser.add_argument("--out-dir", default="./analysis", help="Output directory (default: ./analysis)")
    parser.add_argument("--fps", type=positive, default=2.0,
                        help="Contact-sheet sampling rate (default: 2)")
    parser.add_argument("--first-frame-sec", type=nonnegative, default=0.2,
                        help="Opening frame timestamp in seconds (default: 0.2)")
    parser.add_argument("--skip-scenes", action="store_true", help="Skip scene-cut detection")
    args = parser.parse_args()

    try:
        require_tools(["ffmpeg", "ffprobe"])
        source = Path(args.input_video)
        info = probe(source)
        duration = info["duration"]
        if args.first_frame_sec >= duration:
            raise RuntimeError(
                f"--first-frame-sec {args.first_frame_sec:g} is outside the video "
                f"(duration {duration:.3f}s)"
            )

        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        names = ["first_frame_clean.png", "first_frame_grid.png", "contact_sheet.jpg",
                 "audio_16k.wav", "report.json"]
        if any((out / n).resolve() == source.resolve() for n in names):
            raise RuntimeError("Output files would overwrite the input video.")

        warnings = []
        with tempfile.TemporaryDirectory(prefix="analyze_ref_") as temp:
            chosen = args.first_frame_sec
            first = extract_frame(source, info, chosen, temp)
            first_luma = luminance(first)
            if first_luma < DARK_THRESHOLD:
                step = max(0.25, min(1.0, duration / 40))
                span = duration - chosen
                if span / step > 120:
                    step = span / 120
                best_frame, best_t, best_luma = first, chosen, first_luma
                t = chosen + step
                while t < duration:
                    candidate = extract_frame(source, info, t, temp)
                    lum = luminance(candidate)
                    if lum > best_luma:
                        best_frame, best_t, best_luma = candidate, t, lum
                    if lum >= DARK_THRESHOLD:
                        break
                    t += step
                first, chosen, first_luma = best_frame, best_t, best_luma
                if first_luma < DARK_THRESHOLD:
                    warnings.append("No sufficiently bright opening frame found; saved the brightest candidate.")

            first.save(out / "first_frame_clean.png")
            make_grid(first).save(out / "first_frame_grid.png")

            estimated = duration * args.fps
            if estimated > MAX_CONTACT_FRAMES + 1e-9:
                count = MAX_CONTACT_FRAMES
                interval = duration / count
                warnings.append(
                    f"Contact sheet limited to {MAX_CONTACT_FRAMES} frames spread across the full video. "
                    "Use compare_clips.py to inspect specific timestamps."
                )
            else:
                count = max(1, math.ceil(estimated - 1e-9))
                interval = 1.0 / args.fps
            times = [round(i * interval, 4) for i in range(count)]

            if first.width / first.height <= 1:
                thumb_h = 360
            else:
                thumb_h = max(120, round(360 * first.height / first.width))
            thumb_h += thumb_h % 2

            def grab(t):
                return scaled(extract_frame(source, info, t, temp, height=thumb_h), thumb_h)

            with ThreadPoolExecutor(max_workers=4) as pool:
                frames = list(pool.map(grab, times))
            sheet, cols, rows = make_contact_sheet(frames, times)
            sheet.save(out / "contact_sheet.jpg", quality=92, subsampling=0)

        audio = {
            "present": info["has_audio"],
            "codec": info["audio_codec"],
            "mean_volume": None,
            "max_volume": None,
            "classification": "silent",
            "note": "Volume-based heuristic only. Listen to the audio to identify speech, voiceover, and background music.",
        }
        wav = out / "audio_16k.wav"
        if info["has_audio"]:
            audio_map = f"0:{info['audio_stream_index']}"
            vol = run([
                "ffmpeg", "-hide_banner", "-nostats", "-i", str(source.resolve()),
                "-map", audio_map, "-vn", "-af", "volumedetect", "-f", "null", "-"
            ])
            mean = parse_volume(vol.stderr, "mean_volume")
            peak = parse_volume(vol.stderr, "max_volume")
            audio["mean_volume"] = mean
            audio["max_volume"] = peak
            audio["classification"] = classify_audio(True, mean, peak)
            run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(source.resolve()), "-map", audio_map, "-vn",
                "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)
            ])
        elif wav.exists():
            # Remove only the previous run's audio export so the report matches the directory.
            wav.unlink()

        cuts = [] if args.skip_scenes else detect_scenes(source, info)
        outputs = {
            "first_frame_clean": "first_frame_clean.png",
            "first_frame_grid": "first_frame_grid.png",
            "contact_sheet": "contact_sheet.jpg",
            "audio_16k": "audio_16k.wav" if info["has_audio"] else None,
            "report": "report.json",
        }
        report = {
            "input": source.name,
            "video": {
                "codec": info["codec"],
                "width": info["width"],
                "height": info["height"],
                "display_width": first.width,
                "display_height": first.height,
                "fps": info["fps"],
                "duration": duration,
            },
            "audio": audio,
            "first_frame": {
                "requested_sec": args.first_frame_sec,
                "selected_sec": round(chosen, 4),
                "shifted": chosen != args.first_frame_sec,
                "mean_luminance": round(first_luma, 2),
            },
            "contact_sheet": {
                "requested_fps": args.fps,
                "effective_fps": round(1.0 / interval, 4),
                "frame_count": len(times),
                "columns": cols,
                "rows": rows,
                "timestamps": times,
            },
            "scene_cuts": cuts,
            "scene_detection": not args.skip_scenes,
            "outputs": outputs,
            "warnings": warnings,
        }
        (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n",
                                         encoding="utf-8")

        print(f"Video: {source.name}")
        print(f"  {info['codec']} | {info['width']}x{info['height']} | "
              f"{info['fps']:g} fps | {duration:.3f}s")
        if (first.width, first.height) != (info["width"], info["height"]):
            print(f"  Display size: {first.width}x{first.height}")
        if info["has_audio"]:
            def db(v):
                return "-inf dB" if v is None else f"{v:.1f} dB"
            print(f"Audio: {info['audio_codec']} | mean {db(audio['mean_volume'])} | "
                  f"max {db(audio['max_volume'])} | {audio['classification']}")
        else:
            print("Audio: no audio stream | silent")
        suffix = f" (shifted from {args.first_frame_sec:.2f}s)" if chosen != args.first_frame_sec else ""
        print(f"Opening frame: {chosen:.2f}s{suffix} | luminance {first_luma:.1f}")
        print(f"Contact sheet: {len(times)} frames | {cols} columns x {rows} rows")
        if args.skip_scenes:
            print("Scene cuts: skipped")
        else:
            print("Scene cuts: " + (", ".join(f"{t:.2f}s" for t in cuts) if cuts else "none detected"))
        print(f"Output directory: {out}")
        for name in outputs.values():
            if name:
                print(f"  {name}")
        for warning in warnings:
            print(f"Warning: {warning}", file=sys.stderr)
        return 0
    except (RuntimeError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
