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
- [`scripts/check_talking_clip.py`](scripts/check_talking_clip.py) checks English dialogue length before generation and talking-head audio afterward.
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
- A hand on the head, in the hair, or holding an earphone cord is allowed in the first frame. If the still has one, plan its natural motion for the video timeline in Step 4 instead of regenerating the still.
- Use the first-frame prompt in Template A or B of [`references/templates.md`](references/templates.md). Do not upload the source extraction, the grid image, or another person's face to Muse.

### Optional: Dual-Image Texture Transfer

Use this when one generated still has the right ordinary person, framing, and pose (**Image 1**), but another image has better smartphone front-camera lighting, matte skin texture, and fine flyaway hair detail (**Image 2**).

- Upload both images **in order: Image 1 first, Image 2 second**, and ask the image generator to edit Image 1.
- Copy **only** the camera quality, lighting, and hair detail from Image 2. Never copy its face, identity, or pose.
- Keep Image 1's person, outfit, framing, and hand position. Save the result with an ASCII filename and use it as the new frame 0.
- In the Muse Video 2 prompt, append the [texture-lock clause](references/templates.md#dual-image-texture-transfer--双图质感迁移) so the transferred lighting, matte skin, and separate hair strands stay stable through the clip.
- The ready-to-use edit prompt is in [`references/templates.md`](references/templates.md#dual-image-texture-transfer--双图质感迁移).

## 4. Write the Muse Video 2 Prompt

Upload order: **image first, text second**.

Select a template from [`references/templates.md`](references/templates.md) and adapt it to the measured shot:
- **Template A:** silent close-up micro-expression hook, 4–6 seconds.
- **Template B:** English talking-head lip-sync, 6–10 seconds. Use only when the final spoken dialogue is English. For Chinese or other non-English dialogue, use the non-English route below.
- **Template C:** longer or multi-cut videos. Split at cuts or into segments of at most 10 seconds, continue continuous shots from the previous generated segment's last frame, and repeat the identity/outfit lock block verbatim.
- **Template D:** desk or dorm POV exam hook. The person shot is about 4 seconds, often looking down at a foreground laptop and then up toward the lens. Add the POV caption in the editor, then cut to real screen footage.
- **Template E:** hand-gesture talking head that cuts to a screen and later cuts back to the same person. Use a separate cutback first frame and choose Branch E1 (single voice track, recommended) or Branch E2 (both ends speak in Muse). Do not add walking unless the reference walks.

Rules:
- First sentence locks the uploaded image as frame 0 (identity, hair, outfit, earphones, lighting, skin).
- Specify duration, aspect ratio (`9:16` for vertical social), and `24fps` (Muse native is 720p / 24fps).
- Keep each generated shot at or under 10 seconds (4 seconds is ideal for a UGC reaction hook).
- Replace vague adjectives ("cinematic", "aesthetic", "premium") with measured framing and physical lighting cues.
- Write a continuous timeline from `0.00s` to the end.
- Lock 2–3 constant anchors (e.g., wired earphones & cords, bangs, closed mouth).
- Always specify the audio layer (even if quiet room tone, no music, no speech).
- Include a negative list.
- **Hands already raised in frame 0:** A hand on the head, in the hair, or holding an earphone cord in frame 0 is allowed. The failure is leaving that raised hand without a motion trajectory, which made Muse keep it frozen in place for all 8 seconds. Script its natural movement in the timeline: for example, it adjusts or tucks a stray strand during `0.00s–1.50s`, then lowers naturally out of frame or moves into a relaxed chest-level gesture. Do not leave it frozen where it starts.
- **Multi-word brand or product names:** Separate the words of a multi-word brand, product name, or uncommon proper noun with commas or pauses in the spoken line (for example, `"Study, Note, Flow"`), and add a pronunciation instruction such as "pronounce the words distinctly and slightly slower so they do not slur together". After generation, run `scripts/check_talking_clip.py --video ... --brand "Study Note Flow"`, listen to the reported timestamp, and highlight the name in the on-screen captions during CapCut assembly.

### Talking-Head Decision by Language

Choose the route from the **language of the final spoken dialogue**, not the language used to write the prompt.

| Final dialogue | Required route |
| --- | --- |
| **English** | Use Muse Video 2 native lip-sync with Template B or E. Before generating, run `scripts/check_talking_clip.py --dialogue ... --duration ...` and fix any warning. After generating, run `scripts/check_talking_clip.py --video ... --expected-dialogue ...`. |
| **Chinese or any other non-English language** | Do not use Muse native lip-sync. Follow the [talking-head language decision](references/templates.md#talking-head-language-decision) and generate a silent base clip. Then choose either (i) external voiceover in one fixed voice, or narration recorded in the editor, plus captions, or (ii) a dedicated external lip-sync tool using the final audio. |

### Multi-Segment Voice Continuity

When the edit goes from **opening person → screen demo → ending person cutback**, choose one branch before generating:

- **Branch E1 (Recommended — Single Voice Track):** Only the opening person speaks on camera, or the entire video uses one external voiceover. The middle screen demo and ending cutback share one continuous voiceover track. The ending is a silent nod, reaction, or forehead-hand shot from Template A4, adapted to the same character and framing. Mute the generated audio on the silent clips.
- **Branch E2 (Both Ends Speak in Muse):** English only. Paste the exact same voice, microphone, and room-tone description into both the opening and cutback prompts. Check each generated clip separately. In CapCut, normalize both voice clips to **-16 LUFS** and lay **one continuous light BGM** underneath the whole edit. If the two voices still sound like different people, switch to Branch E1.

### Talking-Head Precheck and Audio QA

[`scripts/check_talking_clip.py`](scripts/check_talking_clip.py) needs only Python 3.9+ and, for video checks, FFmpeg/ffprobe.

Before generating:

```bash
python3 scripts/check_talking_clip.py --dialogue "I used to spend ages organizing my notes, and now I put everything in one place." --duration 8
```

After generating:

```bash
python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --expected-dialogue "I used to spend ages organizing my notes, and now I put everything in one place."
```

To check a brand or product name, add `--brand` (repeat it for several names):

```bash
python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --expected-dialogue "I used to spend ages organizing my notes, and now I put everything in one place." --brand "Study Note Flow"
```

Run either mode alone, or combine them with `--dialogue`, `--duration`, and `--video`. Add `--json` for machine-readable output. The dialogue check warns when the line exceeds the word budget or has 14 or more words without an internal pause. The video check measures volume, late starts, a possible cutoff in the final 0.30 seconds, and quiet audio: when the clip is not silent and the mean volume is below `-30 dB`, it warns `low_volume` (change the threshold with `--min-mean-db`). With `--brand`, it warns `brand_slurred_or_missing` when a brand phrase is not transcribed verbatim or a matched brand word has probability below 0.65, and reports the timestamp to listen to. Optional local `faster-whisper` or `whisper` compares the transcript with the expected line. If neither is installed, audio measurements still run and the report says `asr_status: not_installed`; listen and verify the words manually.

Maximum words: 12 at 4s, 18 at 6s, 22 at 8s, and 26 at 10s. For any duration from 4s upward, the script uses `floor(3 × duration)` up to 6s, `floor(18 + 2 × (duration − 6))` from 6s to 10s, and `floor(2.6 × duration)` above 10s, with a warning to split clips longer than 10s. Remove the number of words shown in the warning or move extra details to the screen-demo voiceover.

**Evidence level (v4.1):** Two live 8-second Muse Video 2 English talking-head clips, each with 17 words and 2 internal commas, both finished speaking cleanly at 6.84–6.96s, left 1.00–1.18s of trailing silence, and had no tail cutoff. The upper zone (18–22 words at 8s) has not yet been stress-tested and remains a conservative ceiling. Observed failure modes in those two clips: (a) a hand already raised in frame 0 stayed frozen for the whole clip when no motion trajectory was written; (b) a three-word brand name was slurred into one blurred word (ASR confidence 0.30–0.46) while the other words transcribed cleanly; (c) mean volume varied by more than 12 dB between runs of the same prompt (-23.8 dB vs -36.6 dB).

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

For English talking-head clips, also run the post-generation audio check above with the exact dialogue from that clip. Watch the mouth while listening: transcription and volume checks cannot prove that the lips match the audio.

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
- When trimming a talking clip, keep the complete final word and check the trimmed clip again.
- For an opening person → screen demo → ending person edit, follow Branch E1 or Branch E2. For Chinese or other non-English dialogue, mute Muse audio, add the fixed-voice external narration or externally lip-synced audio, and add captions.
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
| Raised hand in frame 0 stays frozen for the whole talking clip | Keep the pose, but write its motion: adjust or tuck a strand in `0.00s–1.50s`, then lower it out of frame or move it into a relaxed chest-level gesture. |
| Multi-word brand name slurred together | Separate the brand words with commas, add "pronounce the words distinctly and slightly slower", check with `--brand`, and highlight the name in captions. |
| Quiet talking-head audio | Add "normal conversational volume, not whispered" to the prompt and normalize to -16 LUFS in CapCut. |
| Missing or cut-off final word | Run the post-generation talking-head check. Shorten the dialogue and leave the final 0.5 seconds silent. |
| Voice changes between segments | Use Branch E1, or apply Branch E2 with identical voice descriptions, -16 LUFS normalization, and continuous BGM. |
| Lip-sync drift | Exact line once in quotes; shorten the word count if the mouth drifts. Measured talking hooks were about 180–280 wpm, but stable lip-sync may need fewer words. |
| Studio polish | Phone grain, slight compression, uneven indoor light; add grain in the edit if needed. |
| Repeated frame 0 | Separate ending or cutback still, already in the later pose. |

## 8. Deliverables

1. Source breakdown: duration, frame rate, aspect ratio, beats, audio, and micro-actions.
2. Opening first-frame step: ask for a real casual smartphone photo as a texture reference, then provide the English prompt for an original opening still.
3. Muse video prompt, with the image uploaded first. For talking-head videos, state the language route and, for cutbacks, Branch E1 or E2.
4. If there is an ending person shot: a separate ending first-frame prompt and ending video prompt.
5. CapCut assembly steps.
6. After each generated clip: a comparison with the source and only the prompt changes needed.
