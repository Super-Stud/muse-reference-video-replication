#!/usr/bin/env python3
"""Check English dialogue before generation and talking-head audio after generation."""

import sys
sys.dont_write_bytecode = True

import argparse
import array
import contextlib
import importlib
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
import wave
from collections import Counter
from pathlib import Path

SAMPLE_RATE = 16000
SILENCE_DB = -120.0
PAUSE_RE = re.compile(r"[,，.。?？!！…;；:：—–]", re.UNICODE)
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]")
INSTALL_HINT = "Optional local transcription: python3 -m pip install faster-whisper (or openai-whisper)."
DEFAULT_MIN_MEAN_DB = -30.0
BRAND_MIN_PROBABILITY = 0.65


def warning(code, message):
    return {"code": code, "message": message}


def word_matches(text):
    """English words; contractions count as one word and hyphenated parts count separately."""
    text = unicodedata.normalize("NFKC", text).replace("’", "'").replace("‘", "'")
    pattern = re.compile(
        r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]"
        r"|\d+(?:[.,]\d+)+"
        r"|[^\W_\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]"
        r"(?:[^\W_\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]"
        r"|'(?=[^\W_]))*"
    )
    return text, list(pattern.finditer(text))


def tokens(text):
    _, matches = word_matches(text)
    return [m.group(0).lower() for m in matches]


def max_words(duration):
    """Conservative upper limit. Exact values: 6s=18, 8s=22, 10s=26."""
    if duration <= 6:
        value = 3.0 * duration
    elif duration <= 10:
        value = 18.0 + 2.0 * (duration - 6.0)
    else:
        value = 2.6 * duration
    return int(math.floor(value + 1e-9))


def check_dialogue(dialogue, duration):
    warnings = []
    text, matches = word_matches(dialogue)
    words = [m.group(0) for m in matches]
    count = len(words)
    if count == 0:
        raise ValueError("Dialogue contains no words.")
    limit = max_words(duration)
    pauses = 0
    for left, right in zip(matches, matches[1:]):
        between = text[left.end():right.start()]
        # A hyphen inside a compound word is not a pause; spaced or doubled hyphens are.
        hyphen_pause = between.strip() in ("--", "---") or (
            "-" in between and any(ch.isspace() for ch in between)
        )
        if between and (PAUSE_RE.search(between) or hyphen_pause):
            pauses += 1

    non_english = bool(CJK_RE.search(text))
    if non_english:
        warnings.append(warning(
            "non_english_dialogue",
            "This check is for English dialogue. For Chinese or other non-English speech, "
            "generate a silent base clip and add external voiceover or dedicated lip-sync."
        ))
    if count > limit:
        extra = count - limit
        warnings.append(warning(
            "over_word_budget",
            f"Remove at least {extra} word(s): {count} words, maximum {limit} for {duration:g}s. "
            f"Keep a complete phrase of about {min(limit, max(1, int(duration * 2.25)))}–{limit} words, "
            "move extra details to the screen-demo voiceover, or split into another clip."
        ))
    if count >= 14 and pauses == 0:
        warnings.append(warning(
            "no_internal_pause",
            f"{count} words without an internal pause. Add a comma, period, dash, or question mark "
            "between natural phrases so the person can breathe or blink. End punctuation does not count."
        ))
    if duration > 10:
        warnings.append(warning(
            "long_clip",
            "Muse clips should be at most 10 seconds. Split the dialogue into shorter clips."
        ))

    notes = []
    if count / duration < 2.5 and count <= limit:
        notes.append(
            "Slower than 2.5 words/sec over the full clip. This is allowed; leave the remaining time "
            "as a natural pause with the mouth closed."
        )
    return {
        "verdict": "WARN" if warnings else "PASS",
        "dialogue": dialogue,
        "word_count": count,
        "duration_sec": round(duration, 3),
        "words_per_sec": round(count / duration, 3),
        "wpm": round(count / duration * 60.0, 1),
        "max_words": limit,
        "remaining_words": limit - count,
        "internal_pauses": pauses,
        "warnings": warnings,
        "notes": notes,
    }


