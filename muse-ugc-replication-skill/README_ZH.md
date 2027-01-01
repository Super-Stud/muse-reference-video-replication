# Muse 参考视频复刻 Skill

[English](README.md) | **简体中文**

使用 Meta Muse Video 2，将参考短视频复刻为**原创的产品或应用宣传视频**。这个 AI Agent Skill 会测量参考视频，用原创人物还原其构图、节奏和表情，检查生成画面，并指导你在剪映（CapCut）中完成最终剪辑。适用于任何产品或应用。

![Before vs After QA](assets/before-after-qa.jpg)

*两张画面均为 AI 生成。右侧画面参考了真人照片的质感，采用更近的构图和独立的结尾姿势。*

## 功能

- **自动测量：** 获取视频信息、画幅比例标签，结合音量和近似的人声/音乐提示，生成带时间戳的抽帧拼图、带 5% 边缘刻度的 10% 坐标网格、候选切镜、镜头时长，以及切点前后对照图。
- **真实感首帧：** 仅参考真人手机随手拍的质感，生成原创人物，避免精修的 AI 写真感。
- **五套提示词模板：** 无台词微表情钩子、英文口播对口型、多段视频续接、书桌 POV 考试钩子、手势口播切回。
- **针对性画面质检：** 对比相同时刻的画面，只修改不一致的地方。
- **独立结尾：** 单独制作结尾姿势，先在静态图中锁定眼神，再生成视频。
- **剪映合成：** 将生成镜头与真实产品录屏、字幕和音乐组合起来。
- **实测类型笔记：** 根据公开学习/效率类 UGC 记录节奏、构图坐标、光线和语速，并附 AI 痕迹修正对照表。

## 安装

需要 Git、Python 3.9+、Pillow 和 FFmpeg（包含 `ffprobe`）。请安装整个文件夹，以保留脚本和模板。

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

Cursor：
```bash
mkdir -p ~/.cursor/skills && git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication ~/.cursor/skills/muse-reference-video-replication
```

Grok Bot：
```bash
git clone --depth 1 https://github.com/Super-Stud/muse-reference-video-replication muse-reference-video-replication
```
然后让 Grok Bot 将克隆下来的 `muse-reference-video-replication` 文件夹保存为自定义 skill，并包含 `scripts/`、`references/` 和 `assets/` 文件夹。

从 `~/.codex/skills` 读取用户 skill 的旧版 Codex，可将安装目录换成 `~/.codex/skills`。

安装 Python 依赖：
```bash
python3 -m pip install -r ~/.claude/skills/muse-reference-video-replication/requirements.txt
```
请根据使用的 Agent 调整路径。安装 FFmpeg：macOS 使用 `brew install ffmpeg`，Debian/Ubuntu 使用 `sudo apt install ffmpeg`。

## 快速开始

在已安装的 skill 目录中运行以下命令，或使用脚本的绝对路径。

### 1. 分析参考视频

```bash
python3 scripts/analyze_ref.py /path/to/source.mp4 --out-dir /path/to/analysis --fps 2 --first-frame-sec 0.2
```

输出文件：

| 文件 | 内容 |
| --- | --- |
| `first_frame_clean.png` | 开头画面；如果所选画面接近全黑，会自动向后寻找较亮的画面 |
| `first_frame_grid.png` | 带有 10% X/Y 坐标标注、0% 和 100% 边缘标注以及 5% 短刻度的开头画面，仅用于测量 |
| `contact_sheet.jpg` | 带时间戳的抽帧拼图，自动调整布局；最多从整段视频中抽取 48 帧 |
| `cut_sheet.jpg` | 每个候选切点前后各一帧，仅在检测到切点时生成 |
| `audio_16k.wav` | 16 kHz 单声道音频，仅在存在音轨时导出 |
| `report.json` | 编码格式、分辨率、画幅比例、帧率、时长、音量、音频分类、人声/音乐提示、候选切镜和镜头时长 |

音频分类为 `silent`（静音）、`low_ambient`（低音量环境声）或 `active_audio_check_speech_or_bgm`（有明显声音，需确认是人声还是背景音乐）。`audio.content_hint` 会再给出近似标签，例如 `likely_speech`、`likely_speech_or_mixed` 或 `likely_music_or_bass_bed`。它不是转写结果，写台词前仍需试听。候选切点可能来自手势或屏幕内容变化，请核对 `cut_sheet.jpg`。添加 `--skip-scenes` 可跳过切镜检测。

### 2. 生成视频

按照 [`SKILL.md`](SKILL.md) 操作，并从 [`references/templates.md`](references/templates.md) 复制提示词：

- **A：** 无台词微表情 UGC 钩子（4–6 秒），包含独立结尾和眼神锁定。
- **B：** 英文口播对口型（6–10 秒）。
- **C：** 多段续接（超过 10 秒或多个镜头）。
- **D：** 书桌 POV 考试钩子，人物在书桌前约 4 秒，然后接入真实屏幕画面。
- **E：** 手势口播，之后切回同一人。原片没有走路就不要加走路。

先上传干净的首帧图片，再粘贴文字提示词。参考视频仅用于分析，不要将他人的面孔或受版权保护的视频上传到 Muse。

### 3. 对比生成结果

```bash
python3 scripts/compare_clips.py --source /path/to/source.mp4 --generated /path/to/generated.mp4 --times 0.5,1.2,2.5,3.2 --out /path/to/compare.jpg
```

上排是原片，下排是生成视频。对比结尾或后续片段时，如果两者时间点不同，可以使用：

```bash
python3 scripts/compare_clips.py --source /path/to/source.mp4 --generated /path/to/ending.mp4 --times 17.3,17.8,18.3 --generated-times 0.3,0.8,1.3 --out /path/to/compare_ending.jpg
```

最后在剪映中裁剪镜头，加入真实产品画面、字幕和音乐。

## 仓库结构

```text
muse-reference-video-replication/
├── SKILL.md                  # 完整的 Agent 工作流
├── README.md                 # 英文说明
├── README_ZH.md              # 中文说明
├── LICENSE                   # MIT 许可证
├── requirements.txt          # Python 依赖
├── scripts/
│   ├── analyze_ref.py        # 测量并拆解参考视频
│   └── compare_clips.py      # 对比原片与生成视频的画面
├── references/
│   └── templates.md          # 五套提示词、类型对照表和 AI 痕迹修正表
└── assets/
    └── before-after-qa.jpg   # AI 生成画面的前后对比示例
```

## 许可证

本项目基于 [MIT License](LICENSE) 发布。使用照片、视频和音乐前，请自行确认拥有所需的权利与授权。
