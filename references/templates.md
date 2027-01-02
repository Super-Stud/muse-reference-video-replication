# Muse Video 2 Prompt Templates / Muse Video 2 提示词模板

Choose the template that matches the measured reference shot. All directions are from the viewer's perspective. Adapt timings, framing, and clothing to your own reference.

根据原片实测画面选择模板。所有方向均以观看者视角为准。请按自己的参考视频调整时间、构图和服装。

| Template | Use case / 适用场景 | Duration / 时长 |
| --- | --- | --- |
| [A](#template-a-silent-micro-expression-ugc-hook-46s) | Silent close-up reaction / 无台词近景微表情 | 4–6s |
| [B](#template-b-english-talking-head-lip-sync-610s) | English speaking-to-camera / 英文口播对口型 | 6–10s |
| [C](#template-c-multi-segment-continuation-10s--multi-cut) | Longer or multi-cut video / 超长或多镜头视频 | >10s, each segment ≤10s |
| [D](#template-d-desk-pov-exam-hook) | Desk POV exam hook, then screen / 书桌 POV 考试钩子，再切实拍屏幕 | opening person shot about 4s |
| [E](#template-e-hand-gesture-talking-head-cutback) | Hand-gesture talking head with a later cutback / 手势口播，后面切回同一人 | opening talk about 7–14s, cutback about 3–5s |

## General Rules / 通用规则

- **Upload image first, then paste the text.** Use ASCII filenames such as `hook_frame0.png`.
- **先上传图片，再粘贴文字。** 文件名使用纯英文。
- Create original characters. Never upload the reference video containing another person's face, burned-in captions, or copyrighted footage.
- 生成原创人物，不要把含有他人面孔、内嵌字幕或受版权保护内容的原视频直接上传。
- Use only the clean still. Never upload `first_frame_grid.png`; it is for measurement only.
- 只上传干净的首帧图，网格图仅用于测量。
- The examples below are complete and can be copied directly. If you change the duration, rewrite the timeline so it covers the full clip without gaps.
- 下面的示例可以直接复制。修改时长时，同步调整时间轴，使其连续覆盖整段视频。

---

## Talking-Head Language Decision

Choose by the language the audience will hear. / 按观众最终听到的口播语言选择路线。

### English → Muse Video 2 native lip-sync / 英文原生对口型

- Use Template B or Template E. Put the exact English dialogue once inside straight double quotes.
- Before generation, run `python3 scripts/check_talking_clip.py --dialogue "Your English line here." --duration 8`. Fix warnings before generating.
- After generation, run `python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --expected-dialogue "Your English line here."`, then listen and check the mouth.

### Chinese or other non-English → external audio / 中文或其他非英语口播

**Do not ask Muse to generate native Chinese or other non-English lip-sync.** Generate the silent base clip below, then choose one option:

1. **Voiceover:** Add external narration in one fixed voice, or record narration in CapCut, and add captions in the final language.
2. **Dedicated lip-sync:** Send the silent base clip and the final external audio to a separate lip-sync tool. Check mouth sync and the final word afterward.

**不要让 Muse 直接生成中文或其他非英语的原生对口型。** 先生成下面的无台词底片，再使用同一个固定音色的外部配音或剪映旁白并添加字幕，或者把底片和最终音频交给专门的外部对口型工具。

```text
严格以上传图片作为第 0 帧，锁定同一人物的脸、发型、服装、室内背景、光线和手机前置肤质。
生成 6.0 秒、9:16 竖屏、720p、24fps 的写实一镜到底手机自拍。

0.00–2.00 秒：直视镜头，轻微点头，双手在胸前做小幅度自然手势。
2.00–2.30 秒：自然眨眼一次，眨完继续直视镜头。
2.30–6.00 秒：继续小幅手势或保持平静反应，最后 0.5 秒动作放缓并保持稳定。

全程嘴部清晰可见，嘴唇自然闭合，不说话，不做说话口型。保持胸部以上构图和轻微手持微晃。
声音：只有安静的室内底噪，无对白，无背景音乐。
禁止开口说话、禁止对口型、禁止翻白眼、禁止手指畸形、禁止手遮住嘴、禁止换脸、禁止切镜、禁止文字、字幕、水印。
```

For non-English audio QA, run `python3 scripts/check_talking_clip.py --video /path/to/final.mp4 --skip-asr` to measure volume, delays, and ending cutoff. The dialogue budget and automatic transcription in this script are designed for English; verify other languages by listening.

---

## Dual-Image Texture Transfer / 双图质感迁移

**English:** Optional advanced first-frame step. Use it when one generated still (Image 1) has the right ordinary person, framing, and pose, and another image (Image 2) has better smartphone front-camera lighting, matte skin texture, and fine flyaway hair detail. Upload **Image 1 first, then Image 2**, and edit Image 1. Copy only the camera quality, lighting, and hair detail from Image 2, never its face, identity, or pose. Adapt the clothing, framing, and hand details to Image 1. Save the result as `talk_frame0_texture.png`.

**中文：** 可选的进阶首帧步骤。当一张已生成的首帧（图 1）人物、构图和姿势合适，而另一张图（图 2）的手机前置光线、哑光肤质和细碎发更自然时使用。**先上传图 1，再上传图 2**，在图 1 的基础上修改。只从图 2 迁移相机质感、光线和头发细节，不迁移它的脸、人物身份或姿势。服装、构图和手部细节按图 1 调整。保存为 `talk_frame0_texture.png`。

```text
Edit the first image, keeping the same adult student's identity, clothing, framing, and current hand position. Copy only the camera quality, lighting, and hair detail from the second image, not its face, identity, or hand pose. Use soft, even warm-neutral indoor light across the face and lift harsh shadows around the eye sockets. If the first image has a bright cluttered background, simplify it toward a plain wall. Add separate fine hair strands, irregular wispy hairs above the crown, and a few thin strands falling across the forehead and cheeks. Preserve natural matte skin with faint pores and subtle under-eye shadows, distinct eyelashes, and soft lip texture. Vertical 9:16, casual smartphone front-camera photo, sharp eyes and hair, mild phone compression. No beauty filter, no studio lighting, no text, no subtitles, no watermark.
```

**Muse Video 2 texture-lock clause / Muse Video 2 质感锁定句：** Append this to the end of the video prompt for the new first frame.

把下面这段加到新首帧对应的视频提示词末尾。

```text
Preserve the first frame's soft warm-neutral lighting, natural matte skin, and individually visible flyaway hair strands throughout the entire clip. Keep the eyes, eyelashes, and loose flyaway hairs clearly defined while the person speaks; avoid smoothing the skin or merging the hair into dark clumps.
```

---

## Template A: Silent Micro-Expression UGC Hook (4–6s)

### A1. Opening first frame / 开头首帧

**English:** First upload a casual smartphone photo of a real person, with permission, as a texture reference only. Generate an original adult character. Check that the face fills the frame and the skin looks like an ordinary phone photo. Save as `hook_frame0.png`.

**中文：** 先上传一张已获授权的真人手机随手拍，仅参考其质感。生成原创成年人物。检查脸部是否占满画面、肤质是否像普通手机直出，保存为 `hook_frame0.png`。

```text
Use the uploaded real smartphone photo only as a texture reference for camera texture, skin realism, and indoor lighting. Create a different, original adult East Asian woman around 25, with messy dark brown hair, loose bangs, white wired earphones, and a grey crew-neck top.

Vertical 9:16 ultra-close-up casual iPhone front-camera selfie. Her face fills about 85% of the frame; forehead and chin near the edges. In a measured square close-up hook, the eyes sat near Y40% and the mouth near Y78%, with the top of the hair close to Y5%. Eyes halfway down the frame look straight into the lens, brows slightly furrowed, mouth closed. Uneven cool laptop light and warm ambient light. Natural pores, subtle dark circles, uneven skin tone, mild shadow grain and slight 720p compression. No beauty filter, no studio lighting, no text, no subtitles, no watermark.
```

### A2. Muse Video 2: 4-second micro-action timeline / 4 秒微动作时间轴

**English:** Upload `hook_frame0.png`, then paste this prompt. Describe a tiny sideways glance rather than an "eye roll". After the blink, keep the eyes slightly narrowed if that matches the reference.

**中文：** 上传 `hook_frame0.png` 后粘贴以下提示词。轻微斜视不要写成「翻白眼」。如果原片眨眼后眼睛微微眯小，就要求睁眼后一直保持半睁。

```text
严格以上传的开头首帧图片作为第 0 帧，锁定同一人物的脸、深棕色凌乱头发、灰色圆领上衣、白色有线耳机、室内光线和真实皮肤质感。
生成 4.0 秒、9:16 竖屏、720p、24fps 的写实手机前置自拍视频，一镜到底。所有方向以观看者视角为准。

【构图与固定元素】
保持脸部占画面约 85% 的极近景，额头和下巴靠近画面边缘。只有轻微自然的手持微晃，不拉远、不变焦、不切镜。
全程固定：双耳白色有线耳机及细白线、额前凌乱碎刘海、嘴唇自然闭合。

【逐秒动作】
0.00–0.60 秒：直视镜头，眉头轻轻皱起，眼睛正常睁开，嘴角放松。
0.60–2.00 秒：眼球仅向画面左上方极轻微移动约 5–10 度后停住，虹膜大部分仍可见，眼睛保持正常睁开。头部只向一侧轻偏约 1–2 度。
2.00–2.50 秒：视线平缓回到镜头，自然闭眼一次。
2.50–3.40 秒：重新睁眼时，上眼皮不要完全抬起，眼睛保持自然的半睁、微微眯小状态，视线落在镜头上，眉头继续轻皱。
3.40–4.00 秒：保持半睁、微微眯小的眼睛看向镜头，伴一次极轻的呼气，嘴唇不动。

【眼神限制】
斜视幅度必须很小；眼球下方不出现大片眼白。保留上下眼皮自然覆盖范围。眨眼后不要把眼睛重新睁大，后半段持续保持轻微眯眼。

【画质】
保持手机前置直出质感：轻微 720p 压缩、暗部噪点、不均匀室内光、自然黑眼圈、细小毛孔和轻微肤色不均。

【声音】
只有安静室内的微弱底噪和一次轻微呼气。无配乐，无对白，不说话。

【负面限制】
禁止翻白眼、禁止眼球大幅上翻、禁止露出大片眼白、禁止睁眼后恢复完全睁大、禁止大幅摇头、禁止夸张鬼脸、禁止开口说话、禁止对口型、禁止换脸、禁止耳机线消失或错位、禁止影棚打光、禁止美颜磨皮、禁止蜡像皮肤、禁止镜头拉远、禁止切镜、禁止慢动作、禁止文字、字幕、水印、Logo。
```

**If the generated clip still exaggerates the glance:** remove the upward movement entirely. Replace 0.60–2.00s with: `持续直视镜头，仅轻微皱眉，头部轻轻偏 1 度。` / 如果仍然翻眼，删除所有向上看的描述，改为持续直视镜头和轻微皱眉。

### A3. Optional 6-second timeline / 可选 6 秒时间轴

For a 6-second clip, change the duration to `6.0 秒` and replace the timeline above with this one. Keep the eye guardrails.

生成 6 秒版本时，将时长改为 `6.0 秒`，并用下面的时间轴替换原时间轴，保留眼神限制。

```text
0.00–1.00 秒：直视镜头，眉头轻轻皱起，眼睛正常睁开，嘴唇闭合。
1.00–3.00 秒：眼球向画面左上方极轻微移动约 5–10 度，虹膜大部分仍可见，不露出大片眼白。头部只轻偏 1–2 度。
3.00–3.50 秒：视线回到镜头，自然闭眼一次。
3.50–5.00 秒：重新睁眼，上眼皮不要完全抬起，眼睛保持自然半睁、微微眯小，直视镜头。
5.00–6.00 秒：保持轻微眯眼和轻皱眉，极轻地呼气，嘴唇不动。
```

### A4. Separate ending first frame and gaze lock / 独立结尾首帧与眼神锁定

**English:** Upload the approved opening still `hook_frame0.png` as the identity reference and create a separate ending image. The hand must already be in position. **Check the eyes in this still before generating video.** If the gaze points downward, regenerate the still first. Save as `ending_frame0.png`.

**中文：** 上传已确认的开头图 `hook_frame0.png` 作为人物参考，单独生成结尾图，手在第一帧就已经搭在额头上。**生成视频前先检查静态图的眼神。** 如果眼神向下，先重出静态图。保存为 `ending_frame0.png`。

```text
Use the uploaded image as the identity reference. Keep the same person's face, messy dark brown hair, grey crew-neck top, white wired earphones, indoor lighting, and phone front-camera texture. Create a separate vertical 9:16 extreme close-up: face fills about 85% of the frame, shoulders barely visible, head tilted slightly differently. Her right-side hand, from the viewer's perspective, already rests on her right hairline, five fingers together and slightly bent, eyes unobstructed. She looks straight into the camera lens, pupils centered, eyelids naturally open, unimpressed and slightly tired. Mouth closed. Natural skin texture, mild phone grain, no beauty filter, no text, no subtitles, no watermark.
```

**Ending video / 结尾视频：** Upload `ending_frame0.png` first. / 先上传 `ending_frame0.png`。

```text
严格以上传的结尾首帧作为第 0 帧。画面右侧的手已经搭在额头右侧发际线上，锁定同一人物的脸、深棕色凌乱头发、灰色圆领上衣、白色有线耳机、光线和手机前置肤质。
生成 4.0 秒、9:16 竖屏、720p、24fps 的写实一镜到底手机前置自拍。

0.00–1.80 秒：手一直搭在额头上，只有极轻微的呼吸晃动。双眼直视镜头，瞳孔保持在眼睛正中，表情平淡、无语、略疲惫。
1.80–2.10 秒：自然快速眨眼一次，眨完立刻恢复直视镜头，眼睛保持自然睁开。
2.10–4.00 秒：继续直视镜头，保持扶额姿势，头部只有很小的晃动。

全程保持极近景和轻微手持微晃。白色耳机线位置自然稳定。嘴唇闭合不说话。
声音：只有安静室内微弱底噪，无配乐，无对白。

禁止抬手入画、禁止把手移开、禁止眼神下垂、禁止看向旁边、禁止翻白眼、禁止露出大片眼白、禁止半闭眼发呆、禁止手指畸形或多指、禁止手掌遮挡眼睛、禁止开口说话、禁止对口型、禁止换脸、禁止镜头拉远、禁止切镜、禁止美颜磨皮、禁止文字、字幕、水印、Logo。
```

Trim a stable 1–2 seconds in CapCut. / 在剪映中截取稳定的 1–2 秒作为结尾。

---

## Template B: English Talking-Head Lip-Sync (6–10s)

**English:** Template B is for English dialogue only; use Muse Video 2 native English speech for a short product introduction. For Chinese or other languages, follow the [language decision](#talking-head-language-decision). Put only the exact spoken words inside straight double quotes. Write the dialogue once so the model does not repeat it. Keep a single speaker, with the mouth fully visible.

**中文：** 模板 B 仅用于英文台词，短口播使用 Muse Video 2 原生英文语音。中文或其他语言请使用上面的非英语路线。只有需要说出的原文才放进英文直双引号中。台词只写一次，避免模型重复说话。保持单人说话，嘴部始终清晰可见。

### Dialogue length / 台词长度

- **Stable lip-sync default, 8 seconds:** 15–22 English words.
- **6 seconds:** about 11–16 words.
- **10 seconds:** about 19–26 words.
- Maximum generated-dialogue budget: 12 words at 4s, 18 at 6s, 22 at 8s, and 26 at 10s. Check with `scripts/check_talking_clip.py` before generating. Add an internal comma, period, dash, or question mark when the line has 14 or more words.
- **Evidence level (v4.1):** Two live 8-second Muse Video 2 English talking-head clips, each with 17 words and 2 internal commas, both finished speaking cleanly at 6.84–6.96s, left 1.00–1.18s of trailing silence, and had no tail cutoff. The upper zone (18–22 words at 8s) has not yet been stress-tested and remains a conservative ceiling. Observed failure modes: (a) a hand already raised in frame 0 stayed frozen when no motion trajectory was written; (b) a three-word brand name was slurred into one blurred word (ASR confidence 0.30–0.46) while the other words transcribed cleanly; (c) mean volume varied by more than 12 dB between runs of the same prompt (-23.8 dB vs -36.6 dB).
- **实测证据（v4.1）：** 两条实测 8 秒 Muse Video 2 英文口播（各 17 个词、2 个句中逗号）都在 6.84–6.96 秒干净说完，结尾留有 1.00–1.18 秒静音，没有尾字截断。8 秒 18–22 词的上限区间尚未压测，仍作为保守上限。实测发现的问题：(a) 首帧已抬起的手如果没写动作轨迹，会整段定格；(b) 三词品牌名容易被连读糊掉（识别置信度 0.30–0.46），其余词识别清楚；(c) 同一提示词两次生成的平均音量相差超过 12 dB（-23.8 dB 与 -36.6 dB）。
- **Multi-word brand or product names:** In two live 8-second English talking-head clips, a three-word brand name was slurred into one blurred word. Separate the words of a multi-word brand, product name, or uncommon proper noun with commas in the spoken line, for example `"..., and using Study, Note, Flow saved my exam prep."`, and add: `Pronounce the words "Study", "Note", and "Flow" distinctly and slightly slower, with clear separation, so they do not slur together.` After generation, check with `python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --brand "Study Note Flow"`, listen to the reported timestamp, and highlight the name in the captions during CapCut assembly.
- **多词品牌名或产品名：** 两条实测 8 秒英文口播中，三词品牌名被连读成一个含糊的词。把多词品牌名、产品名或不常见专有名词的各个词用逗号隔开，例如 `"Study, Note, Flow"`，并加上逐词清晰、稍慢吐字的发音说明。生成后用 `--brand "Study Note Flow"` 检查，试听报告给出的时间点，并在剪映字幕中高亮该名称。
- **Hand already raised in frame 0:** A hand on the head, in the hair, or holding an earphone cord is allowed in frame 0. If the timeline does not give that hand a motion, Muse can keep it frozen in place for the whole clip. Write its natural movement, for example: `0.00s–1.50s: casually adjusts or tucks a stray strand of hair, then lowers the hand naturally out of frame or moves it into a relaxed gesture at chest level.`
- **首帧已抬起的手：** 首帧里手可以放在头上、头发上或捏着耳机线。如果时间轴没有给这只手写动作，Muse 可能让它整段定格不动。要写清自然动作轨迹，例如 `0.00s–1.50s` 顺手理一下或别一下碎发，然后自然放下离开画面，或转为胸前放松的手势。
- Measured study/productivity talking-head clips often speak faster, about **180–280 words per minute**. At that pace, 4 seconds is about 12–19 words, 6 seconds about 18–28 words, and 8 seconds about 24–37 words. Do not copy that measured pace into the generation prompt by default. Start with the conservative budget; if the lips drift, shorten the line further.
- A silent reaction hook can still have music. Check the audio content hint and listen before writing dialogue.
- Read the line aloud before generating. Leave roughly 0.3–0.5 seconds before speaking and a short pause at the end. Long words need more time.
- 生成前先把台词朗读一遍。开头留约 0.3–0.5 秒，结尾留短暂停顿。长单词较多时减少词数。

### B1. First frame / 首帧

Upload a permitted real smartphone photo as a texture reference only. / 先上传已获授权的真人手机照片，仅作为质感参考。

```text
Use the uploaded real smartphone photo only as a reference for camera texture, skin realism, and indoor lighting. Create a different, original adult man around 30, with short black hair, a navy blue crew-neck sweatshirt, and white wired earphones. Vertical 9:16 casual smartphone front-camera shot, upper chest to just above the head, in a plain room. He looks straight into the lens, lips naturally closed, eyes and mouth unobstructed. Uneven window light from the viewer's left and a warm lamp behind. Natural skin texture, slight under-eye shadows, mild phone grain and slight 720p compression. No beauty filter, no studio lighting, no text, no subtitles, no watermark.
```

Save as `talk_frame0.png`. / 保存为 `talk_frame0.png`。

A hand on the head, in the hair, or on an earphone cord is allowed in this still. If it is there, give it a natural motion in the video timeline below. / 首帧里手可以放在头上、头发上或耳机线上。如果有，请在下面的视频时间轴中给它写自然动作。

### B2. Muse Video 2: 8-second English speech / 8 秒英文口播

The dialogue below contains 18 words. / 下面的台词共 18 个英文单词。

```text
严格以上传图片作为第 0 帧，锁定同一位成年男性的脸、黑色短发、深蓝色圆领卫衣、白色有线耳机、房间背景、光线和手机前置肤质。
生成 8.0 秒、9:16 竖屏、720p、24fps 的写实英文口播视频，一镜到底。

【构图与固定元素】
保持胸部以上到头顶的近景，人物直视镜头，嘴部全程清晰无遮挡。手机有轻微自然手持微晃，不推拉、不切镜。
固定元素：深蓝色圆领卫衣、双耳白色有线耳机及细白线、背景中的室内布置。

【英文台词】
人物只用自然、清晰的英语说一次下面双引号内的完整台词：
"I used to spend ages organizing my notes. Now I put everything in one place and save time."

【时间轴】
0.00–0.40 秒：直视镜头，嘴唇自然闭合，轻轻吸气。
0.40–7.40 秒：以自然对话语速说出上述完整英文台词，只说一次。嘴唇、下颌和面部肌肉与每一个发音同步，句号处短暂停顿。中间自然眨眼一次，头部只有轻微点动。
7.40–8.00 秒：说完最后一个词后自然闭嘴，直视镜头，嘴角轻微放松。

【声音】
近距离收音，清晰、干燥的成年男性英语人声位于主要音轨，音量稳定，只有极轻微的室内底噪。无背景音乐，无其他说话人，无回声。

【画质】
保持手机前置直出质感，保留自然皮肤纹理、轻微肤色不均、暗部噪点和不均匀室内光线。

【口型与画面负面限制】
禁止口型与声音不同步、禁止口型提前或滞后、禁止嘴唇漂移、禁止嘴型左右变形、禁止牙齿闪烁或变形、禁止重复台词、禁止漏词、禁止添加台词、禁止其他人声、禁止说完后继续动嘴、禁止手或头发遮嘴、禁止换脸、禁止耳机线消失、禁止切镜、禁止推拉镜头、禁止美颜磨皮、禁止背景音乐、禁止文字、字幕、水印、Logo。
```

### Other durations / 其他时长

Replace the duration, the quoted dialogue, and the full timeline together. Keep the remaining blocks.

替换时长时，同时替换双引号内的台词和完整时间轴，其余部分保留。

**6 seconds / 6 秒**

```text
"I put all my notes in one place, and now everything is easier to find."
0.00–0.40 秒：直视镜头，嘴唇闭合。
0.40–5.40 秒：自然清晰地说出完整英文台词一次，口型与声音同步。
5.40–6.00 秒：自然闭嘴，直视镜头。
```

**10 seconds / 10 秒**

```text
"I used to spend ages organizing my notes. Now I put everything in one place, and I can find what I need."
0.00–0.40 秒：直视镜头，嘴唇闭合。
0.40–9.30 秒：自然清晰地说出完整英文台词一次，口型与声音同步。
9.30–10.00 秒：自然闭嘴，直视镜头。
```

**Editing / 剪辑：** Run `python3 scripts/check_talking_clip.py --video /path/to/generated.mp4 --expected-dialogue "Your English line here."`. Keep the spoken voice in CapCut and lower the separate BGM underneath it. Listen to the full clip and check lip sync at normal speed. If the lips drift, shorten the dialogue and regenerate only that clip.

**剪辑：** 在剪映中保留人声，将单独添加的背景音乐压低。以正常速度检查完整视频的口型；如果口型漂移，缩短台词并只重新生成该段。

---

## Template C: Multi-Segment Continuation (>10s / Multi-Cut)

### C1. Split the reference / 拆分原片

**English:** Use `scene_cuts` in `analysis/report.json` and verify each cut on the contact sheet. Split at existing cuts first. Divide any remaining shot longer than 10 seconds into segments of at most 10 seconds. End continuous segments near a brief pause or stable pose, never in the middle of a spoken word.

**中文：** 查看 `analysis/report.json` 中的 `scene_cuts`，并结合联系表核对切镜位置。优先在原有切镜处拆分；单个镜头超过 10 秒时，再拆成每段不超过 10 秒的片段。连续镜头尽量在短暂停顿或稳定姿势处拆分，不要在一个词说到一半时拆开。

Example 22-second sequence / 22 秒示例：

| Segment | Source time / 原片时间 | Duration | Starting image / 起始图 |
| --- | --- | --- | --- |
| 1 | 0–8s | 8s | Original opening still / 原创开头首帧 |
| 2 | 8–16s | 8s | Last frame of generated segment 1 / 生成第 1 段的末帧 |
| 3 | 16–22s | 6s | New still for the new shot / 新镜头的独立首帧 |

Identity, clothing, and background can drift after several chained generations. Prefer short chains, or insert real product footage between generated shots.

连续续接多段后，人物、服装和背景可能逐渐漂移。尽量减少连续续接次数，或在生成镜头之间插入真实产品录屏。

### C2. Extract the last frame / 提取末帧

This saves the final decoded frame of the previous generated segment. Review it before uploading. If it is blurry or distorted, regenerate that segment or use a clean earlier frame and trim the previous segment to that frame.

以下命令保存上一段生成视频的最后一个解码帧。上传前检查画面；如果模糊或变形，重做该段，或改用前面干净的一帧，并把上一段裁到该帧结束。

```bash
ffmpeg -y -sseof -1 -i segment1.mp4 -map 0:v:0 -an -vf reverse -frames:v 1 -update 1 segment2_frame0.png
```

For a new shot at an existing cut, generate a separate first frame using the approved opening still as identity reference, already showing the new shot's pose and framing.

如果是原片切镜处的新镜头，以已确认的开头首帧作为人物参考，单独生成一张已经处于新镜头姿势和构图的首帧。

### C3. Identity and outfit lock / 人物与服装锁定

**Copy this block verbatim into every segment.** Customize it once before the first segment, then do not paraphrase it.

**将下面整段原样复制到每一段。** 只在生成第一段前按实际人物修改一次，之后不要改写。

```text
【全片固定人物与穿搭】
同一位约 25 岁的原创成年东亚女性：深棕色及肩凌乱长发，额前碎刘海，浅灰色圆领长袖卫衣，双耳佩戴白色有线耳机，细白线沿脖子两侧向下垂落。保留自然皮肤毛孔、轻微肤色不均和淡淡黑眼圈。场景为同一间室内卧室，背景是浅色墙面和画面左侧的米白色窗帘。画面前方有偏冷的笔记本电脑屏幕光，室内另有约 3200K 的暖色环境光。保持手机前置直出质感、轻微暗部噪点和轻微 720p 压缩。
```

### C4. Segment 1 / 第 1 段

Create the opening still with Template A1, adjusting clothing to match the lock block. Upload `hook_frame0.png`.

按模板 A1 制作开头首帧，并将服装调整为与锁定描述一致。上传 `hook_frame0.png`。

```text
严格以上传图片作为第 0 帧，锁定人物、发型、穿搭、耳机、背景、光线和皮肤质感。
生成第 1 段：8.0 秒、9:16 竖屏、720p、24fps，写实手机前置视频，一镜到底。所有方向以观看者视角为准。

【全片固定人物与穿搭】
同一位约 25 岁的原创成年东亚女性：深棕色及肩凌乱长发，额前碎刘海，浅灰色圆领长袖卫衣，双耳佩戴白色有线耳机，细白线沿脖子两侧向下垂落。保留自然皮肤毛孔、轻微肤色不均和淡淡黑眼圈。场景为同一间室内卧室，背景是浅色墙面和画面左侧的米白色窗帘。画面前方有偏冷的笔记本电脑屏幕光，室内另有约 3200K 的暖色环境光。保持手机前置直出质感、轻微暗部噪点和轻微 720p 压缩。

【节奏】
按 120 BPM 的节奏设计动作，每拍 0.5 秒，每 4 拍 2 秒。动作幅度保持克制，不需要每个人物动作都跳动。

【时间轴】
0.00–2.00 秒：直视镜头，眉头轻皱，嘴唇闭合。
2.00–4.00 秒：自然眨眼一次，头部向画面右侧轻偏约 2 度。
4.00–6.00 秒：视线缓慢移向画面下方的桌面，头部保持基本不动。
6.00–8.00 秒：保持看向桌面的姿势，轻微呼气，最后 0.5 秒稳定停留。

【声音】
只有安静室内微弱底噪。无对白，无背景音乐。
【负面限制】
禁止换脸、禁止改变发型或服装、禁止耳机线消失、禁止背景变化、禁止翻白眼、禁止开口说话、禁止切镜、禁止突然变焦、禁止美颜磨皮、禁止文字、字幕、水印、Logo。
```

### C5. Segment 2, continuous continuation / 第 2 段，连续续接

Upload `segment2_frame0.png`. Each prompt uses a local timeline starting at 0.00s.

上传 `segment2_frame0.png`。每一段的时间轴都从本段的 0.00 秒重新开始。

```text
严格以上传图片作为第 0 帧，这是上一段视频的最后一帧。从上一段结束时的姿势、视线、头部角度和构图无缝继续，锁定人物、发型、穿搭、耳机、背景、光线和皮肤质感。
生成第 2 段：8.0 秒、9:16 竖屏、720p、24fps，写实手机前置视频，一镜到底。所有方向以观看者视角为准。

【全片固定人物与穿搭】
同一位约 25 岁的原创成年东亚女性：深棕色及肩凌乱长发，额前碎刘海，浅灰色圆领长袖卫衣，双耳佩戴白色有线耳机，细白线沿脖子两侧向下垂落。保留自然皮肤毛孔、轻微肤色不均和淡淡黑眼圈。场景为同一间室内卧室，背景是浅色墙面和画面左侧的米白色窗帘。画面前方有偏冷的笔记本电脑屏幕光，室内另有约 3200K 的暖色环境光。保持手机前置直出质感、轻微暗部噪点和轻微 720p 压缩。

【节奏】
延续 120 BPM 节奏，每拍 0.5 秒，每 4 拍 2 秒。起始节拍与上一段连续，动作幅度克制。

【时间轴】
0.00–2.00 秒：延续上一帧看向画面下方桌面的姿势，停留片刻。
2.00–4.00 秒：缓慢抬起视线回到镜头，头部恢复自然直立。
4.00–6.00 秒：直视镜头，自然眨眼一次，眉头放松。
6.00–8.00 秒：嘴角出现很轻的笑意，嘴唇保持闭合，最后 0.5 秒稳定停留。

【声音】
只有与上一段相同的安静室内微弱底噪。无对白，无背景音乐。
【负面限制】
禁止重新开始或重复上一段动作、禁止姿势跳变、禁止换脸、禁止改变发型或服装、禁止耳机线消失、禁止背景变化、禁止翻白眼、禁止开口说话、禁止切镜、禁止突然变焦、禁止美颜磨皮、禁止文字、字幕、水印、Logo。
```

### C6. Segment 3, new shot at a cut / 第 3 段，切镜后的新镜头

For the 6-second ending, use the separate ending first-frame prompt in A4, matching the light grey long-sleeve sweatshirt. Upload `ending_frame0.png`.

6 秒结尾使用 A4 的独立结尾首帧提示词，并将服装改为浅灰色长袖卫衣。上传 `ending_frame0.png`。

```text
严格以上传的独立结尾首帧作为第 0 帧，锁定人物、发型、穿搭、耳机、背景、光线和皮肤质感。这是切换后的新镜头，画面右侧的手已经搭在额头右侧发际线上。
生成第 3 段：6.0 秒、9:16 竖屏、720p、24fps，写实手机前置视频。本段内部一镜到底。

【全片固定人物与穿搭】
同一位约 25 岁的原创成年东亚女性：深棕色及肩凌乱长发，额前碎刘海，浅灰色圆领长袖卫衣，双耳佩戴白色有线耳机，细白线沿脖子两侧向下垂落。保留自然皮肤毛孔、轻微肤色不均和淡淡黑眼圈。场景为同一间室内卧室，背景是浅色墙面和画面左侧的米白色窗帘。画面前方有偏冷的笔记本电脑屏幕光，室内另有约 3200K 的暖色环境光。保持手机前置直出质感、轻微暗部噪点和轻微 720p 压缩。

【节奏】
延续 120 BPM，每拍 0.5 秒，每 4 拍 2 秒。

【时间轴】
0.00–2.00 秒：手保持扶额姿势，双眼直视镜头，瞳孔居中，表情平淡。
2.00–4.00 秒：自然快速眨眼一次，随后继续直视镜头，手不移动。
4.00–6.00 秒：轻微呼气，保持扶额和直视镜头，稳定收尾。

【声音】
只有安静室内微弱底噪。无对白，无背景音乐。
【负面限制】
禁止抬手入画、禁止把手移开、禁止眼神下垂、禁止翻白眼、禁止手指畸形、禁止换脸、禁止改变发型或服装、禁止耳机线消失、禁止背景变化、禁止开口说话、禁止本段内部切镜、禁止美颜磨皮、禁止文字、字幕、水印、Logo。
```

### C7. Join and replace music in post / 后期拼接并替换背景音乐

1. Compare each segment with its corresponding source section using `scripts/compare_clips.py`. For offset sections, pass source timestamps in `--times` and generated local timestamps in `--generated-times`.
   使用 `scripts/compare_clips.py` 对比各段。原片与生成片时间不一致时，`--times` 填原片时间，`--generated-times` 填生成片内的时间。
2. In CapCut, join the segments in order. Remove the duplicated first frame at each continuous join if it causes a visible pause. Match color and framing across cuts.
   在剪映中按顺序拼接。连续衔接处如有重复帧造成停顿，删除后一段重复的首帧，并统一色彩和构图。
3. Calculate the beat interval as `60 / BPM`. At **120 BPM**, one beat is **0.5s** and a four-beat bar is **2s**. Align cuts to beats where practical.
   节拍间隔为 `60 / BPM`。**120 BPM** 时每拍 **0.5 秒**，四拍小节为 **2 秒**。尽量让切镜对齐节拍。
4. Mute the generated audio on silent clips and add **one continuous, properly licensed BGM track** across the whole edit. For talking clips, keep the dialogue and lower the BGM beneath the voice. Add captions and end with short audio fades.
   无台词片段静音生成音频，在整条成片上添加**一条连续且有合法使用权限的背景音乐**。口播片段保留人声并压低背景音乐。最后添加字幕，并为音乐做短淡入淡出。

---

## Archetype Matrix / 类型对照表

Numbers below come from five measured public study/productivity short videos. Candidate cuts were checked on before/after frames. A gesture or a screen-content change can be flagged as a cut, so verify `cut_sheet.jpg`.

下面的数字来自 5 条实测的公开学习/效率类短视频。候选切点已用切点前后帧核对。手势或屏幕内容变化也可能被标成切镜，请核对 `cut_sheet.jpg`。

| Archetype / 类型 | Measured pacing / 实测节奏 | Framing / 构图 | Light / 光线 | Audio / 声音 |
| --- | --- | --- | --- | --- |
| A. Silent extreme close-up hook | 18.6s, 30fps, 1:1. Person 0–3.5s, handheld screen 3.5–17.2s, ending person 17.2–18.6s (1.4s) | Face fills the frame. Hair top near Y5%, eyes near Y40%, mouth near Y78%. Caption band can cover Y60–70% | Bright plain wall, soft daylight | Music bed, no spoken words |
| Presenter + monitor demo | 94.6s, 30fps, 16:9 horizontal. Opening presenter about 7.1s. Candidate shots median 2.9s, range 1.0–8.0s | Tight face, top of head cropped. Eyes near Y12%, mouth near Y50% | Dim warm indoor room | Fast speech, about 280 wpm |
| E. Hand-gesture talking head + cutback | 44.1s, 30fps, 9:16. Opening talk about 14.2s, screen about 25.5s, cutback about 4.4s. One candidate cut at 8.6s was only a gesture | Head top near Y5%, eyes near Y24%, mouth near Y36%. Chest-up, hands in the lower third | Window light from the side, warm room | Speech from the first frame, about 240 wpm |
| Handheld tablet / laptop screen reveal | 43.4s, about 31fps, 9:16. Opening presenter holding a tablet about 6.9s. Later presenter cutback about 3.2s, side angle at the laptop about 5.6s | Head top near Y14%, eyes near Y30%. Tablet crosses the chest around Y52–78% | Soft, even indoor wall light | Speech, about 184 wpm |
| D. Desk POV exam hook | 20.0s, 30fps, 9:16. Person at desk 0–4.0s, then laptop screen to the end. Screen reframes near 5.6s and 6.7s | More headroom: head top near Y33%, eyes near Y42%. Laptop lid fills the bottom from about Y72%. Gaze starts down at the laptop, then lifts toward the lens | Dimmer warm desk room | No speech in the opening person shot. Spoken explanation starts later, over the screen, about 120 wpm |

**What held attention and still looked real / 能留住人且看起来真实的共同点**
- The person shot is short and specific: about 3.5s for a silent close-up, about 4s for a desk POV, about 7s for a presenter or tablet hold, and up to about 14s when the presenter keeps talking and gesturing.
- Product proof is usually a real handheld screen, not a generated UI.
- Talking-head hooks start speaking immediately and use small hand gestures. Silent hooks rely on eye and head micro-actions plus music.
- Framing is either an extreme face crop or a chest-up phone shot. A desk POV leaves headroom and puts the laptop in the foreground.
- Phone texture stays ordinary: side window light, warm room light, or a dim desk. None of the measured person shots used studio polish.

---

## Template D: Desk POV Exam Hook

**English:** Use this when the reference opens on a student at a desk or in a dorm, with a laptop in the foreground, a POV caption added later, and a cut to the screen after about 4 seconds. The opening person often looks down at the laptop, then lifts the eyes toward the camera with a surprised or stressed reaction. Do not assume the person is speaking. In the measured clip, speech started only after the cut to the screen.

**中文：** 原片开头是学生坐在书桌或宿舍，前景有笔记本电脑，POV 字幕后期再加，大约 4 秒后切到屏幕时使用。开头人物常常先低头看电脑，再抬眼看向镜头，表情惊讶或紧张。不要默认人物在说话。实测片段里，人声是切到屏幕之后才出现的。

### D1. First frame / 首帧

Upload a permitted real smartphone photo as a texture reference only. Save as `pov_frame0.png`.

先上传已获授权的真人手机照片，仅作为质感参考。保存为 `pov_frame0.png`。

```text
Use the uploaded real smartphone photo only as a texture reference for camera texture, skin realism, and indoor lighting. Create a different, original adult woman around 22, with long dark hair, a striped crew-neck shirt, sitting at a desk behind an open laptop.

Vertical 9:16 casual smartphone shot from across the desk. Leave headroom: the top of her head is about one third down the frame, eyes near 42% of the height. The laptop lid fills the bottom foreground. She looks down at the laptop screen, mouth closed, slightly tired. Dimmer warm indoor desk light, natural skin texture, mild phone grain, slight compression. No beauty filter, no studio lighting, no text, no subtitles, no watermark.
```

### D2. Muse Video 2: 4-second desk POV / 4 秒书桌 POV

```text
严格以上传图片作为第 0 帧，锁定同一人物、长深色头发、条纹圆领上衣、书桌、前景笔记本电脑、偏暗的暖色室内光和真实手机肤质。
生成 4.0 秒、9:16 竖屏、720p、24fps 的写实手机视频，一镜到底。所有方向以观看者视角为准。

【构图】
保持书桌中景：头顶大约在画面高度 1/3 处，眼睛大约在 42% 高度，笔记本电脑盖占据画面下方前景。不要拉近成大脸特写，也不要出现无关的大幅移动。

【时间轴】
0.00–2.20 秒：低头看笔记本电脑屏幕，嘴唇闭合，表情疲惫。
2.20–3.20 秒：眼睛和脸抬向镜头，眼睛睁大，嘴巴微微张开，做出突然意识到考试临近的惊讶反应。不要说话。
3.20–4.00 秒：保持看向镜头的惊讶表情，轻微手持晃动，稳定收尾。

【声音】
安静室内底噪。本段人物不说话。无配乐。

【负面限制】
禁止开口说话、禁止对口型、禁止翻白眼、禁止露出大片眼白、禁止把中景拉成极近景、禁止手部畸形、禁止换脸、禁止切镜、禁止美颜磨皮、禁止文字、字幕、水印、Logo。
```

**Edit / 剪辑：** Trim to about 4 seconds. Add the POV caption in the editor, around Y22–32%. Cut to real handheld laptop-screen footage. Do not generate the app interface.

剪到约 4 秒。POV 字幕在剪辑软件里加，大约放在 Y22–32%。然后切到真实手持笔记本电脑屏幕画面。不要让模型生成应用界面。

---

## Template E: Hand-Gesture Talking-Head Cutback

**English:** Use this when the presenter talks to the camera with hand gestures, cuts to a screen demo, and later cuts back to the same person. This batch did not contain a walk-and-talk shot, so do not add walking unless the reference actually walks. Generate the opening and the cutback as separate clips. Give the cutback its own first frame, already mid-gesture or already in the ending pose, so frame 0 is not a copy of the opening. Native Muse speech here is English only; for other languages use the [language decision](#talking-head-language-decision).

**中文：** 出镜人口播并做手势，中间切到屏幕演示，后面再切回同一人时使用。这批样本里没有边走边说的镜头，原片没有走路就不要加走路。开头口播和切回镜头分开生成。切回镜头单独做一张已经处于手势中的首帧，避免第 0 帧和开头重复。

### Choose a voice branch before generating / 生成前选择声音分支

| Branch | When to use | Workflow |
| --- | --- | --- |
| **Branch E1 (Recommended — Single Voice Track)** | Default for English; also use for Chinese and other non-English voiceover | Only the opening speaks on camera, or use one external voiceover across the whole video. The middle screen demo and ending cutback share one continuous voiceover track. The ending person is a silent nod, reaction, or forehead-hand shot based on [A4](#a4-separate-ending-first-frame-and-gaze-lock--独立结尾首帧与眼神锁定). |
| **Branch E2 (Both Ends Speak in Muse)** | English only, when the ending person must visibly speak | Reuse the exact same voice/mic/room description in both Muse prompts. Normalize both voice clips to **-16 LUFS**, then add one continuous light BGM bed in CapCut. |

**分支 E1（推荐）：** 只有开头人物出镜说话，或整条视频使用同一条外部旁白。中间屏幕演示和结尾切回共用一条连续旁白，结尾人物闭嘴点头、做出反应或扶额（模板 A4）。整条都用外部旁白时，音色最一致；如果开头保留 Muse 人声，外部旁白要尽量匹配开头音色。

**分支 E2：** 开头和结尾都由 Muse 生成英文对口型。两段提示词原样复制下面的声音锁定描述。生成后分别检查两段，在剪映中把两段人声统一为 -16 LUFS，并铺一条连续的轻背景音乐。如果两段音色仍像不同的人，改用分支 E1。

**Voice lock for Branch E2 / 分支 E2 声音锁定：** Copy verbatim into both prompts, adapting it to the character before the first generation. If you change it, change both prompts identically.

```text
【声音】
清晰的近距离成年女性英语人声，音高中等，语气温和自然，麦克风距离约 30 厘米，声音干燥、音量稳定，只有极轻微的安静室内底噪。无背景音乐，无其他人声，无回声。
```

To normalize an extracted voice track outside the editor, run FFmpeg for each voice clip:

```bash
ffmpeg -i /path/to/opening.mp4 -vn -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a pcm_s16le /path/to/opening_voice.wav
```

### E — Opening first frame / 开头首帧

Save as `talk_gesture_frame0.png`.

A hand on the head, in the hair, or on an earphone cord is allowed in this still. If it is there, give it a natural motion in the video timeline below. / 首帧里手可以放在头上、头发上或耳机线上。如果有，请在下面的视频时间轴中给它写自然动作。

```text
Use the uploaded real smartphone photo only as a texture reference for camera texture, skin realism, and indoor lighting. Create a different, original adult woman around 23, with long dark hair tied back, a black tank top, sitting indoors.

Vertical 9:16 casual smartphone front-camera shot, chest-up. Top of the head near 5% of the height, eyes near 24%, mouth near 36%. Both hands are visible in the lower third, relaxed in front of the chest. She looks straight into the lens, mouth slightly open as if about to speak. Soft window light from one side and warm room light. Natural skin, mild phone grain. No beauty filter, no studio lighting, no text, no subtitles, no watermark.
```

### E — Opening talking clip, about 8 seconds / 开头口播，约 8 秒

The quoted line has 21 words. Use it only if the source is a fast talking hook. Shorten it if lip sync drifts. Run `scripts/check_talking_clip.py` before and after generation. If the whole video uses one external voiceover, or the dialogue is not English, replace this opening with the silent base clip from the [language decision](#talking-head-language-decision).

```text
严格以上传图片作为第 0 帧，锁定同一人物、扎起的长深色头发、黑色背心、室内背景、侧窗光和手机前置肤质。
生成 8.0 秒、9:16 竖屏、720p、24fps 的写实英文口播视频，一镜到底。

【构图】
保持胸部以上近景，双手在画面下三分之一处可见。人物直视镜头。轻微手持微晃，不推拉，不切镜。

【英文台词】
人物只用自然英语说一次下面双引号内的台词：
"If you are one of the students who wants an easier way to study, stay here and watch this short demo."

【时间轴】
0.00–0.30 秒：直视镜头，准备开口。
0.30–7.40 秒：按较快但清楚的口播语速说完上述台词，只说一次。双手在胸前做小幅度、连续的讲解手势，手指数量正常，手不遮住嘴。中间自然眨眼一次。
7.40–8.00 秒：说完后闭嘴，手停在胸前，直视镜头。

【声音】
清晰的近距离成年女性英语人声，音高中等，语气温和自然，麦克风距离约 30 厘米，声音干燥、音量稳定，只有极轻微的安静室内底噪。无背景音乐，无其他人声，无回声。

【负面限制】
禁止口型不同步、禁止重复台词、禁止手遮嘴、禁止多指或手指粘连、禁止手突然冻住不动、禁止走路、禁止换脸、禁止切镜、禁止美颜磨皮、禁止文字、字幕、水印、Logo。
```

**Brand names and raised hands / 品牌名与已抬起的手：** The Template B rules for [multi-word brand names and hands already raised in frame 0](#template-b-english-talking-head-lip-sync-610s) also apply here. Separate a multi-word brand name with commas, add the distinct, slightly slower pronunciation instruction, and give any hand that is already raised in frame 0 a natural motion across the timeline. For Branch E2, check the brand in both clips with `--brand`.

模板 B 中关于多词品牌名和首帧已抬起的手的规则同样适用于模板 E：多词品牌名用逗号隔开并加上逐词清晰、稍慢吐字的说明；首帧已抬起的手要在时间轴中写出自然动作。分支 E2 的两段都用 `--brand` 检查品牌名。

If the source opening talk is longer than 10 seconds, split it with Template C and continue from the previous last frame. The measured opening talk was about 14 seconds, so it needs two segments.

如果原片开头口播超过 10 秒，用模板 C 拆段，并从上一段末帧续接。实测开头口播约 14 秒，需要拆成两段。

### E — Cutback first frame and clip / 切回首帧与视频

Generate a new still from the opening still as identity reference. Change the hand pose and a slight head angle, and keep the eyes on the lens. Save as `cutback_frame0.png`.

以开头首帧作为人物参考，另生成一张切回首帧。改变手势和轻微头部角度，眼睛仍看镜头。保存为 `cutback_frame0.png`。

#### Branch E1 cutback: silent reaction / 分支 E1：无台词结尾

Use [Template A4](#a4-separate-ending-first-frame-and-gaze-lock--独立结尾首帧与眼神锁定), replacing its character and outfit details with this presenter, or use the chest-up alternative below. The hand must already be in position.

使用模板 A4 并替换为当前人物的外貌和服装，或使用下面的胸部以上版本。手从第一帧起就应保持在指定位置。

```text
严格以上传的切回首帧作为第 0 帧。这是屏幕演示之后切回的新镜头，双手已经停在胸前，不要重新把手从画面外抬进来。
锁定同一人物、扎起的长深色头发、黑色背心、室内光线和手机肤质。
生成 4.0 秒、9:16 竖屏、720p、24fps 的写实视频，一镜到底。构图仍是胸部以上，眼睛约在画面高度 24%。

0.00–1.80 秒：直视镜头，轻微点头一次，双手只做很小的自然动作。
1.80–2.10 秒：自然快速眨眼一次，眨完立刻恢复直视镜头。
2.10–4.00 秒：保持直视镜头和轻微微笑，动作逐渐稳定。

全程嘴唇自然闭合，不说话。
声音：只有安静室内微弱底噪，无配乐，无对白。
禁止重复开头第一帧的姿势、禁止手从画外重新抬入、禁止开口说话、禁止对口型、禁止手指畸形、禁止眼神下垂、禁止换脸、禁止切镜、禁止文字、字幕、水印。
```

**Branch E1 edit / 分支 E1 剪辑：** Record or generate one external voiceover track for the screen demo and the cutback together, using the same fixed voice throughout. If needed, use that single external track for the opening too. Mute the generated audio on the screen demo and the silent cutback, and let the voiceover continue across the cut without restarting.

为屏幕演示和结尾切回录制或生成同一条连续旁白，全程使用固定音色；也可以让开头一起使用这条旁白。静音中间屏幕和结尾无台词片段的原始音频，旁白跨镜头连续播放。

#### Branch E2 cutback: both ends speak / 分支 E2：首尾都说话

The cutback line below has 9 words in 4 seconds. / 下面的切回台词为 4 秒、9 个英文单词。

```text
严格以上传的切回首帧作为第 0 帧。这是屏幕演示之后切回的新镜头，手已经停在胸前的讲解位置，不要重新把手从画面外抬进来。
锁定同一人物、扎起的长深色头发、黑色背心、室内光线和手机肤质。
生成 4.0 秒、9:16 竖屏、720p、24fps 的写实英文口播，一镜到底。构图仍是胸部以上，眼睛约在画面高度 24%。

0.00–3.30 秒：直视镜头，继续用自然英语说一次："Save this video, and try it before your exam." 双手做很小的收尾手势，不遮嘴。
3.30–4.00 秒：说完闭嘴，保持直视镜头。

【声音】
清晰的近距离成年女性英语人声，音高中等，语气温和自然，麦克风距离约 30 厘米，声音干燥、音量稳定，只有极轻微的安静室内底噪。无背景音乐，无其他人声，无回声。

禁止重复开头第一帧的姿势、禁止手从画外重新抬入、禁止口型漂移、禁止手指畸形、禁止眼神下垂、禁止换脸、禁止切镜、禁止文字、字幕、水印。
```

**Branch E2 edit / 分支 E2 剪辑：** Check the opening and cutback separately with `scripts/check_talking_clip.py`. Normalize both voice clips to **-16 LUFS** in CapCut or with the FFmpeg command above. If the screen demo also needs narration, use a matching external voice. Lay one continuous light BGM bed under all three parts.

分别检查开头和切回镜头。在剪映中或使用上面的 FFmpeg 命令，将两段人声统一为 **-16 LUFS**。如果中间屏幕需要旁白，使用相近的外部音色。整条视频铺一条连续的轻背景音乐。

**Edit / 剪辑：** Keep the chosen spoken voice. Put the real screen recording between the opening and the cutback. The measured cutback was about 3–5 seconds. For another cutback duration, rewrite the timeline and recheck any dialogue.

保留所选人声。把真实屏幕录制放在开头镜头和切回镜头之间。实测切回镜头大约 3–5 秒。改变切回时长时，重写时间轴并重新检查台词。

---

## AI Tell & Fix Lookup / AI 痕迹与修正对照

| What looks fake / 看起来假的地方 | Prompt or edit fix / 提示词或剪辑修正 |
| --- | --- |
| Framing too wide, shoulders and room visible when the source is a face crop | State the measured face share and eye-line. For an extreme close-up: face fills about 85%, forehead and chin near the edges, no shoulders. For a chest-up talk: eyes near Y24%. For a desk POV: head top near Y33%, laptop in the foreground. Crop in the editor if needed. |
| Eye roll with a large area of sclera | Delete "roll" and upward-look wording. Write a tiny glance of about 5–10 degrees, iris still visible, or keep the eyes on the lens. |
| Gaze drifts downward | Fix the still first so both pupils are centered on the lens. Then repeat "eyes look straight into the lens, not downward" in the video prompt. |
| Eyes reopen fully after a blink | Write: after the blink, the upper eyelids do not fully lift; the eyes stay slightly narrowed. |
| Hands freeze, melt, or grow extra fingers | Keep gestures small and continuous. Require normal finger count. If the ending hand is already in place, say it stays there and does not lift into frame. |
| Raised hand in frame 0 stays frozen for a whole talking clip / 首帧抬起的手在口播中整段定格 | The raised pose is allowed. Write its natural motion: adjust or tuck a strand in `0.00s–1.50s`, then lower it out of frame or move it into a relaxed chest-level gesture. / 抬起的姿势可以保留，但要写出自然动作：`0.00s–1.50s` 理一下或别一下碎发，然后自然放下离开画面，或转为胸前放松的手势。 |
| Multi-word brand name slurred together / 多词品牌名被连读 | Separate the brand words with commas and add "pronounce the words distinctly and slightly slower". Check with `--brand` and highlight the name in captions. / 用逗号隔开品牌名的各个词，并要求逐词清晰、稍慢吐字。用 `--brand` 检查，并在字幕中高亮。 |
| Quiet talking-head audio / 口播音量偏小 | Add "normal conversational volume, not whispered" to the prompt and normalize to -16 LUFS in CapCut. / 在提示词中加入正常对话音量、不要耳语，并在剪映中统一到 -16 LUFS。 |
| Spoken words missing or final word cut off | Run `scripts/check_talking_clip.py` on the generated clip. Remove words or regenerate with the final 0.5 seconds silent. |
| Voice changes between opening and cutback | Use Branch E1. For Branch E2, repeat the identical voice lock, normalize to -16 LUFS, and use one continuous BGM. |
| Lip-sync drift, repeated words, mouth keeps moving | Put the exact line once in straight quotes. Match word count to duration. If it drifts, shorten the line and regenerate only that clip. |
| Studio polish, smooth skin, beauty light | Ask for phone front-camera grain, slight compression, uneven indoor light, natural under-eye shadow. Add 10–15% grain in the editor if still too clean. |
| Opening and ending start on the same frame | Make a separate ending or cutback still, same identity, different pose already in place. |
| Generated app screen looks synthetic | Do not generate the product UI. Insert real handheld screen footage between person shots. |
| Captions or logos baked into the generation | Forbid text in the prompt. Add captions in the editor. |
