# `خامات` Asset Library & AI Editing Knowledge Base

Connects both tracks (**Track 1: `professional-ad-production`**, **Track 2: `reel-from-clip`**) to the centralized Google Drive asset library and deterministic editing decision system.

## Google Drive Library (`خامات`)
- **Root Folder:** `https://drive.google.com/drive/folders/1mOXXvhw_w3HVt2VTFD6NyhVxb3S1mygY` (`1mOXXvhw_w3HVt2VTFD6NyhVxb3S1mygY`)
- Full machine-readable index: `references/editing-rules/00_AI_INDEX.json`

| Folder | Drive ID | Contents |
| --- | --- | --- |
| `01_صور_وخلفيات_ثابتة` | `1LJDam6k5VW7V_DhEJLefEKJDWZ9LGA8t` | Studio backgrounds, Pexels store/delivery stock, 3 social safe-zone PNGs |
| `02_خلفيات_متحركة_فيديو` | `1uV161VOw17UOIwuW-5lL3ZBzgAz_DsVb` | 6 seamless 30fps MP4 loops (`9:16` / `16:9` / grain-lightleak overlay) + 11 Mixkit HD clips |
| `03_أصوات_ومؤثرات_SFX` | `13SD_egtliCCs9kLUGZToSWnHITNcsJXT` | Quick picks + 2,380+ CC0/MIT SFX (`uisfx`, `bart_mg`, `Kenney UI`, `video_sfx`, `ai_video_synth`) |
| `04_موسيقى_خلفيات` | `15XZwXc3BHZmjOTd_pvJehlkf5izjwXpy` | 49 royalty-free tracks (`ai_video` 46 MIT + `nabd_120bpm`, `trendo`, `aura`) |
| `05_قوالب_وتصميمات_وحركات` | `1mOF1it21JhenKXRgT2QKr-SGg7r7kHVj` | 26 HyperFrames blocks, 10 Mixkit AE/PR/DR/FCP templates, AI Video Library packs, 240+ sites DB |
| `06_خطوط_وأيقونات` | `1GFHVVcZZWUK3lhx2zfZQFPgShJTfWUV8` | 27 Arabic OFL fonts + 92 Lucide SVG icons |
| `07_أدلة_وتعليمات` | `1hxj0vwNecJFUFpd_buG6wCnWM31eIXDd` | Arabic human usage guides, indexes, credits |
| `08_قاعدة_معرفة_AI_للمونتاج` | `1CcDbD_sJorASm4X6cdG43XqwA0X3FGQq` | AI rules `00..05` + `sfx_peak_align.py` + `auto_sfx_mixer.py` |
| `09_أصول_وكود_المشاريع_السابقة` | `1PANiWp2VR1JHRuaAGXWaavdHlgvX6TXY` | Legacy audio/VO mixes, `libya_map.json`, SVGs, proven build scripts |

## Read Order for New Conversations
1. `references/editing-rules/00_AI_INDEX.json` — IDs, track routing, hard invariants
2. `references/editing-rules/05_AI_EDITING_PLAYBOOK.md` — compact execution order
3. `references/editing-rules/01_sound_decision_rules.json` — Sound-Job Gate, measured peak offsets, LUFS/dB rules
4. `references/editing-rules/02_transition_and_cut_grammar.json` — Murch Rule of Six, Eisenstein modes, cut matrix
5. `references/editing-rules/03_visual_shape_color_template_router.json` — shape psychology, Arabic font pairings, template router
6. `references/editing-rules/04_pacing_hook_retention_rules.json` — 0–3s hook families, BPM cut grid, safe zones

## Automated Peak-Aligned Audio Mixing
Use `scripts/auto_sfx_mixer.py` instead of guessing SFX file starts!

```bash
python3 scripts/auto_sfx_mixer.py \
  --cues ./cues.json \
  --duration 20.0 \
  --mode ads \
  --voice ./assets/voice_clean.wav \
  --music ./assets/music/bg.mp3 \
  --sfx-dir ./assets/sfx \
  --out-wav ./assets/audio_mix.wav \
  --out-mp3 ./assets/audio_mix.mp3 \
  --report ./transcript/mix_report.json
```

Supported semantic `job` values in `cues.json`: `hook_slam`, `stat_land`, `luxury_transition`, `fast_transition`, `soft_enter`, `pre_drop_build` (aligns climb **end**), `ui_pop`, `playful_pop`, `ui_click`, `phone_tap`, `card_swipe`, `book_page`, `counter_tick`, `gold_shine`, `payment_success`, `notification_soft`, `task_complete`, `brand_outro`, and `dialogue_cut` / `none` (**omitted** by Sound-Job Gate).
