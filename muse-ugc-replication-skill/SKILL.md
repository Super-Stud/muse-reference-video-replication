---
name: muse-reference-video-replication
description: Replicate a reference short video (UGC reaction, presenter hook, or product ad) into an original promo clip with Meta Muse Video 2 using ffmpeg measurement, a real-photo texture reference for the opening still, frame-by-frame review, separate ending first frames, and CapCut assembly.
---

# Muse Reference Video Replication

Turn a reference short video into an original product promo. Copy the shot structure, framing, timing, and micro-expressions. Never upload another person's face, burned-in captions, or copyrighted footage directly into Muse.

## Tools and Templates

Run commands from the installed skill directory, or replace `scripts/` with the absolute path to that directory. Use absolute paths for input videos and output files when working elsewhere. Requires Python 3.9+, Pillow, and FFmpeg (including ffprobe).

- [`scripts/analyze_ref.py`](scripts/analyze_ref.py) measures the source and exports analysis files.
- [`scripts/compare_clips.py`](scripts/compare_clips.py) builds source-versus-generated contact sheets.
- [`references/templates.md`](references/templates.md) contains complete bilingual-guided prompts: A for silent micro-expression hooks (4–6s), B for English lip-sync (6–10s), C for multi-segment or multi-cut videos (>10s), D for a desk POV exam hook, and E for a hand-gesture talking-head cutback. It also has an archetype matrix and an AI-tell lookup table.

## 1. Pick the Reference Video

- Gather 1–3 candidate reference videos as actual video files (not links only) and confirm which one to replicate before running the breakdown.

## 2. Measure the Source

Save the reference with an ASCII filename such as `source.mp4`.

```bash
python3 scripts/analyze_ref.py source.mp4 --out-dir ./analysis --fps 2 --first-frame-sec 0.2
```

This writes `report.json`, `first_frame_clean.png`, `first_frame_grid.png`, `contact_sheet.jpg`, `cut_sheet.jpg` when candidate cuts exist, and `audio_16k.wav` when audio exists. The report includes an aspect-ratio label, candidate cut timestamps, shot durations, and an approximate speech-versus-music hint. If the chosen opening frame is near-black, the script shifts forward to a brighter frame.

