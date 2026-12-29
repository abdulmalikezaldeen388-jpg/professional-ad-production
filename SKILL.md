---
name: professional-ad-production
description: >-
  End-to-end professional social media and product-launch video ad production
  workflow using HyperFrames, GSAP, Whisper, FFmpeg, and voice-synced motion
  graphics (especially Arabic/RTL and bilingual ads). ALWAYS starts with a
  mandatory Phase 0 intake gate collecting brief, target audience, duration,
  logo, app/product screenshots, and visual references before designing or
  building, then enforces Style Frames -> Phase 1 Build (no direct render) ->
  Phase 2 Deep Technical/Visual/Linguistic/Audio Audit -> Phase 3 Draft MP4 ->
  Final High-Quality Render. Use when asked to create a commercial, app ad,
  product promo, reel, or motion-graphics advertisement.
file_names:
  - assets/intake-template.md
  - references/arabic-motion-rules.md
  - references/phase2-audit-checklist.md
  - references/audio-and-cost-policy.md
  - references/smart-workflow-blueprint.md
  - references/khamat-library-and-sfx.md
  - references/editing-rules/00_AI_INDEX.json
  - references/editing-rules/01_sound_decision_rules.json
  - references/editing-rules/02_transition_and_cut_grammar.json
  - references/editing-rules/03_visual_shape_color_template_router.json
  - references/editing-rules/04_pacing_hook_retention_rules.json
  - references/editing-rules/05_AI_EDITING_PLAYBOOK.md
  - scripts/ad_studio_cli.py
  - scripts/auto_sfx_mixer.py
  - scripts/sfx_peak_align.py
  - scripts/freellm_helper.py
---

# Professional Ad Production (`صناعة إعلانات احترافية`)

> [!NOTE]
> **Built for Google Antigravity / مخصَّصة لـ Antigravity:** This skill is specifically tailored for **Google Antigravity**'s skills ecosystem, multi-step workflow gates, secure credential cards, and companion skills.

## Overview

A senior motion-designer and art-director workflow for building agency-grade social media and app-launch video ads (`9:16`, `16:9`, `1:1`, or `4:5`) with real captured brand assets, voice-locked choreography, accurate Natural Earth cartography, broadcast `-14 LUFS` audio, and a strict multi-gate QA process.

**Core Philosophy:** Collect essentials upfront (**Phase 0** — inferring safe defaults if a prompt is brief), probe APIs once fast, prepare completely without rushing to render (**Phase 1**), deeply audit technical, visual, linguistic, and audio details (**Phase 2**), then launch **Draft → Approval → Final High-Quality MP4** (**Phase 3**).

> **Two Video Design Tracks (`تقسيم تصميم الفيديو`):**
> - **Track 1 — تصميم إعلانات (Ad Design):** Product, app, and brand commercials (`9:16` / `16:9` / `1:1` / `4:5`, `15–40s`) → run this full gated workflow (`Phase 0 → Style Frames → Phase 1 → Phase 2 Audit → Phase 3 Draft/HQ MP4`).
> - **Track 2 — فيديوهات ريلز (Reels Videos):** Short-form vertical creator/tip/story reels under `45s` (`clip.mp4` or short script) → route to the sibling **`reel-from-clip`** workflow (`FFmpeg pause/filler cuts + Whisper ar re-transcription → Plan OK → 0–3s hook + word-by-word captions + simple motion graphics → Preview OK → reel.mp4 HQ`).
> - Read `references/smart-workflow-blueprint.md` for the full side-by-side comparison, decision flowchart, incomplete-prompt resolver, "why every rule works" lessons, and token-lean starter prompts. If the user's request is ambiguous between Ad and Reel, ask that single question first.

## Dependencies

