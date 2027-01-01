# Muse Reference Video Replication Skill

An AI Agent Skill (`SKILL.md`) for replicating reference short-form UGC reaction and product promo videos into original clips using **Meta Muse Video 2** + `ffmpeg` + CapCut.

## What This Skill Covers

1. **Engineering Measurement (`ffmpeg` / `ffprobe`)** — Measure exact duration, FPS, audio type (speech vs. BGM-only vs. silence), cut timestamps, and 10% grid coordinates instead of guessing prompts.
2. **Real-Photo Texture Reference for Frame 0** — Upload a real casual smartphone photo as a skin/lighting/camera-grain reference to eliminate the "AI beauty portrait" look while generating an original person.
3. **Micro-Expression Muse Video 2 Prompts** — Continuous second-by-second timelines, constant anchors, explicit audio layers, and guardrails against common AI tells (over-exaggerated eye rolls, wide framing, studio lighting).
4. **Frame-by-Frame QA Loop** — Side-by-side frame comparison against the source video with targeted prompt patches.
5. **Separate Ending First Frame & Gaze Lock** — Avoid reusing the opening frame for ending cutbacks; lock gaze direction in the still before animating.
6. **CapCut Assembly** — Combine trimmed AI reaction hooks with real handheld product screen recordings, caption bars, and BGM.

## Installation

Copy `SKILL.md` into your agent's skills directory:

- **Claude Code**: `~/.claude/skills/muse-reference-video-replication/SKILL.md`
- **Codex**: `~/.codex/skills/muse-reference-video-replication/SKILL.md`
- **Gemini CLI**: `~/.gemini/skills/muse-reference-video-replication/SKILL.md`
- **Grok Bot / Cursor**: Add as a custom skill via `SKILL.md`.

## License

MIT
