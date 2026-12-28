# Audio, Voiceover & Paid-API Cost Policy

## 1. Strict Cost & Consent Rules
- **Ask before using ANY paid API** (Gemini TTS, ElevenLabs, stock audio/video purchases, etc.).
- **NEVER use Kokoro** for Arabic voiceover.
- **Credential safety:** Never ask the user to paste API keys in chat, never echo keys back in replies, and never hardcode keys into project files, scripts, or `git` commits. Always read `GEMINI_API_KEY` (or `ELEVENLABS_API_KEY`) strictly from the environment or secret store (use the `credentials` skill when prompting).

## 2. Voiceover Priority Order
1. **User-provided audio (`assets/voice.mp3`):** Always check and prefer this first.
2. **User-approved Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`):** Best natural expressive Arabic/dialect voiceover quality.
   - Reliable prebuilt voices: `Charon` (warm, confident, authoritative — great for luxury/editorial/general ads), `Puck` (upbeat, youthful — great for fast retail/social ads), `Kore` (crisp firm female), `Sulafat` (warm female).
   - Put only verbatim transcript text in `input[].content[].text` (with selective accurate tashkeel and optional inline `<short pause>` tags).
   - Put short delivery direction in `annotations[].style` (e.g. `"upbeat, warm, energetic modern commercial voiceover, crisp clear articulation"`). Never put `Say excitedly:` prefixes inside `text`.
   - Default documented safety: **synthesize the full ad in 1 cohesive take** (respects Free Tier `3 RPM` limits and keeps voice tone uniform), slice cleanly per scene at `ffmpeg silencedetect` pauses, audit every word with Whisper (`--lang ar`), and re-record **only** the 1–2 weak/rushed phrases rather than hammering 8 separate API calls.
   - **Pre-flight Video/Audio Probe (`<5s`):** Before writing full batch pipelines, run one fast raw-HTTP check:
     - **Gemini Omni (`gemini-omni-1.2-flash`):** verify status isn't `HTTP 429 (limit: 0 on Free Tier)` — avoid SDK auto-retry loops hanging 600s!
     - **Hugging Face Spaces (`LTX-Video`):** verify `HF_TOKEN` starts with `hf_` and passes `/api/whoami-v2` (`200`) before assuming personal ZeroGPU quota.
     - **Kling AI MCP:** query remaining credits (`0.0` → skip!).
     - If all external video engines are capped, pivot transparently to the `$0` **2.5D Multi-Frame HyperFrames backbone**.
3. **Free Neural Fallback (`Edge TTS`):** When no `voice.mp3` is provided and no paid API is approved.
   - Useful Arabic voices: `ar-LY-OmarNeural` / `ar-LY-ImanNeural` (Libyan), `ar-SA-HamedNeural` / `ar-SA-ZariyahNeural` (Saudi/Gulf), `ar-EG-ShakirNeural` / `ar-EG-SalmaNeural` (Egyptian), `ar-AE-HamdanNeural` / `ar-AE-FatimaNeural` (Emirati), `ar-TN-HediNeural` / `ar-TN-ReemNeural` (Tunisian).
   - Keep rate moderate (`+0%` to `+12%`; avoid pushing `+18%+` unless needed, as speed blurs consonants).
4. **User-approved ElevenLabs:** When explicitly selected and `ELEVENLABS_API_KEY` is securely supplied.

## 3. Studio Vocal Polish & Broadcast Mixing
- Clean long TTS silences gently with FFmpeg (`silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:stop_duration=0.30:stop_threshold=-38dB:stop_silence=0.20`).
- Apply subtle studio EQ/compression (do NOT distort voice):
  - `highpass=f=80` (remove rumble)
  - `equalizer=f=220:t=q:w=1.2:g=1.2` (warmth)
  - `equalizer=f=3200:t=q:w=1.1:g=2.2` (presence/clarity over music)
  - `equalizer=f=6800:t=q:w=2.0:g=-1.5` (gentle de-harsh)
  - `acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120:makeup=2dB`
- If slightly longer than target duration, prefer extending the ad `2–3s` (with user permission) rather than heavy time-stretching. Light `atempo=1.03..1.05` is imperceptible when needed for a `2–3s` outro breathing hold.
- Duck background music automatically via RMS speech envelope (`-19 dB` to `-20.5 dB` under speech; `-10.5 dB` to `-11.5 dB` on intro/outro).
- Final master: `loudnorm=I=-14:TP=-1.5:LRA=9`, `48 kHz`, stereo PCM WAV (`assets/audio_mix.wav`) + `192k` MP3 preview.

## 4. Royalty-Free Music & SFX
- Use only commercial-safe, watermark-free audio (`CC0` like Kenney UI / Mixkit free / skill library, or `CC BY 4.0` like Kevin MacLeod / Incompetech with required attribution in `credits.txt`).
- Never use placeholder audio or silently skip failed downloads — tell the user immediately if a download fails.

## 5. Optional FreeLLMAPI Sidecar (Free OpenAI-Compatible Router)
When running a local FreeLLMAPI router (`https://github.com/tashfeenahmed/freellmapi` on `http://127.0.0.1:3001`), use `scripts/freellm_helper.py` as a **zero-cost helper**, with these verified best practices:
- **Best use cases:** Hook/script brainstorming & secondary Phase 2 proofreading (`chat`), free concept/texture backgrounds (`image` at `512x512` on keyless AI Horde or higher once Cloudflare/image keys are added), and `/v1/videos/generations` once free video provider keys are added.
- **Reasoning models need token headroom:** Keyless routers like `kilo-auto` spend reasoning tokens before answering — pass `--max-tokens 900+` to avoid empty completions (`finish_reason=length`).
- **Avoid keyless `/v1/audio/speech` for Arabic narration:** Always verify any TTS audio with Whisper (`--language ar`). Stick to `Gemini 3.8 Flash TTS` (user-approved) or `Edge TTS` for reliable Arabic voiceovers.
- **Avoid sending private data:** Free tiers may log prompts; never send secret keys, unreleased client campaigns, or sensitive brand assets.
- **Upgrade reliability for free:** Adding your own free-tier API keys (`Groq`, `OpenRouter`, `Cerebras`, `Mistral`, `Cloudflare`, `Google AI Studio`) inside FreeLLMAPI unlocks faster models and avoids shared-IP `429` cooldowns.

