# Muse Reference Video Replication Skill

**English** | [简体中文](README_ZH.md)

Turn a reference short video into an **original product or app promo** with Meta Muse Video 2. This AI Agent Skill measures the reference, recreates its framing, timing, and expressions with an original character, checks the generated frames, and guides the final edit in CapCut. It works for any product or app.

![Before vs After QA](assets/before-after-qa.jpg)

*Both frames are AI-generated. The right frame uses a real-photo texture reference, tighter framing, and a separate ending pose.*

## Features

- **Automated measurement:** video metadata, aspect-ratio label, volume plus an approximate speech-versus-music hint, timestamped contact sheet, 10% coordinate grid with 5% edge ticks, candidate scene cuts, shot durations, and a before/after cut sheet.
- **Realistic first frames:** use a casual real smartphone photo only as a texture reference to create an original person without the polished AI-portrait look.
- **Dual-image texture transfer:** when one still has the right person and pose and another has better phone-camera lighting, matte skin, and flyaway hair, edit the first image by copying only the texture from the second. See [Dual-Image Texture Transfer](references/templates.md#dual-image-texture-transfer--双图质感迁移).
- **Five prompt templates:** silent micro-expression hooks, English talking-head lip-sync, multi-segment continuation, desk POV exam hooks, and hand-gesture talking-head cutbacks.
- **Talking-head checks:** verify English dialogue length before generation, then check audio, possible cutoff, quiet audio, optional local transcription, and brand-name pronunciation afterward.
- **Targeted visual QA:** compare frames at matching timestamps and fix only what differs.
- **Separate endings:** create a new ending pose and lock the gaze in the still before animating it.
- **CapCut assembly:** combine the generated shots with real product footage, captions, and music.
- **Measured archetype notes:** pacing, framing coordinates, lighting, and speaking rate from public study and productivity UGC, plus an AI-tell lookup table.

## Installation

Requires Git, Python 3.9+, Pillow, and FFmpeg (including `ffprobe`). Install the entire folder so the scripts and templates stay together.

**Claude Code**
```bash
mkdir -p ~/.claude/skills && git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication ~/.claude/skills/muse-reference-video-replication
```

**Codex**
```bash
mkdir -p ~/.agents/skills && git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication ~/.agents/skills/muse-reference-video-replication
```

**Gemini CLI**
```bash
mkdir -p ~/.gemini/skills && git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication ~/.gemini/skills/muse-reference-video-replication
```

**Cursor / Grok Bot**

Cursor:
```bash
mkdir -p ~/.cursor/skills && git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication ~/.cursor/skills/muse-reference-video-replication
```

Grok Bot:
```bash
git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication muse-reference-video-replication
```
Then ask Grok Bot to save the cloned `muse-reference-video-replication` folder as a custom skill, including its `scripts/`, `references/`, and `assets/` folders.

Older Codex versions that read user skills from `~/.codex/skills` can use that directory instead of `~/.agents/skills`.

Install the Python dependency:
```bash
python3 -m pip install -r ~/.claude/skills/muse-reference-video-replication/requirements.txt
```
Adjust the path for your agent. FFmpeg can be installed with `brew install ffmpeg` on macOS or `sudo apt install ffmpeg` on Debian/Ubuntu.

## Quick Start

Run these commands from the installed skill directory, or use absolute paths to the scripts.

### 1. Analyze the reference

```bash
python3 scripts/analyze_ref.py /path/to/source.mp4 --out-dir /path/to/analysis --fps 2 --first-frame-sec 0.2
```

Outputs:

| File | Contents |
| --- | --- |
| `first_frame_clean.png` | Opening frame; shifts forward automatically if the selected frame is near-black |
| `first_frame_grid.png` | Opening frame with labeled 10% X/Y gridlines, 0% and 100% edge labels, and short 5% ticks, for measurement only |
| `contact_sheet.jpg` | Timestamped frames in an automatic grid; up to 48 frames across the video |
| `cut_sheet.jpg` | Frame just before and just after each candidate cut, when cuts are detected |
| `audio_16k.wav` | 16 kHz mono audio, exported only if an audio stream exists |
| `report.json` | Codec, resolution, aspect ratio, FPS, duration, volume levels, audio class, speech-versus-music hint, candidate scene cuts, and shot durations |

Audio is classified as `silent`, `low_ambient`, or `active_audio_check_speech_or_bgm`. `audio.content_hint` adds an approximate label such as `likely_speech`, `likely_speech_or_mixed`, or `likely_music_or_bass_bed`. It is not a transcript; listen before writing dialogue. Candidate cuts can include gestures or screen-content changes, so check `cut_sheet.jpg`. Add `--skip-scenes` to skip scene detection.

### 2. Generate the video

Follow [`SKILL.md`](SKILL.md) and copy a prompt from [`references/templates.md`](references/templates.md):

- **A:** Silent micro-expression UGC hook (4–6s), including a separate ending and gaze lock.
- **B:** English talking-head lip-sync (6–10s).
- **C:** Multi-segment continuation (>10s or multiple cuts).
- **D:** Desk POV exam hook, about 4 seconds of the person at a desk before a real screen insert.
- **E:** Hand-gesture talking-head with a later cutback to the same person. No walking unless the reference walks.

Upload the clean first-frame image first, then paste the text prompt. Use the reference video only for analysis; do not upload another person's face or copyrighted footage to Muse.

### 3. Compare the result

```bash
python3 scripts/compare_clips.py --source /path/to/source.mp4 --generated /path/to/generated.mp4 --times 0.5,1.2,2.5,3.2 --out /path/to/compare.jpg
```

The top row shows the source; the bottom row shows the generated clip. To compare an ending or later segment with different local timestamps:

```bash
python3 scripts/compare_clips.py --source /path/to/source.mp4 --generated /path/to/ending.mp4 --times 17.3,17.8,18.3 --generated-times 0.3,0.8,1.3 --out /path/to/compare_ending.jpg
```

Finish in CapCut by trimming the shots, adding real footage of your product, captions, and music.

### Talking-head checks

For **English** dialogue, use Muse Video 2 native lip-sync with Template B or E. Check the line before generating:

```bash
python3 scripts/check_talking_clip.py --dialogue "I used to spend ages organizing my notes, and now I put everything in one place." --duration 8
```

After generating, check the audio and compare it with the expected line:

```bash
python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --expected-dialogue "I used to spend ages organizing my notes, and now I put everything in one place."
```

Add `--json` for machine-readable output. You can also run both checks in one command by combining `--dialogue`, `--duration`, and `--video`.

- **Before generation:** reports word count, words per second, words per minute, and missing internal pauses. The maximum is 18 words for 6 seconds, 22 for 8 seconds, and 26 for 10 seconds. These are conservative starting guidelines. Two live 8-second Muse Video 2 English talking-head clips (17 words, 2 internal commas) both finished cleanly at 6.84–6.96s with 1.00–1.18s of trailing silence and no tail cutoff. The upper zone of 18–22 words at 8 seconds has not yet been stress-tested and remains a conservative ceiling.
- **After generation:** reports duration, audio codec, volume, leading silence, and whether the final 0.30 seconds may cut off a word. If the clip is not silent and the mean volume is below -30 dB, it warns `low_volume`; change that threshold with `--min-mean-db`. In the two live clips, the same prompt produced mean volumes of -23.8 dB and -36.6 dB.
- **Brand names:** add `--brand "Study Note Flow"` (repeatable) to check that a multi-word brand or product name was transcribed verbatim and, when word probabilities are available, that each matched brand word has probability of at least 0.65. Otherwise it warns `brand_slurred_or_missing` and reports the timestamp to listen to. Without local transcription, the report records `brand_check.status: asr_not_installed`.
- **Optional transcription:** install `faster-whisper` or `openai-whisper` to compare a local transcript with the expected dialogue. The first run may download a model if none is cached. Without either package, the script still checks the audio and reports `asr_status: not_installed`.

```bash
python3 -m pip install faster-whisper
python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --skip-asr --json
```

A `PASS` or `WARN` verdict exits with code 0; add `--strict` to exit with code 2 on warnings. Invalid input exits with a nonzero code. Always listen to the clip and watch the lips.

For **Chinese or other non-English** dialogue, generate a silent base clip and add a fixed-voice external narration with captions, or use a dedicated external lip-sync tool. For opening → screen demo → ending cutback, Template E offers **Branch E1** (recommended, one continuous voiceover across the middle and ending, with a silent ending person) and **Branch E2** (both ends speak in Muse, with identical voice descriptions, -16 LUFS normalization, and continuous light BGM). See [the language decision](references/templates.md#talking-head-language-decision) and [Template E](references/templates.md#template-e-hand-gesture-talking-head-cutback).


## Repository Structure

```text
muse-reference-video-replication/
├── SKILL.md                  # Complete agent workflow
├── README.md                 # English documentation
├── README_ZH.md              # Chinese documentation
├── LICENSE                   # MIT License
├── requirements.txt          # Python dependency
├── scripts/
│   ├── analyze_ref.py        # Measure and break down a reference video
│   ├── compare_clips.py      # Compare source and generated frames
│   └── check_talking_clip.py # Check dialogue budget and talking-head audio
├── references/
│   └── templates.md          # Five prompt templates, archetype matrix, and AI-tell lookup
└── assets/
    └── before-after-qa.jpg   # AI-generated before/after QA example
```

## License

Released under the [MIT License](LICENSE). You are responsible for having the rights and permissions needed for any photos, videos, and music you use.