def run(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        lines = proc.stderr.strip().splitlines()
        raise RuntimeError(f"{cmd[0]} failed: " + ("\n".join(lines[-6:]) or "unknown error"))
    return proc


def num(value, default=0.0):
    try:
        result = float(value)
        return result if math.isfinite(result) else default
    except (TypeError, ValueError):
        return default


def require_media():
    missing = [name for name in ("ffmpeg", "ffprobe") if shutil.which(name) is None]
    if missing:
        raise RuntimeError("Missing required executable(s): " + ", ".join(missing) + ". Install FFmpeg.")


def probe(path):
    require_media()
    path = Path(path)
    if not path.is_file():
        raise RuntimeError(f"Input video not found: {path}")
    data = json.loads(run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path.resolve())
    ]).stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None:
        raise RuntimeError(f"No video stream found: {path}")
    fmt = data.get("format", {})
    duration = num(fmt.get("duration")) or num(video.get("duration")) or num((audio or {}).get("duration"))
    if duration <= 0:
        raise RuntimeError(f"Could not determine duration: {path}")
    return {"duration": duration, "video": video, "audio": audio, "format": fmt}


def energy(samples):
    return sum(x * x for x in samples)


def to_db_energy(total, count):
    if count <= 0 or total <= 0:
        return SILENCE_DB
    return max(SILENCE_DB, 10.0 * math.log10((total / count) / (32768.0 ** 2)))


def db(samples):
    return to_db_energy(energy(samples), len(samples))


def read_samples(path):
    with wave.open(str(path), "rb") as wav:
        raw = wav.readframes(wav.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def parse_volume(text, key):
    match = re.search(rf"{key}:\s*(-?inf|-?[0-9]+(?:\.[0-9]+)?)\s*dB", text, re.I)
    if not match:
        return SILENCE_DB
    value = float(match.group(1))
    return round(value, 2) if math.isfinite(value) else SILENCE_DB


def analyze_levels(samples):
    """Measure 20 ms energy windows. This detects active sound, not spoken words."""
    size = int(SAMPLE_RATE * 0.02)
    frames = []
    for start in range(0, len(samples), size):
        part = samples[start:start + size]
        e = energy(part)
        frames.append((len(part), e, to_db_energy(e, len(part))))
    if not frames:
        return {
            "silent": True, "leading_silence_sec": 0.0, "trailing_silence_sec": 0.0,
            "active_speech_rms_db": SILENCE_DB, "tail_rms_db": SILENCE_DB,
            "tail_difference_db": None, "possible_tail_cutoff": False,
        }

    ordered = sorted(f[2] for f in frames)
    reference = ordered[int(round(0.98 * (len(ordered) - 1)))]
    threshold = max(-50.0, reference - 25.0)
    active = [f[2] > threshold for f in frames]

    # Ignore isolated clicks: require activity in at least two of three consecutive windows.
    first = None
    for i, is_active in enumerate(active):
        if is_active:
            window = active[i:i + 3]
            required = 1 if len(frames) == 1 else min(2, len(window))
            if sum(window) >= required:
                first = i
                break

    tail = samples[-int(SAMPLE_RATE * 0.30):]
    tail_db = db(tail)
    if first is None:
        duration = len(samples) / SAMPLE_RATE
        return {
            "silent": True,
            "leading_silence_sec": round(duration, 3),
            "trailing_silence_sec": round(duration, 3),
            "active_speech_rms_db": SILENCE_DB,
            "tail_rms_db": round(tail_db, 2),
            "tail_difference_db": None,
            "possible_tail_cutoff": False,
        }

    last = max(i for i, value in enumerate(active) if value)
    active_count = sum(f[0] for f, a in zip(frames, active) if a)
    active_energy = sum(f[1] for f, a in zip(frames, active) if a)
    active_db = to_db_energy(active_energy, active_count)
    end_active = min(len(samples), (last + 1) * size)
    return {
        "silent": False,
        "leading_silence_sec": round(first * size / SAMPLE_RATE, 3),
        "trailing_silence_sec": round((len(samples) - end_active) / SAMPLE_RATE, 3),
        "active_speech_rms_db": round(active_db, 2),
        "tail_rms_db": round(tail_db, 2),
        "tail_difference_db": round(active_db - tail_db, 2),
        "possible_tail_cutoff": bool(tail_db >= active_db - 10.0 and tail_db > -32.0),
    }


def available(module):
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError, ModuleNotFoundError, AttributeError):
        return False


