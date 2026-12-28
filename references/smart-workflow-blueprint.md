# Smart Workflow Blueprint & Battle-Tested Lessons (`مخطط العمل التوجيهي وخلاصة الخبرة`)

> **Purpose:** Turn real lessons from multi-ad production (Aura, Trendo Customer, Trendo Merchant, FreeLLMAPI, `reel-from-clip`, and NABD v3) into a **guiding blueprint** that works smoothly **even when the user's prompt is short or incomplete**.

---

## 1. Two-Track Video Design Architecture (`تقسيم تصميم الفيديو إلى مسارين`)

Every request is classified first into **ONE of two distinct video-design tracks** — even when the prompt is short or incomplete:

| Feature | Track 1: **تصميم إعلانات** (Ad Design) | Track 2: **فيديوهات ريلز** (Reels Videos) |
| --- | --- | --- |
| **Best for** | Product, app, brand, and service commercials (Trendo, Aura, NABD) | Talking-head clips (`clip.mp4`), tips, storytelling, educational/creator shorts |
| **Skill / Engine** | `professional-ad-production` | `reel-from-clip` (linked sibling workflow) |
| **Format & Length** | `9:16`, `16:9`, `1:1`, or `4:5` · usually `15–40s` | Strictly vertical `9:16` (`1080×1920`) · **under `45s`** |
| **Primary Input** | Brand brief, logo, real screenshots/product photos, references | Raw `clip.mp4` + `[topic]` *(or short hook/script if no raw clip)* |
| **Editing Style** | Style frames, 3D UI cards, exploded callouts, accurate maps, 2.5D/AI cinema, `120 BPM` beat-locked music & drop | Jump-cut pauses/fillers/bad takes (`silencedetect`), speaker reframe, **0–3s hook**, active **word-by-word captions**, simple key-point motion graphics |
| **Mandatory Gates** | Intake → Style Frames → Phase 1 Build → Phase 2 Audit → Draft → HQ MP4 | Inspect/Transcribe → **Plan OK** → Cut + Build + Preview OK → **`reel.mp4` HQ** |
| **Shared Rules** | Arabic RTL, `letter-spacing: 0`, whole-word interactive kinetic text (borderless unless contrast needs scrim), Whisper `--lang ar`, `-14 LUFS`, peak `<= -1.0 dBFS`, no Kokoro, token-lean contact sheet | Same! |

> **Ambiguous prompt rule:** If it's unclear whether the user wants a **commercial ad (إعلان)** or a **social reel (ريلز)**, ask that **one single question** first before designing.

```mermaid
flowchart TD
    A["User Request (Complete or Incomplete)"] --> B{"Which Video Design Track?"}
    B -->|"Track 2: فيديوهات ريلز\n(clip.mp4 / tips / creator short <45s)"| R["Track 2: reel-from-clip\nFFmpeg cuts + Whisper ar -> Plan OK\n-> 0-3s hook + captions + Preview OK -> reel.mp4"]
    B -->|"Track 1: تصميم إعلانات\n(product / app / brand commercial)"| C["Track 1: Smart Prompt-Gap Resolver\n(Infer safe defaults; ask ONLY blocking gaps in 1 batch)"]
    C --> D["Single-Shot Capability Probe (<5s)\nCheck env vars + raw HTTP quota before coding"]
    D --> E{"Video Generation Engine"}
    E -->|"Gemini Omni HTTP 200\n(Paid Tier)"| E1["Generate AI clips\n(omni_gen.py + verified refs)"]
    E -->|"Kling credits > 0"| E2["Generate Kling clips\n(ask cost OK first)"]
    E -->|"HF_TOKEN starts hf_\n& whoami-v2 == 200"| E3["Try free LTX-Video I2V\n(Space ZeroGPU)"]
    E -->|"None unlocked ($0 path)"| E4["2.5D Multi-Frame HyperFrames Backbone\n(Pixel-aligned keyframes + clip-path wipes + SVG + particles)"]
    E1 --> F["Phase 1: Voice First + 120 BPM Audio Mix\n(1 cohesive take, slice by silences, -14 LUFS)"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G["Pixel-Grid Layout Map -> HyperFrames Composition\n(RTL, whole words, borderless flowing text, safe zones)"]
    G --> H["Phase 2: Deep Audit (Token-Lean)\n(lint + check + 1 contact sheet + Whisper ar + copy QA)"]
    H --> I{"Any defects?"}
    I -->|"Yes (max 2 rounds)"| J["Fix + Re-snapshot ONLY changed scenes"]
    J --> H
    I -->|"Clean (0 errors, 100% WCAG AA)"| K["Present Audit Report & Wait for OK"]
    K --> L["Phase 3: Render MP4 + verify-mp4\n(ffprobe + ebur128 + strip.jpg + thumb.png)"]
```

