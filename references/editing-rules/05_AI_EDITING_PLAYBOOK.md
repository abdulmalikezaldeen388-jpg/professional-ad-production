# AI Video Editing Execution Playbook (Compact Machine Spec)

**READ THIS FIRST.** Pair with `00_AI_INDEX.json` and rules `01..04`. Do NOT skip gates.

## 0. Classify Request -> Pick Track
- **Product/App/Commercial Ad (no talking-head raw clip)** -> `TRACK_1` (`professional-ad-production`). Collect intake (goal, audience, duration, logo, screenshots, refs, dialect/mood) if missing.
- **Raw Speaker Footage -> Short Vertical Reel (<45s)** -> `TRACK_2` (`reel-from-clip`). Trim pauses `>0.35s`, fillers, bad takes FIRST.

## 1. Execution Pipeline (Deterministic Order)
1. **VOICE FIRST**: Generate/load VO (`Gemini TTS` or user `assets/voice.mp3`; NEVER `Kokoro`). Probe any paid/free video API with 1 raw `<5s` HTTP check before looping.
2. **TRANSCRIBE**: `whisper-transcribe --model small --lang ar` (NEVER `.en` model). Time EVERY scene boundary to actual word timestamps.
3. **CUT & STRUCTURE** (`02_transition_and_cut_grammar.json`, `04_pacing_hook_retention_rules.json`):
   - Evaluate cuts using **Murch Rule of Six**: Emotion(51) > Story(23) > Rhythm(10) > EyeTrace(7) > 2D(5) > 3D(4).
   - Start at **frame 0 with motion + muted-readable hook** (0–3s). NO logo fade-in at 0s.
   - Default to **`hard_cut`** (80%+). Use `j_cut` to pull forward, `l_cut` for B-roll over voice, `match_cut` mid-motion, `flash_through_white` max 2–3×/30s, `fade_to_black` **END ONLY**.
   - Alternate fast beats (`0.8–1.5s`) with calm proof holds (`2.5–3.5s`).
4. **ASSET & TEMPLATE ROUTING** (`03_visual_shape_color_template_router.json`):
   - Reuse existing `خامات` assets BEFORE inventing from scratch:
     - `02_خلفيات_متحركة_فيديو/` (6 seamless MP4 loops + 11 Mixkit HD clips)
     - `05_قوالب_وتصميمات_وحركات/` (`hyperframes_26_blocks.zip`, `ai_video_*`, `قوالب_مونتاج_Mixkit_10_AE_PR_DR_FCP.zip`)
     - `06_خطوط_وأيقونات/` (27 Arabic OFL fonts, 92 Lucide SVGs)
     - `09_أصول_وكود_المشاريع_السابقة/` (`libya_map.json`, proven `build_*.py` audio/HTML generators)
   - Match **shape language** to brand: circle=warm/loop, square=trust/SaaS, triangle=energy/urgency, organic=nature/purity.
   - Enforce: max 2 fonts, max 3 colors, `dir="rtl"`, `letter-spacing: 0`, whole-word interactive typography (NO boxes unless contrast `<4.5:1`), unbroken Arabic logo, safe zones (`top>=210, bottom>=340, right>=140` on `1080×1920`).
5. **SOUND PASS** (`01_sound_decision_rules.json`):
   - Run **Sound-Job Gate**: movement→whoosh, anticipation→riser, arrival→impact, UI→click/pop, success→ding, mood→bed, dialogue cut→**SILENCE**.
   - **ALIGN PEAK, NOT FILE START**: `start = cut - peak_offset_sec` (compute 50ms RMS peak; fallback: fast whoosh `0.7s`, soft whoosh `0.9s`, impact `0.1s`, riser align **end of climb** `1.8s`, glitch `0.2s`, pop/tick `0.2s`).
   - Trim tail below `10%` peak with `120ms` fade.
   - Master to **`-14.0 LUFS`**, **`<= -1.0 dBTP`**, `48 kHz AAC 192k`, mono-check! Duck music `-16..-19 dB` (Reels) / `-14..-18 dB` (Ads).

## 2. Two-Phase QA Gate (MANDATORY)
- **Phase 1**: Build compositions + audio mix. Do **NOT** render final HQ yet.
- **Phase 2**: Run `hyperframes lint` (`0 errors`), screenshot 2 frames/scene, verify Arabic shaping/spelling/tashkeel, WCAG AA `>=4.5:1`, safe zones, visual continuity (clothing/hands/logos), and audio peak/LUFS. Fix up to 2 rounds.
- **Release**: Render final HQ MP4 (`H.264 yuv420p`, `30fps`), verify strip/thumbnail + `ffprobe`, upload to Drive, never leak secrets or tell user to open `localhost`.