@contextlib.contextmanager
def redirect_asr_output():
    """Keep optional libraries from corrupting JSON output."""
    sys.stdout.flush()
    saved = None
    try:
        saved = os.dup(1)
        os.dup2(2, 1)
    except OSError:
        if saved is not None:
            os.close(saved)
        saved = None
    try:
        with contextlib.redirect_stdout(sys.stderr):
            yield
    finally:
        sys.stdout.flush()
        if saved is not None:
            os.dup2(saved, 1)
            os.close(saved)


def transcribe_faster(wav_path, model_name, with_words=False):
    module = importlib.import_module("faster_whisper")
    chosen = model_name or "base"
    if model_name is None:
        try:
            download = importlib.import_module("faster_whisper.utils").download_model
        except (ImportError, AttributeError):
            download = None
        if download is not None:
            for candidate in ("base", "base.en", "small", "small.en", "tiny", "tiny.en",
                              "medium", "medium.en"):
                try:
                    chosen = download(candidate, local_files_only=True)
                    break
                except Exception:
                    continue
    elif os.path.isdir(model_name):
        chosen = model_name
    else:
        try:
            download = importlib.import_module("faster_whisper.utils").download_model
            chosen = download(model_name, local_files_only=True)
        except Exception:
            chosen = model_name

    model = module.WhisperModel(chosen, device="cpu", compute_type="int8")
    try:
        import numpy as np
        audio_input = np.frombuffer(
            samples_bytes(read_samples(wav_path)), dtype="<i2"
        ).astype(np.float32) / 32768.0
    except ImportError:
        audio_input = str(wav_path)
    segments, _ = model.transcribe(audio_input, language="en", word_timestamps=with_words)
    segments = list(segments)
    text = " ".join(segment.text.strip() for segment in segments).strip()
    if not with_words:
        return text
    words = []
    for segment in segments:
        for word in (getattr(segment, "words", None) or []):
            words.append({
                "word": str(word.word),
                "start": round(float(word.start), 2),
                "end": round(float(word.end), 2),
                "probability": round(float(word.probability), 3),
            })
    return text, words


def samples_bytes(samples):
    if sys.byteorder == "little":
        return samples.tobytes()
    copy = array.array("h", samples)
    copy.byteswap()
    return copy.tobytes()


def whisper_words(segments):
    words = []
    for segment in segments or []:
        for word in segment.get("words") or []:
            item = {
                "word": str(word.get("word", "")),
                "start": round(float(word.get("start", 0.0)), 2),
                "end": round(float(word.get("end", 0.0)), 2),
            }
            if word.get("probability") is not None:
                item["probability"] = round(float(word["probability"]), 3)
            words.append(item)
    return words


def transcribe_whisper(wav_path, model_name, with_words=False):
    module = importlib.import_module("whisper")
    model = module.load_model(model_name or "base", device="cpu")
    result = model.transcribe(str(wav_path), language="en", fp16=False, verbose=None,
                              word_timestamps=with_words)
    text = str(result.get("text", "")).strip()
    if not with_words:
        return text
    return text, whisper_words(result.get("segments"))


