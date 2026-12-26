# Arabic Motion Design & Typography Rules

Strict rules for Arabic motion-graphics ads rendered via HyperFrames + GSAP.

## 1. Script, Direction & Shaping
- Always set `dir="rtl"` and `lang="ar"` on Arabic containers (`direction: rtl; unicode-bidi: isolate;` when mixing Arabic with URLs, English words, numbers, or currencies).
- **`letter-spacing: 0` always** on Arabic text — non-zero tracking breaks cursive glyph ligatures.
- **Animate whole words or lines — NEVER single letters.** Splitting Arabic characters disconnects glyphs and destroys readability.
- **Keep Arabic logos/wordmarks as ONE unbroken piece** (single `<span>` or vector `<svg>`). Never split brand names into letter animations.

## 2. Fonts & Weights
- Match the brand's website font when available.
- Preferred commercial-safe Arabic OFL fonts (max 2 fonts per ad):
  - `IBM Plex Sans Arabic` (editorial tech, modern commerce, clean UI labels)
  - `Cairo` (bold social hooks, kinetic headlines)
  - `Tajawal` (friendly retail, apps)
  - `Alexandria` (luxury minimal, geometric headlines)
  - `Noto Kufi Arabic` (institutional/geometric fallback)
- Bundle `.ttf` / `.woff2` locally under `assets/fonts/` with `@font-face` and `font-display: block` so headless Chrome never falls back to system fonts during frame capture.

## 3. Color & Contrast
- Stick to **max 3 primary brand colors** (e.g. dark primary, accent metallic/brand color, clean light neutral).
- Light-background accent rule: metallic gold/amber accents that look rich on dark navy often fail WCAG AA on `#F8F7F4` off-white (~`2.2:1`). Create a darker accent token (e.g. `--accent-dark: #9A782E`) specifically for accent text on light backgrounds. Verify `hyperframes check` reports 100% WCAG AA pass.

## 4. Tashkeel (Diacritics)
- **On-screen display text:** default to **clean unvowelled Arabic** (unless the user explicitly asks for full tashkeel on screen). Keep functional hamzas (`إتمام`, `الإجمالي`, `أحذية`, `وإكسسوارات`, `تأكيد`, `استلام`) accurate.
- **TTS voiceover script:** use **selective accurate tashkeel** on ambiguous words, brand names, and loanwords so TTS pronounces them accurately (e.g. add explicit kasra/yā vowels for English brand names, `تِيشِيرْتَات` for T-shirts, `عَلَى المَحَلَّات` to prevent swallowed syllables). Verify every phrase with Whisper (`--language ar`).

## 5. Dialect & Copy Proofreading (Phase 2)
- Preserve exact user-mandated lines verbatim (including colloquial imperatives like `اختار` / `اطلب توا`).
- Audit **every single visible word** in the HTML DOM before rendering:
  - Hamzat wasl vs qat' (`إتمام`, `استلام`, `إليك`, `أفضل`, `أزرق`, `أبيض`, `أو`)
  - `ة` vs `ه` endings (`راقية`, `سلة`, `شاملة`, `تغطية`, `جاهزة`)
  - Exact arithmetic on any prices/totals (`85 + 75 + 45 = 205`)
  - Consistent currency & units (`د.ل`, `ر.س`, `د.إ`, etc.)
  - Consistent brand spelling and URL (`yourbrand.com`)
  - Real cart/orders nav tab active states (`السلة` active in cart screen, `طلباتي` active in orders screen)

## 6. Whisper Transcription Rule
- Always pass `--language ar` (never an `.en` model like `small.en`).
- Use `--model small` (or larger when available) for word-level timestamps.
- Compare the Whisper readout word-for-word against the approved script. Flag any phonetic mismatch transparently in the Phase 2 Audit Report (and regenerate TTS with refined tashkeel/pauses when noticeable).

## 7. Maps & Geography
- **Never hand-draw country outlines.** Download real Natural Earth 1:50m GeoJSON (`ne_50m_admin_0_countries.geojson`) and project with cosine-corrected Equirectangular projection (`scripts/ad_studio_cli.py country-map`).
- Separate closely spaced city labels visually using `dx`/`dy`, `text-anchor` tweaks (remember RTL flips expectations inside SVG — verify visually in rendered PNGs!), and dark stroke halos (`paint-order: stroke; stroke: <bg-color>;`).

## 8. Flowing Borderless & Interactive Kinetic Text (MANDATORY)
- **No boxes/frames around text by default (`نصوص انسيابية بلا برواز`):** Let headlines, subtitles, and callouts float directly and seamlessly over the scene artwork — **do NOT wrap text in solid cards, borders, or pill badges** unless a button/CTA requires it OR a soft backdrop/scrim is strictly necessary to meet WCAG AA contrast over busy imagery.
- **When contrast needs help on busy backgrounds:** prefer (in order):
  1. Soft radial/linear gradient scrim behind that region of the frame (invisible edges, no box).
  2. Subtle dark `text-shadow` / stroke halo matching the scene palette.
  3. Only as a last resort, a very light frosted translucent chip (`rgba(...)` + soft blur, no harsh border).
- **Interactive, expressive motion (never static flat text):** Do not just fade text in and leave it frozen. Choreograph **whole words or lines** dynamically with the voiceover beat:
  - **Scale punch / spring:** pop emphasis words (`scale: 0.85 → 1.08 → 1.0`, `back.out(1.3)`), subtly contract/relax on beat exit.
  - **Active color highlight:** shift spoken/key words from neutral white/navy to the brand accent color (or `--accent-dark` on light backgrounds) exactly as the narrator says them.
  - **Layered motion:** combine `y` lift or `clip-path` wipe reveals, gentle settle drift, animated accent underlines (`scaleX: 0 → 1`), and brief specular shimmer on hero keywords/CTAs.
  - **Always protect Arabic shaping:** apply transforms and color transitions strictly to whole-word `<span>` elements (keeping `letter-spacing: 0` and brand wordmarks as ONE unbroken piece).

