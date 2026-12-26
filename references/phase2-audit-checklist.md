# Phase 2 Mandatory Deep Audit Checklist

> **Never skip Phase 2 and jump straight from build to final render.** Complete every check below, fix defects, re-run verification, and present the Audit Report to the user BEFORE rendering.

## 1. Automated HyperFrames Gates
- Run `HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes lint <project>`
  - Target: `0 error(s)` (review warnings; `composition_file_too_large` or unused `compositions/` registry files are non-blocking if explained).
- Run `HYPERFRAMES_NO_TELEMETRY=1 npx hyperframes check <project>`
  - **Runtime:** `0 errors, 0 warnings`
  - **Layout:** `0 errors` (slide out and hide inactive screens so zero hidden `content_overlap` errors occur; mark intentional edge strips/sheens with `data-layout-allow-overflow="true"`).
  - **Motion:** `0 errors, 0 warnings` (every element enters, holds, and exits smoothly).
  - **Contrast:** `100% WCAG AA pass` (darken brand accents on light backgrounds if needed).
  - **Audio:** `0 errors, 0 warnings`.
  - **Craft:** document any `line_unread` / `text_below_floor` warnings honestly (e.g., tight 22–25s social reel pacing or small internal mock-phone UI labels).

## 2. Visual Frame Inspection (Every Scene)
- Capture snapshots across **every scene and key transition** (`hyperframes snapshot --at ... --output ...`).
- Inspect full contact sheets **and** zoomed full-res frames for tricky visuals (maps, checkout UI, Arabic wordmarks, small pills).
- Check specifically:
  - Broken or disconnected Arabic glyphs?
  - Overlapping text, cards, pins, or map labels (especially dense coastal cities)?
  - Active tab highlight matches the displayed mock app screen (e.g. Cart vs Orders)?
  - Product/hero photography lighting (brighten overly dark editorial backgrounds so fabric/product detail shows cleanly).
  - No unwanted stock-photo text, logos, watermarks, masks, or off-brand colors.
  - Core headlines, CTA, and URL sit inside TikTok / Reels / Shorts bottom & side safe zones.
  - **Flowing borderless text:** no unnecessary boxes, cards, borders, or pills around headlines/captions (use soft gradient scrims or subtle shadows only when contrast requires it).
  - **Interactive kinetic typography:** key spoken words scale, settle, highlight in brand accent color, or animate smoothly in sync with the voice — never static flat text sitting idle.
  - Every frame feels layered, alive, and properly composed (no frozen/dead screens).

## 3. Linguistic, Brand & Truthfulness Audit
- Proofread **every** on-screen Arabic/English string for spelling, hamza, `ة`/`ه`, punctuation, RTL BiDi ordering, and exact match to the user's approved lines.
- Confirm **no invented prices, offers, or features** (unless the user explicitly approved demo checkout/cart UI — disclose this transparently in the report and `credits.txt`).
- Confirm exact arithmetic on totals/discounts/counts.
- Verify real captured brand colors (`tokens.json`), real clean mobile screenshots (zero browser bar), and unbroken logo treatment.

## 4. Audio & Pronunciation Audit
- Run Whisper with `--model small --lang ar` on the final cleaned voiceover track.
- Compare transcript word-for-word against the approved script — pay special attention to **brand name pronunciation**, loanwords, and dialect terms.
- Check mix loudness via `ffmpeg -af ebur128=peak=true`:
  - Integrated loudness: **`-14.0 LUFS` (±0.5 LU)**
  - True peak: **`<= -1.0 dBFS`**
  - Background music ducked clearly under speech (`-19 dB` to `-21 dB` during voice; `-10 dB` to `-12 dB` on intro/outro).
  - Smooth fade-in and outro fade-out, no clipping, no dead silence > `0.35s` unless dramatic.

## 5. Credits, Licensing & Security Check
- Verify `assets/credits.txt` lists **every** external font, photo, screenshot, map dataset, music track (with exact CC BY attribution if required), SFX pack, TTS engine, and any user-approved demo UI note.
- Verify **zero** watermarks and **zero** hardcoded API keys/tokens anywhere inside the project folder (`rg -n "AIza|AQ\.|sk-|ELEVENLABS|GEMINI_API_KEY=" <project>` — confirm zero literal secrets!).

## 6. Gate Transition
- Present the Phase 2 Audit Report with embedded verification images, honest disclosures (TTS engine/Whisper notes, demo UI approval, non-blocking warnings), and **wait for user OK** before rendering the **Draft MP4**.
- After rendering Draft MP4 and Final HQ MP4 (`--quality high`), run `scripts/ad_studio_cli.py verify-mp4` on the actual encoded MP4 file before delivery!