def transcribe_cli(wav_path, model_name, temp, with_words=False):
    out = Path(temp) / "asr"
    out.mkdir(exist_ok=True)
    cmd = [
        shutil.which("whisper"), str(wav_path), "--model", model_name or "base",
        "--language", "en", "--output_format", "json", "--output_dir", str(out),
        "--fp16", "False", "--verbose", "False",
    ]
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace", env=env, timeout=600)
    result_path = out / (Path(wav_path).stem + ".json")
    if proc.returncode != 0 or not result_path.is_file():
        detail = proc.stderr.strip().splitlines()
        raise RuntimeError("whisper CLI failed: " + ("\n".join(detail[-4:]) or "no transcript written"))
    with result_path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    text = str(data.get("text", "")).strip()
    if not with_words:
        return text
    return text, whisper_words(data.get("segments"))


def edit_counts(reference, hypothesis):
    # Each cell stores (cost, substitutions, deletions, insertions).
    previous = [(j, 0, 0, j) for j in range(len(hypothesis) + 1)]
    for i, ref in enumerate(reference, 1):
        current = [(i, 0, i, 0)]
        for j, hyp in enumerate(hypothesis, 1):
            if ref == hyp:
                current.append(previous[j - 1])
                continue
            sub = previous[j - 1]
            delete = previous[j]
            insert = current[j - 1]
            options = [
                (sub[0] + 1, sub[1] + 1, sub[2], sub[3]),
                (delete[0] + 1, delete[1], delete[2] + 1, delete[3]),
                (insert[0] + 1, insert[1], insert[2], insert[3] + 1),
            ]
            current.append(min(options, key=lambda item: item[0]))
        previous = current
    return previous[-1]


def compare_transcript(expected, actual):
    ref = tokens(expected)
    hyp = tokens(actual)
    errors, substitutions, deletions, insertions = edit_counts(ref, hyp)
    overlap = sum((Counter(ref) & Counter(hyp)).values())
    return {
        "expected_dialogue": expected,
        "wer": round(errors / len(ref), 4) if ref else None,
        "word_overlap": round(overlap / len(ref), 4) if ref else None,
        "substitutions": substitutions,
        "deletions": deletions,
        "insertions": insertions,
        "last_word_matches": bool(ref and hyp and ref[-1] == hyp[-1]),
    }


def run_asr(wav_path, expected, args, temp):
    with_words = bool(getattr(args, "brand", None))
    backends = []
    if available("faster_whisper"):
        backends.append(("faster_whisper", lambda: transcribe_faster(wav_path, args.asr_model, with_words)))
    if available("whisper"):
        backends.append(("whisper", lambda: transcribe_whisper(wav_path, args.asr_model, with_words)))
    if shutil.which("whisper"):
        backends.append(("whisper_cli", lambda: transcribe_cli(wav_path, args.asr_model, temp, with_words)))
    if not backends:
        return {"asr_status": "not_installed", "install_hint": INSTALL_HINT}
    if args.skip_asr:
        return {"asr_status": "skipped"}
    if wav_path is None:
        return {"asr_status": "skipped_no_audio"}

    failures = []
    for name, transcribe in backends:
        try:
            with redirect_asr_output():
                output = transcribe()
            words = None
            if with_words:
                transcript, words = output
            else:
                transcript = output
            result = {"asr_status": "ok", "backend": name, "transcript": transcript}
            if with_words:
                result["_words"] = words
            if expected is not None:
                result.update(compare_transcript(expected, transcript))
            return result
        except (Exception, SystemExit) as exc:
            failures.append(f"{name}: {exc}")
    return {
        "asr_status": "error",
        "error": " | ".join(failures),
        "hint": "Audio checks still completed. Retry with --asr-model and a locally available model, "
                "or listen to the clip and compare the dialogue manually.",
    }


def word_units(words):
    """Split ASR words into normalized tokens, keeping each token's word timing and probability."""
    units = []
    for index, word in enumerate(words or []):
        for token in tokens(word.get("word", "")):
            units.append({
                "token": token,
                "index": index,
                "start": word.get("start"),
                "end": word.get("end"),
                "probability": word.get("probability"),
            })
    return units


def find_sequence(haystack, needle):
    if not needle or len(needle) > len(haystack):
        return None
    for start in range(len(haystack) - len(needle) + 1):
        if haystack[start:start + len(needle)] == needle:
            return start
    return None