---

## 2. Smart Prompt-Gap Resolver (كيف تتصرف لو كان البرومبت ناقصاً)

Apply this triage to **Track 1 (إعلانات)** — for **Track 2 (ريلز)**, ask only for `clip.mp4` + `[topic]` (and target dialect if unclear). Do **not** stall waiting for a textbook 15-field form AND do **not** hallucinate prices, features, or fake logos:

| Missing Info | Safe Action |
| --- | --- |
| **Track (إعلان vs ريلز)** | Infer from input (`clip.mp4` → Reels; product/app/logo → Ad). Ask **1 short question** only if ambiguous. |
| **Product / Goal / Real Brand Assets** (logo, app screenshots, URL, required offer/lines) | **BLOCK & ASK in ONE short batch** — never invent prices, stats, offers, or logos. |
| **Language & Dialect** | Match the user's message language/dialect (Arabic message → Arabic reply; Libyan phrasing → Libyan Arabic VO with clean unvowelled on-screen copy unless tashkeel is requested). |
| **Aspect Ratio & Duration** | Infer smart defaults (`1080×1920` `9:16` vertical, `22–30s` for ads, `<45s` for reels; `±2–3s` flex for natural VO pacing). Confirm briefly in the plan. |
| **Fonts & Safe Margins** | Default to bundled OFL `Cairo` (display hooks) + `IBM Plex Sans Arabic` (UI/labels). Enforce strict safe box (`top >= 14%`, `bottom >= 35%` when specified, else TikTok/Reels/Shorts safe area; `sides >= 6%`). |
| **Color Palette (if none supplied)** | Capture from brand URL/logo first. Otherwise propose a max-3-color palette (`dark primary`, `high-energy accent`, `clean neutral`) + `--accent-dark` for WCAG AA on light surfaces. |
| **Audio / Voiceover Choice** | Prefer `assets/voice.mp3` (or raw clip audio for Reels) if present. Otherwise check `GEMINI_API_KEY` (`gemini-3.8-flash-tts`, ask before paid calls) or free `Edge TTS`. **Never use Kokoro for Arabic.** |
| **Music & SFX** | Synthesize copyright-free beat-locked track (e.g. `120 BPM` with explicit drop on hero reveal) or use free CC0/CC BY library SFX; always duck under speech to `-14 LUFS`, peak `<= -1.0 dBFS`. |
| **Video Engine (AI Video vs 2.5D)** | Run the **5-second single-shot probe** first. If paid/credit video APIs are unavailable, state it transparently and default to the **`$0` 2.5D Multi-Frame HyperFrames backbone** instead of stalling or hanging. |

---

## 3. Why Every Core Rule Works (`ليش كل قاعدة صح — دروس عملية مُجرَّبة`)

