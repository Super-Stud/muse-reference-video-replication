---
name: muse-reference-video-replication
description: Replicate a reference short video (UGC reaction, presenter hook, or product ad) into an original promo clip with Meta Muse Video 2 using ffmpeg measurement, a real-photo texture reference for the opening still, frame-by-frame review, separate ending first frames, and CapCut assembly.
---

# Muse Reference Video Replication

Turn a reference short video into an original product promo. Copy the shot structure, framing, timing, and micro-expressions. Never upload another person's face, burned-in captions, or copyrighted footage directly into Muse.

## 1. Pick the Reference Video

- Gather 1–3 candidate reference videos as actual video files (not links only) and confirm which one to replicate before running the breakdown.

## 2. Measure the Source

Save the reference with an ASCII filename such as `source.mp4`.

```bash
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -show_entries format=duration -of default=nw=1 source.mp4
ffmpeg -y -i source.mp4 -vf "fps=2,scale=240:-1,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x4" -frames:v 1 contact_sheet.jpg
ffmpeg -y -ss 0.2 -i source.mp4 -frames:v 1 first_frame_clean.png
ffmpeg -y -i source.mp4 -vn -ac 1 -ar 16000 audio_16k.wav
```

Then:
- Inspect the contact sheet and closer frames around every key beat.
- Overlay a 10% grid on the opening frame and record head tilt plus eye, nose, and mouth coordinates (% of width/height, viewer's perspective).
- Inspect the audio (`volumedetect` or playback) to confirm whether there is speech, voiceover, instrumental BGM only, or silence. Never assume a talking-head look has spoken dialogue.
- Split the video into timestamped beats (e.g., opening reaction, product screen demo, feature close-up, ending reaction).
- For each person shot, note the micro-actions in order: gaze direction, whether eyes narrow/squint, blink timing, brow tension, mouth state, head tilt, hand placement, and framing distance.

## 3. Generate the Opening First Frame (Real-Photo Texture Reference)

Muse image-to-video (I2V) takes a clean still plus text. Do not upload the source video when it contains another person's face or burned-in captions.

- **Upload a real person's casual smartphone photo first as a texture/realism reference** to anchor real pores, uneven indoor lighting, natural under-eye shadows, stray hair, and phone front-camera grain/compression.
- Instruct the image generator to match the **real photo's camera texture, skin realism, and indoor lighting**, while generating an **original person** in the measured opening framing and expression.
- Write the still prompt in English (80–120 words), requiring: original person, no text, no subtitles, no watermark, phone front-camera texture, natural skin, no beauty filter.
- Save with an ASCII filename (e.g., `hook_frame0.png`). Non-ASCII filenames can fail on upload.

## 4. Write the Muse Video 2 Prompt

Upload order: **image first, text second**.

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
- Generate a second still for the ending using the opening still as identity reference: same person, outfit, earphones, and lighting, but already in the ending pose (e.g., hand already resting on forehead).
- In the ending video prompt, state that the hand is already in place and must stay there rather than lifting into frame again.
- **Fix gaze in the still first**: if the ending still looks downward, regenerate the still with eyes centered straight into the lens before running video generation.

## 7. Assemble in CapCut / Editor

- Trim the opening and ending AI clips to match the source beat durations (e.g., 3s opening, 1.5s ending).
- Insert real handheld smartphone footage of your product/app screen in the middle (slight natural hand shake feels authentic).
- Mute the Muse audio track and add upbeat BGM.
- Add a centered translucent dark caption bar with white text (~60% frame height).
- Crop/zoom slightly if a generated clip is wider than the source, and add 10–15% grain if it looks too clean.