def closest_span(brand_tokens, words):
    """Best-matching run of ASR words for a brand that is not verbatim, used only to suggest a timestamp."""
    import difflib
    if not words or not brand_tokens:
        return None
    target = "".join(brand_tokens)
    best = None
    for i in range(len(words)):
        joined = ""
        for j in range(i, min(len(words), i + len(brand_tokens) + 1)):
            joined += "".join(tokens(words[j].get("word", "")))
            ratio = difflib.SequenceMatcher(None, target, joined).ratio()
            if best is None or ratio > best[0]:
                best = (ratio, i, j, joined)
    if best is None or best[0] < 0.6:
        return None
    _, i, j, joined = best
    span = words[i:j + 1]
    return {
        "text": " ".join(w["word"].strip() for w in span),
        "start_sec": min(w["start"] for w in span),
        "end_sec": max(w["end"] for w in span),
        "similarity": round(best[0], 3),
        "min_probability": min((w["probability"] for w in span if w.get("probability") is not None), default=None),
    }


def check_brands(brands, asr):
    """Check that each brand phrase appears verbatim, with confident word probabilities when available."""
    status = asr["asr_status"]
    if status != "ok":
        mapped = {
            "not_installed": "asr_not_installed",
            "skipped": "asr_skipped",
            "skipped_no_audio": "no_audio",
            "error": "asr_error",
        }.get(status, status)
        return {"status": mapped, "brands": list(brands)}, []

    transcript = asr.get("transcript", "")
    transcript_tokens = tokens(transcript)
    units = word_units(asr.get("_words"))
    unit_tokens = [u["token"] for u in units]
    results = []
    warnings = []
    for brand in brands:
        brand_tokens = tokens(brand)
        item = {"brand": brand, "normalized": " ".join(brand_tokens)}
        position = find_sequence(transcript_tokens, brand_tokens)
        item["verbatim_in_transcript"] = position is not None
        problems = []
        timestamp = None
        if position is None:
            problems.append("not found verbatim in the transcript")
            guess = closest_span(brand_tokens, asr.get("_words"))
            if guess is not None:
                item["closest_heard"] = guess
        if units:
            unit_pos = find_sequence(unit_tokens, brand_tokens)
            if unit_pos is None:
                item["matched_words"] = []
                if position is not None:
                    problems.append("brand words could not be aligned to word timestamps")
            else:
                matched = units[unit_pos:unit_pos + len(brand_tokens)]
                seen = []
                for unit in matched:
                    if unit["index"] not in seen:
                        seen.append(unit["index"])
                matched_words = [asr["_words"][i] for i in seen]
                item["matched_words"] = matched_words
                starts = [w["start"] for w in matched_words if w.get("start") is not None]
                ends = [w["end"] for w in matched_words if w.get("end") is not None]
                if starts and ends:
                    item["start_sec"] = min(starts)
                    item["end_sec"] = max(ends)
                    timestamp = (item["start_sec"], item["end_sec"])
                probs = [w.get("probability") for w in matched_words]
                if all(p is not None for p in probs) and probs:
                    item["min_probability"] = min(probs)
                    low = [w["word"].strip() for w in matched_words if w["probability"] < BRAND_MIN_PROBABILITY]
                    if low:
                        problems.append(
                            f"low word confidence {item['min_probability']:.2f} "
                            f"(below {BRAND_MIN_PROBABILITY:.2f}) on: " + ", ".join(low)
                        )
                else:
                    item["min_probability"] = None
        item["status"] = "WARN" if problems else "PASS"
        item["problems"] = problems
        results.append(item)
        if problems:
            where = (f" around {timestamp[0]:.2f}s-{timestamp[1]:.2f}s" if timestamp else "")
            heard = item.get("closest_heard")
            if not timestamp and heard and heard.get("start_sec") is not None:
                where = (f" (closest heard words '{heard['text']}' around "
                         f"{heard['start_sec']:.2f}s-{heard['end_sec']:.2f}s)")
            warnings.append(warning(
                "brand_slurred_or_missing",
                f'Brand "{brand}"{where}: ' + "; ".join(problems) + ". "
                "Listen to that part of the clip. If the brand is slurred, separate its words with commas "
                "or pauses and add 'pronounce each word distinctly and slightly slower' to the Muse prompt, "
                "then highlight the brand in the on-screen captions."
            ))
    overall = "WARN" if warnings else "PASS"
    return {"status": overall, "brands": results}, warnings