Then:
- Inspect `analysis/contact_sheet.jpg` and closer frames around every key beat. Verify the detected scene cuts visually.
- Use the 10% grid in `analysis/first_frame_grid.png` to record head tilt plus eye, nose, and mouth coordinates (% of width/height, viewer's perspective).
- Check the volume measurements, audio classification, and `audio.content_hint` in `analysis/report.json`, then listen to `analysis/audio_16k.wav` to confirm whether there is speech, voiceover, instrumental BGM only, or silence. The hint is approximate. Never assume a talking-head look has spoken dialogue, and never assume a desk POV opening is silent without listening.
- Check `analysis/cut_sheet.jpg` before treating every candidate cut as a real shot change. A hand gesture or a change of on-screen content can be flagged as a cut.
- Record the aspect-ratio label (`9:16`, `16:9`, `1:1`) and the shot durations in `report.json`.
- Split the video into timestamped beats (e.g., opening reaction, product screen demo, feature close-up, ending reaction).
- For each person shot, note the micro-actions in order: gaze direction, whether eyes narrow/squint, blink timing, brow tension, mouth state, head tilt, hand placement, and framing distance.

## 3. Generate the Opening First Frame (Real-Photo Texture Reference)

Muse image-to-video (I2V) takes a clean still plus text. Do not upload the source video when it contains another person's face or burned-in captions.

- **Upload a real person's casual smartphone photo first as a texture/realism reference** to anchor real pores, uneven indoor lighting, natural under-eye shadows, stray hair, and phone front-camera grain/compression.
- Instruct the image generator to match the **real photo's camera texture, skin realism, and indoor lighting**, while generating an **original person** in the measured opening framing and expression.
- Write the still prompt in English (80–120 words), requiring: original person, no text, no subtitles, no watermark, phone front-camera texture, natural skin, no beauty filter.
- Save with an ASCII filename (e.g., `hook_frame0.png`). Non-ASCII filenames can fail on upload.
- Use the first-frame prompt in Template A or B of [`references/templates.md`](references/templates.md). Do not upload the source extraction, the grid image, or another person's face to Muse.

## 4. Write the Muse Video 2 Prompt

Upload order: **image first, text second**.

Select a template from [`references/templates.md`](references/templates.md) and adapt it to the measured shot:
- **Template A:** silent close-up micro-expression hook, 4–6 seconds.
- **Template B:** English talking-head lip-sync, 6–10 seconds. Use only when the intended clip has spoken dialogue.
- **Template C:** longer or multi-cut videos. Split at cuts or into segments of at most 10 seconds, continue continuous shots from the previous generated segment's last frame, and repeat the identity/outfit lock block verbatim.
- **Template D:** desk or dorm POV exam hook. The person shot is about 4 seconds, often looking down at a foreground laptop and then up toward the lens. Add the POV caption in the editor, then cut to real screen footage.
- **Template E:** hand-gesture talking head that cuts to a screen and later cuts back to the same person. Use a separate cutback first frame. Do not add walking unless the reference walks.

Rules:
- First sentence locks the uploaded image as frame 0 (identity, hair, outfit, earphones, lighting, skin).
- Specify duration, aspect ratio (`9:16` for vertical social), and `24fps` (Muse native is 720p / 24fps).
- Keep each generated shot at or under 10 seconds (4 seconds is ideal for a UGC reaction hook).
- Replace vague adjectives ("cinematic", "aesthetic", "premium") with measured framing and physical lighting cues.
- Write a continuous timeline from `0.00s` to the end.
- Lock 2–3 constant anchors (e.g., wired earphones & cords, bangs, closed mouth).
- Always specify the audio layer (even if quiet room tone, no music, no speech).
- Include a negative list.

### Opening Reaction Lessons
- **Avoid "eye roll" wording** if the source only glances slightly up/aside; video models often exaggerate upward gaze into excessive exposed sclera.
- **Preserve half-lidded / narrowed eyes** explicitly if the source reopens into a skeptical squint ("upper eyelids do not fully lift; eyes stay slightly narrowed").
- **Keep head motion subtle** when the source only tilts slightly.
- **Match extreme close-up framing** (face filling ~85% of frame, forehead and chin near edges, no shoulders/room).
- **Keep raw phone texture** (mild grain, slight compression, uneven indoor ambient light, natural under-eye shadow).

## 5. Frame-by-Frame Review & Targeted Fixes

When reviewing a generated clip, extract frames and compare side-by-side against the same timestamps in the source:

```bash
python3 scripts/compare_clips.py --source source.mp4 --generated generated.mp4 --times 0.5,1.2,2.5,3.2 --out compare.jpg
```

The top row is the source and the bottom row is the generated clip. For an ending or later segment, use `--generated-times` to map source timestamps to the generated clip's local timestamps:

```bash
python3 scripts/compare_clips.py --source source.mp4 --generated ending.mp4 --times 17.3,17.8,18.3 --generated-times 0.3,0.8,1.3 --out compare_ending.jpg
```

Inspect the comparison image and listen to both clips. Check:
- Framing distance
- Skin texture and lighting
- Gaze direction and eyelid openness
- Blink timing
- Head motion
- Hands and fingers
- Continuity (earphones, cords, hair)
- Audio

Fix only the specific mismatches in the next prompt; leave parts that already match untouched.

## 6. Separate First Frame for the Ending Shot

Do not reuse the opening still for the ending cutback, or the repeated frame 0 looks artificial.
- Use Template A4 in [`references/templates.md`](references/templates.md) for the separate ending still and its video prompt.
- Generate a second still for the ending using the opening still as identity reference: same person, outfit, earphones, and lighting, but already in the ending pose (e.g., hand already resting on forehead).
- In the ending video prompt, state that the hand is already in place and must stay there rather than lifting into frame again.
- **Fix gaze in the still first**: if the ending still looks downward, regenerate the still with eyes centered straight into the lens before running video generation.

## 7. Assemble in CapCut / Editor

- Trim the opening and ending AI clips to match the source beat durations (e.g., 3s opening, 1.5s ending).
- Insert real handheld smartphone footage of your product/app screen in the middle (slight natural hand shake feels authentic).
- Mute the Muse audio track and add upbeat BGM. For Template B, keep usable dialogue and lower the BGM underneath the voice.
- For multi-segment videos, follow Template C: remove duplicated join frames, align cuts to the beat, and lay one continuous BGM track across the edit.
- Add a centered translucent dark caption bar with white text (~60% frame height).
- Crop/zoom slightly if a generated clip is wider than the source, and add 10–15% grain if it looks too clean.

## AI Tell & Fix Lookup

Use the fuller table in [`references/templates.md`](references/templates.md). Fix only the mismatch.

| AI tell | Fix |
| --- | --- |
| Wide framing | Match the measured crop: extreme close-up face about 85%, chest-up eyes near Y24%, desk POV head top near Y33%. |
| Eye-roll sclera | Remove upward-roll wording; keep a tiny glance or eyes on the lens. |
| Downward gaze | Correct the still first, then lock pupils on the lens in the video prompt. |
| Frozen or malformed hands | Small continuous gestures, normal finger count; do not re-lift a hand that is already in place. |
| Lip-sync drift | Exact line once in quotes; shorten the word count if the mouth drifts. Measured talking hooks were about 180–280 wpm, but stable lip-sync may need fewer words. |
| Studio polish | Phone grain, slight compression, uneven indoor light; add grain in the edit if needed. |
| Repeated frame 0 | Separate ending or cutback still, already in the later pose. |

## 8. Deliverables

1. Source breakdown: duration, frame rate, aspect ratio, beats, audio, and micro-actions.
2. Opening first-frame step: ask for a real casual smartphone photo as a texture reference, then provide the English prompt for an original opening still.
3. Muse video prompt, with the image uploaded first.
4. If there is an ending person shot: a separate ending first-frame prompt and ending video prompt.
5. CapCut assembly steps.
6. After each generated clip: a comparison with the source and only the prompt changes needed.