Reuse these installed skills rather than reimplementing their capabilities:
- `hyperframes`, `hyperframes-cli`, `hyperframes-registry` — composition contract, templates (`ui-3d-reveal`, `app-showcase`, `flash-through-white`, `logo-outro`), `lint`, `check`, `snapshot`, and `render`.
- `media-use` — royalty-free music and SFX sourcing/mixing guidance.
- `ffmpeg` — media conversion, silence trimming, loudness normalization, frame extraction.
- `gemini-api-cli` — optional Gemini 3.8 Flash TTS reference when user approves Gemini TTS.
- `credentials` — safe API key verification and prompting (never ask users to paste keys in chat).
- `frontend-design` — typography hierarchy, spacing, color harmony, and distinctive editorial art direction.

## Mandatory Gated Workflow

> [!IMPORTANT]
> **Hard Rules:**
> 1. **ALWAYS speak in the user's language** (Arabic if the user writes in Arabic).
> 2. **NEVER skip Phase 0 Intake** — for incomplete prompts, use the **Smart Prompt-Gap Resolver** (`references/smart-workflow-blueprint.md`): infer safe technical defaults (`9:16`, `Cairo`/`IBM Plex Sans Arabic`, `-14 LUFS`, `$0` 2.5D fallback) and ask ONLY genuinely blocking brand/offer/asset items in **one short batch**.
> 3. **ASK before using ANY paid API** (Gemini Omni/TTS, ElevenLabs, Kling credits, stock purchases). **NEVER use Kokoro.**
> 4. **SINGLE-SHOT CAPABILITY PROBE (`<5s`):** Before writing full external AI video/TTS batch pipelines, run one fast raw-HTTP check on quota/auth (avoid SDK retry loops hanging 600s on `HTTP 429 limit: 0`; verify `HF_TOKEN` starts with `hf_` and passes `whoami-v2`; check Kling credits). If unavailable, disclose transparently and pivot straight to the `$0` **2.5D Multi-Frame HyperFrames backbone**.
> 5. **TOKEN-LEAN EXECUTION:** Recommend a fresh chat per ad; offload hook brainstorming & secondary Arabic copy QA to `FreeLLMAPI` when running; inspect **1 consolidated contact sheet** per audit round (re-snapshot ONLY changed scenes on fixes); summarize check JSONs via Python rather than dumping raw logs.
> 6. **NEVER invent prices, offers, or features** unless the user explicitly approves demo UI/placeholder data (and disclose it in the audit report + `credits.txt`).
> 7. **NEVER jump directly to final render** — always pass Phase 1 → Phase 2 Audit → Draft MP4 → User OK → Final `--quality high`.

### Phase 0: Mandatory User Intake (Smart Gap Resolver)

Read `assets/intake-template.md` and `references/smart-workflow-blueprint.md` §2. Ask the user upfront in **one concise batch** for any missing blocking item before writing a script, choosing a style, or generating assets:

1. **Ad Request & Goal:** Product/app/service, core message, CTA, website URL, and any exact lines to keep verbatim.
2. **Target Audience, Dialect & Mood:** Age/location/interests, language or dialect (e.g. Libyan, Gulf, Egyptian, MSA, English), mood/energy.
3. **Duration & Aspect Ratio:** Length in seconds, target format (`1080×1920` `9:16`, `16:9`, `1:1`, `4:5`), and whether `+2–3s` flex is allowed for natural voiceover pacing.
4. **Logo & Brand Identity:** Logo asset (`PNG`/`SVG`), hex colors (or permission to capture from live site), preferred fonts.
5. **App / Product Screenshots & Real Photos:** Clean mobile screenshots (no browser bar), real product/hero photography, and whether demo cart/checkout data is allowed if unavailable.
6. **Visual References:** Screenshots, videos, or URLs representing desired quality (match craft, never copy).
7. **Audio / Voiceover Choice:** Existing `assets/voice.mp3`, free `Edge TTS`, or user-approved paid `Gemini 3.8 Flash TTS` / `ElevenLabs`.

**Wait for the user's inputs before moving forward.** Once provided, scaffold the workspace:

```bash
python3 scripts/ad_studio_cli.py init-project \
  --dir ./my-ad/project --brand "BrandName" --duration 25 --aspect 9:16 \
  --output ./my-ad/init.json
```

### Step 1: Brand Capture, Script & 3 Style Frames (Wait for OK)

1. Verify environment (`hyperframes doctor`, Node, FFmpeg, Whisper). Install missing HyperFrames registry blocks with `hyperframes add <template> --dir <project>`.
2. If a live website URL was supplied, capture official brand tokens (`colors`, `fonts`) and **clean mobile screenshots without browser bars** plus real high-res product photos. Never keep off-brand stock photos with random text, watermarks, or logos.
3. Write the **voiceover script** with a strong hook in the first 2 seconds (keep user's exact lines verbatim). For Arabic scripts, review `references/arabic-motion-rules.md`.
4. Render **3 distinct style frames** (e.g. opening hook, feature showcase, closing logo-outro) and **wait for explicit user OK** before building the full project.

### Phase 1: Complete Preparation (NO Direct Video Render!)

1. **Audio First:** Follow `references/audio-and-cost-policy.md`.
   - Use `assets/voice.mp3` if provided.
   - If user approves Gemini TTS and `GEMINI_API_KEY` is securely set in the environment:
     ```bash
     python3 scripts/ad_studio_cli.py gemini-tts \
       --text-file ./my-ad/vo_script.txt --voice Charon \
       --style "warm, energetic, confident commercial voiceover, crisp articulation" \
       --audio-out ./my-ad/project/assets/voice_raw.wav \
       --output ./my-ad/transcript/tts_meta.json
     ```
   - Otherwise fall back to free `Edge TTS` (`ar-LY-OmarNeural`, `ar-SA-HamedNeural`, etc.). Never use Kokoro.
2. **Polish & Time with Whisper:**
   ```bash
   python3 scripts/ad_studio_cli.py polish-voice \
     --input ./my-ad/project/assets/voice_raw.wav \
     --audio-out ./my-ad/project/assets/voice_clean.wav \
     --output ./my-ad/transcript/polish_meta.json
   whisper-transcribe ./my-ad/project/assets/voice_clean.wav \
     --model small --lang ar --out-dir ./my-ad/transcript
   ```
   *(Never use `.en` Whisper models for non-English audio.)*
3. **Accurate Maps (if geographic coverage is shown):** Never hand-draw borders.
   ```bash
   python3 scripts/ad_studio_cli.py country-map \
     --country Libya --cities ./my-ad/cities.json \
     --output ./my-ad/project/assets/country_map.json
   ```
4. **Broadcast Audio Mix (`-14 LUFS`, `-1.0 dBTP`, peak-aligned SFX + RMS-ducked music):**
   - Prefer `scripts/auto_sfx_mixer.py` (reads semantic `job` cues from `references/editing-rules/01_sound_decision_rules.json`, runs the Sound-Job Gate, aligns SFX waveform **peaks** via `50ms RMS` instead of file starts, aligns risers' climb end to the reveal, trims dead tails, ducks music `-15.5 dB` ads / `-17.5 dB` reels, and runs 2-pass `loudnorm` with mono check):
     ```bash
     python3 scripts/auto_sfx_mixer.py \
       --cues ./my-ad/sfx_cues.json --duration 25.0 --mode ads \
       --voice ./my-ad/project/assets/voice_clean.wav \
       --music ./my-ad/project/assets/music/bg.mp3 \
       --sfx-dir ./my-ad/project/assets/sfx \
       --out-wav ./my-ad/project/assets/audio_mix.wav \
       --out-mp3 ./my-ad/project/assets/audio_mix.mp3 \
       --report ./my-ad/transcript/mix_meta.json
     ```
   - Alternatively use `scripts/ad_studio_cli.py mix-audio` when explicit per-cue timestamps are already peak-aligned.
5. **Build HyperFrames Composition (`index.html`):**
   - **Reuse `خامات` & AI Editing Rules first:** Consult `references/khamat-library-and-sfx.md` and `references/editing-rules/` (`00_AI_INDEX.json`, `02_transition_and_cut_grammar.json` for Murch Rule of Six & cut matrix, `03_visual_shape_color_template_router.json` for shape psychology/font pairings/loops, `04_pacing_hook_retention_rules.json` for 0–3s hooks & BPM cut cadence).
   - **Measure first, never guess coordinates:** Overlay a quick `100–200px` coordinate grid + safe-zone lines (`14%` top / `35%` bottom when required / `6%` sides) on hero/exploded keyframes before placing SVG leader lines, 3D UI cards, or headlines so faces, LEDs, and caps stay unobstructed.
   - **2.5D Multi-Frame Fallback (`$0`):** When AI video APIs are unavailable/capped, pair pixel-aligned keyframes with GSAP `clip-path` wave wipes (e.g. `real → 2D → real`), continuous vortex zoom/rotation, deterministic seeded particles (no `Math.random()`), and magnetic scale-snaps. Always feather scrims (`0 → max → 0`) and masked edges so zero hard seams appear.
   - **Voice-locked & Arabic-safe:** Lock every transition, card pop, tap ripple, and map ping to Whisper's exact word timestamps. Apply every rule in `references/arabic-motion-rules.md` — **borderless flowing text** (soft scrims/shadows only for contrast), **interactive kinetic whole-word motion**, `letter-spacing: 0`, unbroken vector Arabic logos (never trust AI-generated Arabic text inside images!), **no duplicate bottom captions** on scenes whose hero kinetic type already displays the VO verbatim, and `--accent-dark` / deeper CTA gradients for WCAG AA.
   - Document all actual assets/licenses and any API disclosures honestly in `assets/credits.txt`. **Do NOT render video yet.**

### Phase 2: Deep Audit & Review (Wait for OK Before Render!)

Follow every item in `references/phase2-audit-checklist.md`:
1. Run `hyperframes lint` (`0 error(s)`) and `hyperframes check` (`Runtime 0`, `Layout 0`, `Motion 0`, `Contrast 100% WCAG AA`, `Audio 0`).
2. Capture `hyperframes snapshot --at ...` covering **every scene and transition**. Visually inspect contact sheets AND full-res frames for Arabic ligatures, overlaps, map label spacing, active app nav tabs, lighting, safe margins, and off-brand artifacts.
3. Audit **every on-screen word** (spelling, hamza, `ة`/`ه`, dialect accuracy, arithmetic totals, URLs) and compare **Whisper `--lang ar`** output against the script word-for-word.
4. Fix all defects, re-snapshot, re-check, and verify zero secrets exist in the project directory.
5. Present the **Phase 2 Audit Report** (with screenshots + honest disclosures of TTS engine/Whisper notes, any user-approved demo UI, and non-blocking warnings) and **wait for user OK**.

### Phase 3: Launch (Draft → OK → Final High-Quality)

1. **Render Draft MP4 (`CRF 23`):**
   ```bash
   HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes render <project> \
     -o renders/ad_draft.mp4 --fps 30 --crf 23 --no-browser-gpu
   ```
2. **Verify Actual Encoded MP4:**
   ```bash
   python3 scripts/ad_studio_cli.py verify-mp4 \
     --mp4 renders/ad_draft.mp4 --out-dir renders/verify_draft \
     --output renders/verify_draft/report.json
   ```
   Inspect `strip.jpg` and `thumb.png` visually and confirm `I: -14 LUFS (±0.5)` and `Peak <= -1.0 dBFS`.
3. Deliver draft (e.g. via Google Drive if connected) plus standalone `audio_mix.mp3` preview if helpful, and **wait for user OK**.
4. **Render Final HQ MP4 (`--quality high`):**
   ```bash
   HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes render <project> \
     -o renders/ad_final.mp4 --fps 30 --quality high --no-browser-gpu
   ```
   Re-run `verify-mp4` on the final encoded MP4, inspect `strip.jpg`/`thumb.png`, upload alongside `credits.txt`, and deliver Watch + Download links.

## Utility Scripts Reference

| Subcommand | Purpose | Key Flags |
| --- | --- | --- |
| `init-project` | Scaffold folders, `intake.json`, `credits.txt` | `--dir`, `--brand`, `--duration`, `--aspect` |
| `gemini-tts` | Rate-limited Gemini 3.8 Flash TTS call | `--text`/`--text-file`, `--voice`, `--style`, `--audio-out`, `--output` |
| `polish-voice` | Silence trim + studio EQ/compression | `--input`, `--audio-out`, `--atempo`, `--output` |
| `mix-audio` | RMS-ducked music + SFX cues → `-14 LUFS` | `--voice`, `--music`, `--sfx-cues`, `--duration`, `--wav-out`, `--output` |
| `country-map` | Natural Earth 1:50m GeoJSON → SVG paths | `--country`, `--cities`, `--width`, `--height`, `--output` |
| `verify-mp4` | `ffprobe` + `ebur128` + 12-frame strip + thumb | `--mp4`, `--out-dir`, `--output` |
| `auto_sfx_mixer.py` | Sound-Job Gate + 50ms RMS peak-aligned SFX + ducking + 2-pass `-14 LUFS` / `-1.0 dBTP` | `--cues`, `--duration`, `--mode`, `--voice`, `--music`, `--sfx-dir`, `--out-wav`, `--out-mp3`, `--report` |
| `sfx_peak_align.py` | Measure 50ms RMS peak offset & 10% tail trim point for any SFX file | `<audio_file ...>` |
| `freellm_helper.py` | Optional FreeLLMAPI `/v1` router (`models`, `chat`, `image`) | `--env-file`, `--model`, `--max-tokens`, `--size`, `--image-out`, `--output` |

> **FreeLLMAPI Sidecar Tip:** Use `scripts/freellm_helper.py` (pointing to a local `http://127.0.0.1:3001` FreeLLMAPI container) for zero-cost hook drafts, secondary proofreading, and concept background images (`--max-tokens 900+` for reasoning models like `kilo-auto`). Keep `Gemini 3.8 Flash TTS` or `Edge TTS` for Arabic voiceover — never rely on unverified keyless `/v1/audio/speech` for Arabic narration.

## Rate Limiting & Error Handling

- `scripts/ad_studio_cli.py` enforces a monotonic-clock `1 req/s` rate limit with exponential backoff retries on HTTP `429` (`RateLimitError`) and `5xx` errors, and prints actionable HTTP response bodies on `4xx` errors.
- If any asset download fails, inform the user immediately — never silently insert placeholders.
- If a Gemini TTS call returns auth/quota errors, stop and inform the user rather than retrying paid endpoints or silently switching to Kokoro.

## Common Mistakes

1. **Jumping into design before intake:** Always complete Phase 0 (photos, references, brief, logo, app screens, duration, audience) first.
2. **Breaking Arabic glyphs:** Never animate individual Arabic letters or apply non-zero `letter-spacing`. Keep brand wordmarks as one unbroken element.
3. **Hand-drawing maps or using off-brand stock:** Always use Natural Earth GeoJSON for country borders and real captured brand screens/products for app ads.
4. **Hidden DOM overlaps in multi-screen phone mockups:** Slide out and hide (`opacity: 0`) inactive screens so `hyperframes check` reports `0` layout overlap errors.
5. **Unchecked TTS pronunciation or loudness:** Always run Whisper (`--lang ar`) on the final VO and `verify-mp4` on the actual encoded MP4 (`-14 LUFS`, peak `<= -1.0 dBFS`).
6. **Boxed or static text:** Never trap headlines/captions inside unnecessary background boxes/borders or leave text static — keep it flowing borderless (scrim/shadow only for contrast) with expressive whole-word scale, color-highlight, and lift motion.