def check_video(info, args, temp):
    path = str(Path(args.video).resolve())
    duration = info["duration"]
    audio = info["audio"]
    expected = args.expected_dialogue if args.expected_dialogue is not None else args.dialogue
    warnings = []
    report = {
        "video": str(args.video),
        "duration_sec": round(duration, 3),
        "has_audio": audio is not None,
        "audio_codec": audio.get("codec_name") if audio else None,
        "mean_db": SILENCE_DB,
        "max_db": SILENCE_DB,
    }

    wav_path = None
    if audio is None:
        report.update(analyze_levels([]))
        report["leading_silence_sec"] = round(duration, 3)
        report["trailing_silence_sec"] = round(duration, 3)
        warnings.append(warning("no_audio", "The video has no audio track. Add dialogue or voiceover if this is a talking-head clip."))
    else:
        wav_path = Path(temp) / "audio_16k.wav"
        # Preserve the audio stream's offset from the beginning of the container.
        container_start = num(info["format"].get("start_time"), 0.0)
        audio_start = num(audio.get("start_time"), container_start)
        offset = audio_start - container_start
        filters = ["asetpts=PTS-STARTPTS", f"aresample={SAMPLE_RATE}"]
        if offset > 0.001:
            delay = int(round(offset * SAMPLE_RATE))
            filters.append(f"adelay={delay}S:all=1")
        elif offset < -0.001:
            filters.extend([f"atrim=start={-offset:.6f}", "asetpts=PTS-STARTPTS"])
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", path,
            "-map", f"0:{audio['index']}", "-vn", "-sn", "-dn",
            "-af", ",".join(filters), "-ac", "1", "-ar", str(SAMPLE_RATE),
            "-c:a", "pcm_s16le", str(wav_path),
        ])
        samples = read_samples(wav_path)
        volume = run([
            "ffmpeg", "-hide_banner", "-nostats", "-i", str(wav_path),
            "-af", "volumedetect", "-f", "null", "-",
        ])
        report["mean_db"] = parse_volume(volume.stderr, "mean_volume")
        report["max_db"] = parse_volume(volume.stderr, "max_volume")
        audio_end = len(samples) / SAMPLE_RATE
        report["audio_duration_sec"] = round(audio_end, 3)
        levels = analyze_levels(samples)

        # Stream lengths can differ by a few milliseconds. If the video continues
        # after the audio ends, record that gap without hiding an abrupt audio ending.
        report["audio_ends_before_video_sec"] = round(max(0.0, duration - audio_end), 3)
        report.update(levels)

        if levels["silent"]:
            warnings.append(warning(
                "silent_audio",
                "No active audio detected. Add dialogue or voiceover if this is a talking-head clip."
            ))
            wav_path = None
        else:
            if duration <= 10.5 and levels["leading_silence_sec"] > 1.2:
                warnings.append(warning(
                    "late_speech_start",
                    f"Audio starts at {levels['leading_silence_sec']:.2f}s. A short hook should start within 1.2s; "
                    "trim the silent opening or regenerate with an earlier start."
                ))
            if levels["possible_tail_cutoff"]:
                warnings.append(warning(
                    "possible_tail_cutoff",
                    f"The final 0.30s is {levels['tail_rms_db']:.1f} dB RMS, close to active audio "
                    f"({levels['active_speech_rms_db']:.1f} dB). Listen to the last word. Shorten the line or "
                    "regenerate with the last 0.5s silent; loud background music can also trigger this warning."
                ))
            if report["max_db"] >= -0.1:
                warnings.append(warning(
                    "possible_clipping",
                    "Audio peaks reach full scale. Listen for distortion and lower the level if needed."
                ))
            min_mean_db = getattr(args, "min_mean_db", DEFAULT_MIN_MEAN_DB)
            report["min_mean_db"] = min_mean_db
            if report["mean_db"] < min_mean_db:
                warnings.append(warning(
                    "low_volume",
                    f"Audio is quiet (mean {report['mean_db']:.1f} dB, below {min_mean_db:.1f} dB). "
                    "Add 'normal conversational volume, not whispered' to the Muse prompt and "
                    "normalize to -16 LUFS in CapCut."
                ))

    asr = run_asr(wav_path, expected, args, temp)
    if asr["asr_status"] == "ok" and expected is not None:
        if not asr.get("transcript"):
            warnings.append(warning("no_transcribed_speech", "Local transcription found no spoken words. Listen to the clip."))
        elif asr["wer"] is not None and asr["wer"] > 0.20:
            warnings.append(warning(
                "dialogue_mismatch",
                f"Word error rate is {asr['wer']:.1%}. Compare the transcript with the expected line, "
                "shorten the dialogue, and regenerate if words are missing or changed."
            ))
        elif not asr["last_word_matches"]:
            warnings.append(warning(
                "final_word_mismatch",
                "The final transcribed word differs from the expected final word. Listen to confirm the line finished."
            ))
    elif asr["asr_status"] == "error":
        warnings.append(warning("asr_error", asr["error"] + ". " + asr["hint"]))

    brands = list(getattr(args, "brand", None) or [])
    if brands:
        brand_check, brand_warnings = check_brands(brands, asr)
        report["brand_check"] = brand_check
        warnings.extend(brand_warnings)
    asr.pop("_words", None)

    report.update({"asr_status": asr["asr_status"], "asr": asr})
    report["warnings"] = warnings
    report["verdict"] = "WARN" if warnings else "PASS"
    return report