| Battle-Tested Rule | Real Failure It Prevented | Why It Wins |
| --- | --- | --- |
| **1. Reference-First Continuity Lock** | Rogue white stripe appeared on the wrong jacket shoulder in a foreground phone shot (`s6_phone`); generated Arabic wordmark had subtle dot/diacritic errors. | Locking verified master refs (`character`, `product`, `key transitions`) and checking left/right symmetry **before** animating keeps character/product identity 100% consistent. Composite crisp vector Arabic logos in HyperFrames rather than risking garbled AI lettering inside images. |
| **2. Single-Shot Raw HTTP Capability Probe** | `google-genai` SDK silently retried `HTTP 429 (limit: 0 on Free Tier)` for **600s** before timing out; anonymous `HF ZeroGPU` returned `-60s`; `HF_TOKEN` without `hf_` prefix gave `401`. | A `0.3s–2s` raw HTTP check reveals exact tier limits, key validity, and credit balances **before** investing time writing full batch pipelines or waiting on hangs. |
| **3. Audio First (1 Cohesive Take + Silence Slice + Whisper `ar`)** | Free Tier `gemini-3.8-flash-tts` capped at `3 RPM`, blocking 8 parallel calls; Whisper `ar` caught rushed syllables (`"أعطش عن"`, `"أمي تكتك"` → re-recorded `s5_v2` → `"وميتك تقعد"`); keyless FreeLLMAPI `/v1/audio/speech` produced gibberish. | One full continuous take keeps tone uniform, avoids `429` RPM caps, slices cleanly at `silencedetect` gaps, and lets Whisper catch ONLY the 1–2 phrases worth re-recording. |
| **4. Pixel-Grid Coordinate Measurement** | Guessing SVG callout positions and headline heights would have covered Sara's face, the bottle cap, the `18°C` LED, or missed exploded hardware parts. | Overlaying a quick `100–200px` coordinate grid + red safe-zone lines (`14%`, `35%`) takes 3 seconds and guarantees surgical pointer alignment and zero obstructed hero subjects. |
| **5. Borderless Flowing & Interactive Kinetic Text** | Solid boxes/cards felt templated and heavy; static flat text killed viewer retention; letter-splitting broke Arabic cursive shaping. | Whole-word `span` motion (scale pop/settle, spoken-word accent shifts, `clip-path` wipes, ECG/underline sweeps) with `letter-spacing: 0` + soft radial scrims looks agency-grade and keeps Arabic glyphs unbroken. |
| **6. One Text Layer per Moment (No Duplicate Captions)** | Showing both a hero reveal (`"هذي نَبْض"`) and a bottom caption with the exact same words cluttered the bottle. | Scenes whose hero kinetic type already carries the full VO line skip duplicate bottom captions; bottom safe-zone captions serve ONLY scenes with distinct technical/UI visuals. |
| **7. Feathered Scrims & Full-Bleed Edge Masks** | A gradient stopping inside a fixed-height `div` drew a sharp horizontal dark band across the jacket (`S7`); scaling down a photo revealed subtle border seams (`S8`). | Always fade scrims `0 → max → 0` completely before container bounds, and feather full-bleed masked images with CSS `mask-image: linear-gradient(...)` matched to the root background. |
| **8. Deepen Brand Orange/Gold for WCAG AA** | Bright `#FF6B35` CTA button with `#F7F4EA` text scored `2.93:1` (fail); bright gold on `#F8F7F4` scored `~2.2:1`. | Deepening CTA fill slightly (`#D94B18 → #B83A0E`) or using `--accent-dark` on light backgrounds preserves brand vibe while hitting **100% WCAG AA (`>= 3:1` large / `4.5:1` body)**. |
| **9. 2.5D Multi-Frame HyperFrames Transitions** | External AI video tools often hit quotas, watermarks, or flicker during morphs (`real → 2D → real`). | Pixel-matched keyframe pairs + GSAP `clip-path` wave wipes, continuous swirl rotation + zoom, deterministic seeded particles (no `Math.random()`), and magnetic scale-snaps deliver **flicker-free `$0` cinema**. |
| **10. Verify the Actual Encoded MP4 (`verify-mp4`)** | Clean HTML checks do not catch bad muxing, silent audio, wrong aspect/FPS, clipping peaks, or dropped frames. | Running `ffprobe` + `ebur128` + extracting a 12-frame `strip.jpg` and `thumb.png` from the final MP4 guarantees real-world broadcast delivery (`-14 LUFS ± 0.5`, `Peak <= -1.0 dBFS`). |

---

## 4. Token-Lean Execution Protocol (`تقليل استهلاك التوكنز للنصف+`)

1. **One Fresh Conversation per Ad:** Long multi-project threads re-send old context and images on every turn — huge hidden token multiplier.
2. **Offload Text Work to FreeLLMAPI (when running locally):** Use `scripts/freellm_helper.py` (`chat` with `--max-tokens 900+` for reasoning models) for hook brainstorming, script drafts, and secondary Arabic copy QA at `$0` token cost. Never send API keys or confidential client data.
3. **One Consolidated Contact Sheet per Audit Round:** Generate **1 grid sheet** (e.g. `8–12` key timestamps) instead of opening 15+ full-resolution PNGs. Vision tokens cost multiples of text tokens!
4. **Re-Snapshot ONLY Edited Frames:** On Round 2 fixes, run `hyperframes snapshot --at <changed_time>` for the exact modified scene instead of re-capturing the whole timeline.
5. **Summarize Large JSONs in Python:** Never `cat` giant `hyperframes check --json` files into context; print compact per-gate summaries (`ok`, `errorCount`, `warningCount`, top findings).
6. **Probe APIs Once, Early:** Spend `0.3s` verifying an API key/tier before generating multi-file pipelines or waiting on SDK timeouts.

---

## 5. Copy-Paste Starter Prompts for a New Conversation

### Arabic (Recommended)
```text
استخدم مهارة professional-ad-production (واتبع references/smart-workflow-blueprint.md)، وتكلّم معي بالعربي.
اشتغل بأقل استهلاك توكنز ممكن: افحص صلاحية المفاتيح مرة واحدة في البداية، استخدم FreeLLMAPI للمسودات والأفكار إن كان يعمل، واعتمد Contact Sheet واحد للمراجعة ثم أعد تصوير المشهد المعدَّل فقط.
المطلوب: [اكتب فكرة الإعلان أو ارفع الصور/المراجع].
```

### English
```text
Use the professional-ad-production skill (following references/smart-workflow-blueprint.md).
Run token-lean: run a single-shot capability probe on APIs first, offload hook drafts/copy QA to FreeLLMAPI when available, inspect one consolidated contact sheet in Phase 2, and re-snapshot only edited frames.
Brief: [paste request or attach logo/screens/references].
```
