# Professional Ad Production (`صناعة إعلانات احترافية`)

> **⚠️ Notice / تنبيه مهم:** This skill is specifically built and optimized for **Google Antigravity** (uses Antigravity's built-in skill conventions, workflow gates, `credentials` flow, and installed media/design skills). While its scripts can be adapted elsewhere, it is **intended for Antigravity**.
>
> **تنبيه:** هذه المهارة **مخصَّصة ومُصمَّمة خصيصاً لمنصّة Google Antigravity** وتعتمد على نظام المهارات وبوابات المراجعة والأدوات المرتبطة بها داخل Antigravity.

An open, reusable AI Agent Skill for producing agency-grade **social media & product-launch video ads** (`9:16`, `16:9`, `1:1`, `4:5`) using **HyperFrames**, **GSAP**, **FFmpeg**, **Whisper**, and **voice-locked Arabic/RTL & bilingual motion graphics**.

مهارة قابلة لإعادة الاستخدام لإنتاج **إعلانات فيديو احترافية** لمنصات التواصل والتطبيقات، مع **بوابة استلام إلزامية أولاً** (الصور، المراجع، طلب الإعلان، اللوغو، لقطات التطبيق، المدة، والجمهور المستهدف)، ثم **تجهيز كامل بدون رندر مباشر ← مراجعة وتدقيق شامل ← مسودة MP4 ← نسخة نهائية عالية الجودة**.

---

## ✨ Key Features / أبرز المزايا

- **Two Video Design Tracks (`تقسيم تصميم الفيديوهات`):**
  1. **تصميم إعلانات (Ad Design):** Brand/app/product commercials (`9:16`, `16:9`, `1:1`, `4:5`, `15–40s`) with style frames, real brand capture, 3D UI cards, maps, `120 BPM` beat sync, and full 3-phase QA.
  2. **فيديوهات ريلز (Reels Videos):** Vertical `<45s` creator/talking-head reels (`clip.mp4`) routed cleanly to `reel-from-clip` (cut pauses/fillers/bad takes, 0–3s hook, word-by-word captions, simple key-point motion graphics, Plan → Preview → `reel.mp4` HQ).
- **Mandatory Phase 0 Intake Gate:** Collects brief, goal/CTA, target audience, dialect/language, duration, logo, real app/product screenshots, visual references, and audio/cost preferences **before** designing a single frame.
- **3-Phase Quality System:**
  1. **Style Frames → OK:** Script + 3 distinct visual frames before full build.
  2. **Phase 1 (Prepare — No Direct Render):** Real brand capture, local OFL fonts, accurate Natural Earth GeoJSON maps, studio-polished VO + Whisper `--lang ar` word timestamps, RMS-ducked `-14 LUFS` audio mix, and HyperFrames + GSAP timeline.
  3. **Phase 2 (Deep Audit — Fix Everything First):** `hyperframes lint`, `hyperframes check`, scene snapshots, visual inspection, Arabic spelling/grammar/dialect proofreading, WCAG AA contrast check, safe-zone verification, and `credits.txt`.
  4. **Phase 3 (Launch):** Draft MP4 (`CRF 23`) verified via `ffprobe` + `ebur128` + frame strip → User OK → Final HQ MP4 (`--quality high`).
- **Smart Incomplete-Prompt Resolver & Blueprint (`references/smart-workflow-blueprint.md`):** Even if a brief is short/incomplete, infers safe technical defaults, asks only blocking brand/offer/asset questions in one short batch, probes video/TTS APIs once fast (`<5s` raw HTTP) to avoid hanging retry loops, routes raw clips to `reel-from-clip`, and pivots cleanly to a **`$0` 2.5D Multi-Frame HyperFrames backbone** whenever paid video quotas are unavailable.
- **Token-Lean Execution:** Fresh chat per ad, `FreeLLMAPI` offloading for hooks/copy QA, **1 consolidated contact sheet** per audit round (re-snapshot only edited frames), and compact Python JSON summaries.
- **Strict Cost & Privacy Rules:** Asks before using ANY paid API, **never uses Kokoro**, and **never stores or asks for secrets in chat**.
- **Arabic / RTL Kinetic Typography:** Borderless flowing text (no background boxes/borders unless contrast strictly requires a soft scrim), interactive whole-word motion (scale pop/settle, spoken-word accent color shifts, animated underlines, mask reveals), `letter-spacing: 0`, unbroken Arabic logos, selective tashkeel for TTS vs clean display text, and `--accent-dark` / deeper CTA gradients for WCAG AA contrast.

---

## 📁 Repository Structure

```text
professional-ad-production/
├── SKILL.md                             # Main agent instructions & workflow gates
├── README.md                            # Bilingual documentation (EN / AR)
├── assets/
│   └── intake-template.md               # Phase 0 mandatory user intake form (AR + EN)
├── references/
│   ├── smart-workflow-blueprint.md      # Decision flowchart, incomplete-prompt resolver & token-lean guide
│   ├── khamat-library-and-sfx.md        # Google Drive 'خامات' IDs (folders 01–09) & auto_sfx_mixer guide
│   ├── editing-rules/                   # AI-executable JSON rules (00..05): SFX, cuts, shapes, pacing
│   ├── arabic-motion-rules.md           # RTL, fonts, tashkeel, contrast & Whisper ar rules
│   ├── phase2-audit-checklist.md        # Complete Phase 2 technical/visual/linguistic checklist
│   └── audio-and-cost-policy.md         # Voiceover priority, EQ/ducking, probes & paid-API policy
└── scripts/
    ├── ad_studio_cli.py                 # Reusable multi-command CLI toolkit (no hardcoded secrets)
    ├── auto_sfx_mixer.py                # Peak-aligned SFX mixer + ducking + 2-pass -14 LUFS masterer
    ├── sfx_peak_align.py                # 50ms RMS waveform peak-offset & tail-trim analyzer
    └── freellm_helper.py                # Optional FreeLLMAPI /v1 helper (hooks, copy QA, images)
```

---

## 🚀 Installation

### Google Antigravity (Recommended / Primary)
```bash
git clone https://github.com/abdulmalikezaldeen388-jpg/professional-ad-production.git \
  ~/.gemini/config/skills/professional-ad-production
```

### Project-local (Antigravity / Other Agents)
```bash
git clone https://github.com/abdulmalikezaldeen388-jpg/professional-ad-production.git \
  .agents/skills/professional-ad-production
```

### Claude Code (Optional Adaptation)
```bash
git clone https://github.com/abdulmalikezaldeen388-jpg/professional-ad-production.git \
  ~/.claude/skills/professional-ad-production
```

### Requirements
- `node` + `hyperframes` (`npx hyperframes doctor`)
- `ffmpeg` & `ffprobe`
- `python3 >= 3.10` (`numpy` for `mix-audio`, or run via `uv run scripts/ad_studio_cli.py`)
- `faster-whisper` (`--model small --language ar`)
- Optional: `edge-tts` (free) or `GEMINI_API_KEY` env var (only when user approves Gemini 3.8 Flash TTS)

---

## 🛠 CLI Toolkit (`scripts/ad_studio_cli.py`)

```bash
# 1. Scaffold a new ad project + intake.json + credits.txt
python3 scripts/ad_studio_cli.py init-project \
  --dir ./my-ad/project --brand "MyBrand" --duration 25 --aspect 9:16

# 2. (Optional, user-approved) Synthesize voiceover via Gemini 3.8 Flash TTS
export GEMINI_API_KEY="..."   # Never commit or paste in chat
python3 scripts/ad_studio_cli.py gemini-tts \
  --text-file ./vo_script.txt --voice Charon \
  --style "warm, energetic, confident commercial voiceover" \
  --audio-out ./assets/voice_raw.wav --output ./transcript/tts_meta.json

# 3. Trim silences + gentle broadcast vocal EQ/compression
python3 scripts/ad_studio_cli.py polish-voice \
  --input ./assets/voice_raw.wav --audio-out ./assets/voice_clean.wav \
  --atempo 1.05 --output ./transcript/polish_meta.json

# 4. Generate accurate Natural Earth 1:50m country SVG map + city pins
python3 scripts/ad_studio_cli.py country-map \
  --country Libya --cities ./cities.json --output ./assets/country_map.json

# 5. Mix voice + RMS-ducked music + SFX cues to -14 LUFS 48kHz stereo
python3 scripts/ad_studio_cli.py mix-audio \
  --voice ./assets/voice_clean.wav --music ./assets/music/bg.mp3 \
  --sfx-cues ./sfx_cues.json --duration 25.0 \
  --wav-out ./assets/audio_mix.wav --mp3-out ./assets/audio_mix.mp3 \
  --output ./transcript/mix_meta.json

# 6. Verify encoded MP4 (ffprobe + ebur128 + 12-frame strip + outro thumb)
python3 scripts/ad_studio_cli.py verify-mp4 \
  --mp4 ./renders/ad_final.mp4 --out-dir ./renders/verify \
  --output ./renders/verify/report.json

# 7. Auto peak-aligned SFX mixer (Sound-Job Gate + 50ms RMS peak alignment + -14 LUFS / -1.0 dBTP)
python3 scripts/auto_sfx_mixer.py \
  --cues ./sfx_cues.json --duration 25.0 --mode ads \
  --voice ./assets/voice_clean.wav --music ./assets/music/bg.mp3 \
  --sfx-dir ./assets/sfx --out-wav ./assets/audio_mix.wav \
  --out-mp3 ./assets/audio_mix.mp3 --report ./transcript/mix_report.json

# 8. Inspect any SFX file's true peak offset & tail trim point
python3 scripts/sfx_peak_align.py ./assets/sfx/whoosh_gold.mp3 ./assets/sfx/riser.mp3
```

---

## 🔒 Security Note
This repository contains **zero** API keys, credentials, private client screenshots, or rendered media. All API keys must be supplied solely through environment variables at runtime.

## License
MIT