def duration_arg(value):
    try:
        result = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("duration must be a number of seconds")
    if not math.isfinite(result) or result < 4:
        raise argparse.ArgumentTypeError("duration must be a finite number of at least 4 seconds")
    return result


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Check English dialogue length before generation and talking-head audio afterward.",
        epilog='Example: python3 scripts/check_talking_clip.py --dialogue "Try saving your notes here, '
               'and review them before your next class." --duration 6',
    )
    parser.add_argument("--dialogue", help="English dialogue to check before generation.")
    parser.add_argument("--duration", type=duration_arg, help="Planned duration in seconds (>= 4).")
    parser.add_argument("--video", help="Generated talking-head video to inspect.")
    parser.add_argument("--expected-dialogue", help="Expected spoken line for transcription comparison.")
    parser.add_argument("--asr-model", help="Optional local Whisper model name or path.")
    parser.add_argument("--skip-asr", action="store_true", help="Run audio measurements without transcription.")
    parser.add_argument("--brand", action="append", metavar="NAME",
                        help="Brand or product name to verify in the transcript (repeatable, may be multi-word). Requires --video.")
    parser.add_argument("--min-mean-db", type=float, default=DEFAULT_MIN_MEAN_DB,
                        help=f"Warn with low_volume when mean volume is below this level (default {DEFAULT_MIN_MEAN_DB:g}).")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable JSON report.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 2 when the verdict is WARN.")
    args = parser.parse_args(argv)
    if args.dialogue is None and args.video is None:
        parser.error("provide --dialogue with --duration, --video, or both")
    if args.dialogue is not None and args.duration is None and args.video is None:
        parser.error("--dialogue requires --duration unless --video is also provided")
    if args.duration is not None and args.dialogue is None:
        parser.error("--duration requires --dialogue")
    if args.expected_dialogue is not None and args.video is None:
        parser.error("--expected-dialogue requires --video")
    if args.expected_dialogue is not None and not tokens(args.expected_dialogue):
        parser.error("--expected-dialogue contains no words")
    if args.brand:
        if args.video is None:
            parser.error("--brand requires --video")
        if any(not tokens(b) for b in args.brand):
            parser.error("--brand contains no words")
    if not math.isfinite(args.min_mean_db):
        parser.error("--min-mean-db must be a finite number")
    return args


def print_text(report):
    print(f"Verdict: {report['verdict']}")
    pre = report.get("dialogue_check")
    if pre:
        print(f"Dialogue: {pre['verdict']}")
        print(f"  Words: {pre['word_count']} / max {pre['max_words']} in {pre['duration_sec']:g}s "
              f"({pre['words_per_sec']:.2f} words/sec, {pre['wpm']:.1f} WPM)")
        print(f"  Internal pauses: {pre['internal_pauses']}")
        for item in pre["warnings"]:
            print(f"  WARN: {item['code']}: {item['message']}")
        for note in pre["notes"]:
            print(f"  Note: {note}")
    post = report.get("video_check")
    if post:
        print(f"Video: {post['verdict']} ({post['video']})")
        print(f"  Duration: {post['duration_sec']:.2f}s | Audio codec: {post['audio_codec'] or 'none'} | "
              f"Mean: {post['mean_db']:.1f} dB | Max: {post['max_db']:.1f} dB")
        print(f"  Leading silence: {post['leading_silence_sec']:.2f}s | "
              f"Trailing silence: {post['trailing_silence_sec']:.2f}s")
        print(f"  Active audio RMS: {post['active_speech_rms_db']:.1f} dB | "
              f"Final 0.30s RMS: {post['tail_rms_db']:.1f} dB")
        asr = post["asr"]
        line = f"  ASR: asr_status={post['asr_status']}"
        if asr.get("backend"):
            line += f" ({asr['backend']})"
        if asr.get("install_hint"):
            line += " — " + asr["install_hint"]
        print(line)
        if "transcript" in asr:
            print(f"  Transcript: {asr['transcript']}")
        if "wer" in asr:
            print(f"  Word overlap: {asr['word_overlap']:.1%} | WER: {asr['wer']:.1%} | "
                  f"Substitutions: {asr['substitutions']} | Deletions: {asr['deletions']} | "
                  f"Insertions: {asr['insertions']}")
        brand_check = post.get("brand_check")
        if brand_check:
            print(f"  Brand check: {brand_check['status']}")
            for item in brand_check["brands"]:
                if isinstance(item, str):
                    print(f"    {item}")
                    continue
                detail = f"    {item['brand']}: {item['status']}"
                if item.get("start_sec") is not None:
                    detail += f" ({item['start_sec']:.2f}s-{item['end_sec']:.2f}s)"
                if item.get("min_probability") is not None:
                    detail += f" min probability {item['min_probability']:.2f}"
                if item.get("problems"):
                    detail += " — " + "; ".join(item["problems"])
                print(detail)
        for item in post["warnings"]:
            print(f"  WARN: {item['code']}: {item['message']}")


def main(argv=None):
    args = parse_args(argv)
    try:
        with tempfile.TemporaryDirectory(prefix="muse-talking-") as temp:
            report = {}
            warnings = []
            info = probe(args.video) if args.video is not None else None
            if args.dialogue is not None:
                duration = args.duration
                if duration is None:
                    duration = info["duration"]
                    if duration < 4:
                        raise ValueError("Dialogue budget check requires a duration of at least 4 seconds.")
                report["dialogue_check"] = check_dialogue(args.dialogue, duration)
                warnings.extend(report["dialogue_check"]["warnings"])
            if info is not None:
                report["video_check"] = check_video(info, args, temp)
                warnings.extend(report["video_check"]["warnings"])
            report = {"verdict": "WARN" if warnings else "PASS", **report, "warnings": warnings}
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
        else:
            print_text(report)
        return 2 if args.strict and report["verdict"] == "WARN" else 0
    except (RuntimeError, OSError, ValueError, wave.Error) as exc:
        if args.json:
            print(json.dumps({"verdict": "ERROR", "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
