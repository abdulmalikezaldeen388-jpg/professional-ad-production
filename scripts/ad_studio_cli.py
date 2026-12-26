#!/usr/bin/env python3
"""Reusable CLI for the professional-ad-production skill.

Subcommands:
  init-project  Scaffold a brand-new ad production workspace + intake JSON + credits.txt
  gemini-tts    Synthesize voiceover with Gemini 3.8 Flash TTS (GEMINI_API_KEY from env only)
  polish-voice  Clean silences and apply subtle studio EQ/compression via FFmpeg
  mix-audio     Mix voice + ducked music + beat-locked SFX JSON -> -14 LUFS 48kHz stereo
  country-map   Extract accurate Natural Earth 1:50m country border SVG path + cities JSON
  verify-mp4    Inspect encoded MP4 (ffprobe + ebur128 + 12-frame strip + thumbnail)

Note: Contains ZERO hardcoded API keys, secrets, or brand-specific data.
"""

# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///

import argparse
import base64
import json
import math
import os
import subprocess
import sys
import time
import wave
from urllib import error as urllib_error
from urllib import request as urllib_request

NATURAL_EARTH_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
    "geojson/ne_50m_admin_0_countries.geojson"
)
GEMINI_INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


class RateLimitError(Exception):
    """Raised when an external API returns HTTP 429 after retries."""


class RateLimitedClient:
    """Minimal stdlib HTTP client with monotonic-clock rate limiting and backoff."""

    def __init__(self, requests_per_second: float = 1.0):
        self.delay = 1.0 / max(requests_per_second, 0.1)
        self.last_request_time = 0.0

    def _wait(self):
        elapsed = time.monotonic() - self.last_request_time
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)

    def request_bytes(self, url: str, method: str = "GET", headers=None, data=None, retries: int = 3, timeout: int = 120) -> bytes:
        for attempt in range(retries):
            self._wait()
            req = urllib_request.Request(url, data=data, headers=headers or {}, method=method)
            try:
                with urllib_request.urlopen(req, timeout=timeout) as resp:
                    self.last_request_time = time.monotonic()
                    return resp.read()
            except urllib_error.HTTPError as e:
                self.last_request_time = time.monotonic()
                body = e.read().decode("utf-8", errors="replace")[:1000]
                if e.code == 429:
                    wait = 2 ** attempt
                    print(f"Rate limited (429) on {url} (limit ~{1/self.delay:.1f} req/s), retry {attempt+1}/{retries} in {wait}s...", file=sys.stderr)
                    if attempt == retries - 1:
                        raise RateLimitError(f"HTTP 429 from {url} (rate limit {1/self.delay:.1f} req/s): {body}") from e
                    time.sleep(wait)
                    continue
                if e.code >= 500:
                    wait = 2 ** attempt
                    print(f"Server error {e.code} on {url}, retry {attempt+1}/{retries} in {wait}s...", file=sys.stderr)
                    if attempt == retries - 1:
                        raise RuntimeError(f"HTTP {e.code} from {url} after {retries} retries: {body}") from e
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"HTTP {e.code} from {url}: {body}") from e
            except urllib_error.URLError as e:
                if attempt == retries - 1:
                    raise RuntimeError(f"Network error contacting {url}: {e}") from e
                time.sleep(2 ** attempt)
        raise RuntimeError(f"Unexpected retry exhaustion for {url}")


def write_json(data: dict, output_path: str):
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Success! Wrote metadata to: {output_path}")


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        text=True,
    ).strip()
    return float(out)


def cmd_init_project(args):
    root = os.path.abspath(args.dir)
    for sub in [
        "assets/fonts", "assets/screens", "assets/products", "assets/logo",
        "assets/music", "assets/sfx", "assets/references", "compositions",
        "renders", "phase2_snapshots", "transcript",
    ]:
        os.makedirs(os.path.join(root, sub), exist_ok=True)

    intake = {
        "brand_name": args.brand,
        "website_url": "",
        "goal_and_cta": "",
        "exact_required_lines": [],
        "target_audience": "",
        "language_or_dialect": "",
        "mood": "",
        "duration_seconds": args.duration,
        "aspect_ratio": args.aspect,
        "allow_duration_flex_seconds": 3,
        "brand_colors": {"primary_dark": "", "accent": "", "accent_dark_on_light": "", "background_light": ""},
        "fonts": [],
        "logo_path": "",
        "real_app_screenshots": [],
        "real_product_photos": [],
        "allow_demo_cart_ui": False,
        "reference_assets_or_urls": [],
        "audio_mode": "ask_user_first",  # user_mp3 | edge_tts_free | gemini_tts_paid | elevenlabs_paid
        "paid_tools_approved": False,
    }
    write_json(intake, os.path.join(root, "intake.json"))

    credits_path = os.path.join(root, "assets", "credits.txt")
    if not os.path.exists(credits_path):
        with open(credits_path, "w", encoding="utf-8") as f:
            f.write(
                f"{args.brand} Social Ad — Asset Credits & Licenses\n"
                + "=" * 60 + "\n\n"
                "1. BRAND, LOGO, SCREENSHOTS & REAL PRODUCT PHOTOS\n   - TBD\n\n"
                "2. FONTS (Commercial-safe / OFL)\n   - TBD\n\n"
                "3. CARTOGRAPHIC DATA (if map used)\n   - Natural Earth 1:50m (Public Domain)\n\n"
                "4. MUSIC & SOUND EFFECTS\n   - TBD (include CC BY attribution if required)\n\n"
                "5. VOICEOVER\n   - TBD (never Kokoro; document free vs approved paid TTS)\n"
            )

    if args.output:
        write_json({"project_dir": root, "intake": os.path.join(root, "intake.json"), "credits": credits_path}, args.output)
    else:
        print(f"Initialized ad project at: {root}")


def cmd_gemini_tts(args):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print(
            "ERROR: GEMINI_API_KEY is not set in the environment. "
            "Prompt the user via the credentials skill or secure credential card — never ask them to paste keys in chat.",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.text_file:
        with open(args.text_file, "r", encoding="utf-8") as f:
            text = f.read().strip()
    elif args.text:
        text = args.text.strip()
    else:
        print("ERROR: Provide --text or --text-file.", file=sys.stderr)
        sys.exit(1)

    content_item = {"type": "text", "text": text}
    if args.style:
        content_item["annotations"] = [{"type": "speech_metadata", "style": args.style}]

    payload = {
        "model": args.model,
        "input": [{"type": "user_input", "content": [content_item]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": args.voice}]},
    }

    client = RateLimitedClient(requests_per_second=1.0)
    raw_resp = client.request_bytes(
        GEMINI_INTERACTIONS_URL,
        method="POST",
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        data=json.dumps(payload).encode("utf-8"),
        timeout=120,
    )
    body = json.loads(raw_resp.decode("utf-8"))

    audio_b64 = None
    mime_type = None
    for step in body.get("steps", []):
        if step.get("type") == "model_output":
            for part in step.get("content", []):
                if part.get("type") == "audio" and part.get("data"):
                    audio_b64 = part["data"]
                    mime_type = part.get("mime_type")

    if not audio_b64:
        print(f"ERROR: No audio payload found in Gemini response keys: {list(body.keys())}", file=sys.stderr)
        sys.exit(1)

    audio_bytes = base64.b64decode(audio_b64)
    os.makedirs(os.path.dirname(os.path.abspath(args.audio_out)), exist_ok=True)
    with open(args.audio_out, "wb") as f:
        f.write(audio_bytes)

    dur = probe_duration(args.audio_out)
    meta = {
        "model": args.model,
        "voice": args.voice,
        "audio_path": os.path.abspath(args.audio_out),
        "mime_type": mime_type,
        "bytes": len(audio_bytes),
        "duration_seconds": round(dur, 4),
    }
    write_json(meta, args.output)


def cmd_polish_voice(args):
    filters = [
        f"silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:"
        f"stop_duration={args.stop_duration}:stop_threshold=-38dB:stop_silence={args.stop_silence}",
        "highpass=f=80",
        "equalizer=f=220:t=q:w=1.2:g=1.2",
        "equalizer=f=3200:t=q:w=1.1:g=2.2",
        "equalizer=f=6800:t=q:w=2.0:g=-1.5",
        "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120:makeup=2dB",
    ]
    if abs(args.atempo - 1.0) > 0.001:
        filters.append(f"atempo={args.atempo:.4f}")

    os.makedirs(os.path.dirname(os.path.abspath(args.audio_out)), exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", args.input, "-af", ",".join(filters), "-ar", "48000", "-ac", "1", args.audio_out],
        check=True,
    )
    dur = probe_duration(args.audio_out)
    write_json({"input": os.path.abspath(args.input), "audio_path": os.path.abspath(args.audio_out), "duration_seconds": round(dur, 4), "atempo": args.atempo}, args.output)


def cmd_mix_audio(args):
    import numpy as np

    sr = 48000
    dur = float(args.duration)
    n_samples = int(sr * dur)
    tmp_dir = os.path.join(os.path.dirname(os.path.abspath(args.wav_out)), "_mix_tmp")
    os.makedirs(tmp_dir, exist_ok=True)

    def to_stereo_f32(path: str, gain_db: float = 0.0):
        dec = os.path.join(tmp_dir, "_dec.wav")
        subprocess.run(
            ["ffmpeg", "-y", "-i", path, "-ar", str(sr), "-ac", "2", "-f", "wav", "-acodec", "pcm_s16le", dec],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        with wave.open(dec, "rb") as w:
            raw = w.readframes(w.getnframes())
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        arr = arr.reshape(-1, 2)
        if gain_db != 0.0:
            arr *= 10.0 ** (gain_db / 20.0)
        return arr

    def place(mix, clip, start_s: float, gain_db: float = 0.0, rate: float = 1.0, fade_out_s: float = 0.0):
        if abs(rate - 1.0) > 1e-4:
            idx = np.arange(0, len(clip), rate)
            idx = idx[idx < len(clip) - 1]
            i0 = np.floor(idx).astype(int)
            frac = (idx - i0)[:, None]
            clip = clip[i0] * (1.0 - frac) + clip[i0 + 1] * frac
        c = clip.copy() * (10.0 ** (gain_db / 20.0))
        if fade_out_s > 0:
            fl = min(int(sr * fade_out_s), len(c))
            c[-fl:] *= np.linspace(1.0, 0.0, fl)[:, None]
        s = int(start_s * sr)
        if s >= n_samples:
            return
        e = min(s + len(c), n_samples)
        if e > s:
            mix[s:e] += c[: e - s]

    vo = to_stereo_f32(args.voice, gain_db=args.voice_gain_db)
    vo_track = np.zeros((n_samples, 2), dtype=np.float32)
    off = int(args.voice_offset * sr)
    length = min(len(vo), max(0, n_samples - off))
    vo_track[off:off + length] = vo[:length]

    mus_track = np.zeros((n_samples, 2), dtype=np.float32)
    if args.music:
        vo_mono = np.abs(vo_track.mean(axis=1))
        rms_fast = np.convolve(vo_mono, np.ones(int(sr * 0.06), dtype=np.float32) / int(sr * 0.06), mode="same")
        speaking = np.clip((rms_fast - 0.009) / 0.028, 0.0, 1.0)
        duck_ctrl = np.convolve(speaking, np.ones(int(sr * 0.35), dtype=np.float32) / int(sr * 0.35), mode="same")
        duck_ctrl = np.clip(duck_ctrl * 1.5, 0.0, 1.0)

        mus_full = to_stereo_f32(args.music)
        ms = int(args.music_start * sr)
        mus = mus_full[ms:ms + n_samples].copy()
        if len(mus) < n_samples:
            mus = np.pad(mus, ((0, n_samples - len(mus)), (0, 0)))
        gain_db_env = args.music_idle_db + (args.music_duck_db - args.music_idle_db) * duck_ctrl
        gain_lin = (10.0 ** (gain_db_env / 20.0)).astype(np.float32)
        fi = min(int(0.35 * sr), n_samples)
        gain_lin[:fi] *= np.linspace(0.0, 1.0, fi)
        fo_s = max(0, int((dur - args.music_fade_out) * sr))
        gain_lin[fo_s:] *= np.linspace(1.0, 0.0, n_samples - fo_s)
        mus_track = mus * gain_lin[:, None]

    sfx_track = np.zeros((n_samples, 2), dtype=np.float32)
    if args.sfx_cues:
        with open(args.sfx_cues, "r", encoding="utf-8") as f:
            cues = json.load(f)
        cache = {}
        for cue in cues:
            p = cue["path"]
            if p not in cache:
                cache[p] = to_stereo_f32(p)
            place(
                sfx_track, cache[p], float(cue["at"]),
                gain_db=float(cue.get("gain_db", -12.0)),
                rate=float(cue.get("rate", 1.0)),
                fade_out_s=float(cue.get("fade_out_s", 0.0)),
            )

    mix = vo_track + mus_track + sfx_track
    peak = float(np.max(np.abs(mix))) if len(mix) else 0.0
    if peak > 0.96:
        mix *= 0.96 / peak

    pre = os.path.join(tmp_dir, "mix_pre.wav")
    with wave.open(pre, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(np.clip(mix * 32767.0, -32768, 32767).astype(np.int16).tobytes())

    os.makedirs(os.path.dirname(os.path.abspath(args.wav_out)), exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(sr), "-ac", "2", "-t", f"{dur:.2f}", args.wav_out],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if args.mp3_out:
        subprocess.run(
            ["ffmpeg", "-y", "-i", args.wav_out, "-b:a", "192k", "-t", f"{dur:.2f}", args.mp3_out],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    ebur = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", args.wav_out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    summary = [line.strip() for line in ebur.stderr.splitlines() if any(k in line for k in ("I:", "LRA:", "Peak:"))]
    write_json({"wav_out": os.path.abspath(args.wav_out), "mp3_out": os.path.abspath(args.mp3_out) if args.mp3_out else None, "duration_seconds": dur, "ebur128": summary[-6:]}, args.output)


def cmd_country_map(args):
    if args.geojson and os.path.exists(args.geojson):
        with open(args.geojson, "r", encoding="utf-8") as f:
            fc = json.load(f)
    else:
        client = RateLimitedClient(requests_per_second=1.0)
        raw = client.request_bytes(NATURAL_EARTH_URL, timeout=60)
        fc = json.loads(raw.decode("utf-8"))

    target = args.country.strip().lower()
    feature = None
    for feat in fc.get("features", []):
        props = feat.get("properties", {})
        candidates = [props.get("ADMIN", ""), props.get("NAME", ""), props.get("NAME_EN", ""), props.get("ISO_A3", ""), props.get("ADM0_A3", "")]
        if any(c and str(c).strip().lower() == target for c in candidates):
            feature = feat
            break
    if not feature:
        print(f"ERROR: Country '{args.country}' not found in Natural Earth GeoJSON.", file=sys.stderr)
        sys.exit(1)

    geom = feature["geometry"]
    rings = []
    if geom["type"] == "Polygon":
        rings.append(geom["coordinates"][0])
    elif geom["type"] == "MultiPolygon":
        for poly in geom["coordinates"]:
            rings.append(poly[0])
    else:
        print(f"ERROR: Unsupported geometry type: {geom['type']}", file=sys.stderr)
        sys.exit(1)

    all_pts = [pt for r in rings for pt in r]
    lons = [p[0] for p in all_pts]
    lats = [p[1] for p in all_pts]
    min_lon, max_lon = min(lons), max(lons)
    min_lat, max_lat = min(lats), max(lats)
    cos_lat = math.cos(math.radians((min_lat + max_lat) / 2.0))

    raw_w = max((max_lon - min_lon) * cos_lat, 1e-6)
    raw_h = max((max_lat - min_lat), 1e-6)
    avail_w = args.width - 2 * args.padding
    avail_h = args.height - 2 * args.padding
    scale = min(avail_w / raw_w, avail_h / raw_h)
    ox = (args.width - raw_w * scale) / 2.0
    oy = (args.height - raw_h * scale) / 2.0

    def project(lon: float, lat: float):
        x = ox + (lon - min_lon) * cos_lat * scale
        y = oy + (max_lat - lat) * scale
        return round(x, 2), round(y, 2)

    paths = []
    vertex_count = 0
    for ring in rings:
        pts = [project(p[0], p[1]) for p in ring]
        vertex_count += len(pts)
        d = "M " + " L ".join(f"{x},{y}" for x, y in pts) + " Z"
        paths.append(d)

    cities_out = []
    if args.cities:
        with open(args.cities, "r", encoding="utf-8") as f:
            cities_in = json.load(f)
        for c in cities_in:
            x, y = project(float(c["lon"]), float(c["lat"]))
            item = dict(c)
            item["x"] = x
            item["y"] = y
            cities_out.append(item)

    result = {
        "country": feature["properties"].get("ADMIN", args.country),
        "source": "Natural Earth 1:50m Admin 0 Countries (Public Domain)",
        "viewBox": f"0 0 {args.width} {args.height}",
        "vertex_count": vertex_count,
        "bounds": {"min_lon": min_lon, "max_lon": max_lon, "min_lat": min_lat, "max_lat": max_lat},
        "svg_paths": paths,
        "cities": cities_out,
    }
    write_json(result, args.output)


def cmd_verify_mp4(args):
    mp4 = os.path.abspath(args.mp4)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size,bit_rate:stream=codec_name,codec_type,width,height,pix_fmt,r_frame_rate,sample_rate,channels",
        "-of", "json", mp4,
    ], text=True))

    ebur = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    loudness = [line.strip() for line in ebur.stderr.splitlines() if any(k in line for k in ("I:", "LRA:", "Peak:"))]

    dur = float(probe["format"]["duration"])
    strip_path = os.path.join(out_dir, "strip.jpg")
    thumb_path = os.path.join(out_dir, "thumb.png")
    fps_expr = f"12/{max(dur, 1.0):.3f}"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", mp4, "-vf", f"fps={fps_expr},scale=270:480:force_original_aspect_ratio=decrease,pad=270:480:(ow-iw)/2:(oh-ih)/2,tile=4x3:padding=6:margin=6:color=0x0b1020", "-frames:v", "1", strip_path],
        check=True,
    )
    thumb_t = max(0.0, dur - 1.2)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{thumb_t:.2f}", "-i", mp4, "-frames:v", "1", thumb_path],
        check=True,
    )

    write_json({
        "mp4": mp4,
        "probe": probe,
        "ebur128": loudness[-6:],
        "strip_jpg": strip_path,
        "thumb_png": thumb_path,
        "thumb_timestamp_s": round(thumb_t, 2),
    }, args.output)


def main():
    parser = argparse.ArgumentParser(description="CLI toolkit for the professional-ad-production skill.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-project", help="Scaffold a new ad project directory, intake.json, and credits.txt")
    p_init.add_argument("--dir", required=True, help="Target project directory")
    p_init.add_argument("--brand", required=True, help="Brand or app name")
    p_init.add_argument("--duration", type=float, required=True, help="Target ad duration in seconds")
    p_init.add_argument("--aspect", required=True, choices=["9:16", "16:9", "1:1", "4:5"], help="Target aspect ratio")
    p_init.add_argument("--output", required=False, help="Optional JSON summary output path")

    p_tts = sub.add_parser("gemini-tts", help="Generate voiceover via Gemini 3.8 Flash TTS (requires GEMINI_API_KEY env var)")
    p_tts.add_argument("--text", help="Verbatim script text")
    p_tts.add_argument("--text-file", help="Path to UTF-8 text file containing verbatim script")
    p_tts.add_argument("--voice", default="Charon", help="Prebuilt voice name (e.g. Charon, Puck, Kore, Sulafat)")
    p_tts.add_argument("--style", default="", help="Short delivery direction (emotion, pace, clarity)")
    p_tts.add_argument("--model", default="gemini-3.8-flash-tts", help="TTS model name")
    p_tts.add_argument("--audio-out", required=True, help="Output WAV file path")
    p_tts.add_argument("--output", required=True, help="Output JSON metadata file path")

    p_pol = sub.add_parser("polish-voice", help="Trim long silences and apply studio vocal EQ/compression")
    p_pol.add_argument("--input", required=True, help="Input voice audio file")
    p_pol.add_argument("--audio-out", required=True, help="Output polished 48kHz mono WAV path")
    p_pol.add_argument("--stop-duration", type=float, default=0.30, help="Min silence duration to trim (seconds)")
    p_pol.add_argument("--stop-silence", type=float, default=0.20, help="Remaining natural pause duration (seconds)")
    p_pol.add_argument("--atempo", type=float, default=1.0, help="Optional subtle tempo factor (e.g. 1.05)")
    p_pol.add_argument("--output", required=True, help="Output JSON metadata path")

    p_mix = sub.add_parser("mix-audio", help="Mix voice, RMS-ducked music, and SFX cues to -14 LUFS 48kHz stereo")
    p_mix.add_argument("--voice", required=True, help="Path to polished voiceover WAV")
    p_mix.add_argument("--music", help="Optional royalty-free background music path")
    p_mix.add_argument("--sfx-cues", help="Optional JSON list of {path, at, gain_db, rate, fade_out_s}")
    p_mix.add_argument("--duration", type=float, required=True, help="Master output duration in seconds")
    p_mix.add_argument("--voice-offset", type=float, default=0.05, help="Head cushion before voice starts")
    p_mix.add_argument("--voice-gain-db", type=float, default=1.5, help="Voice gain adjustment in dB")
    p_mix.add_argument("--music-start", type=float, default=0.0, help="Start offset inside music file (seconds)")
    p_mix.add_argument("--music-idle-db", type=float, default=-11.0, help="Music level during intro/outro (dB)")
    p_mix.add_argument("--music-duck-db", type=float, default=-20.5, help="Music level during speech (dB)")
    p_mix.add_argument("--music-fade-out", type=float, default=1.9, help="Outro fade duration (seconds)")
    p_mix.add_argument("--wav-out", required=True, help="Master WAV output path")
    p_mix.add_argument("--mp3-out", help="Optional MP3 preview output path")
    p_mix.add_argument("--output", required=True, help="Output JSON metadata path")

    p_map = sub.add_parser("country-map", help="Project accurate Natural Earth 1:50m country SVG border + city pins")
    p_map.add_argument("--country", required=True, help="Country name or ISO-3 code (e.g. Libya, Egypt, SAU)")
    p_map.add_argument("--geojson", help="Optional cached path to ne_50m_admin_0_countries.geojson")
    p_map.add_argument("--cities", help="Optional JSON array of {name, lon, lat, ...}")
    p_map.add_argument("--width", type=int, default=900, help="SVG viewBox width")
    p_map.add_argument("--height", type=int, default=760, help="SVG viewBox height")
    p_map.add_argument("--padding", type=int, default=48, help="SVG padding in px")
    p_map.add_argument("--output", required=True, help="Output JSON path containing svg_paths and cities")

    p_ver = sub.add_parser("verify-mp4", help="Verify rendered MP4 via ffprobe, ebur128, strip, and thumb")
    p_ver.add_argument("--mp4", required=True, help="Path to encoded MP4 file")
    p_ver.add_argument("--out-dir", required=True, help="Directory to write strip.jpg and thumb.png")
    p_ver.add_argument("--output", required=True, help="Output JSON verification report path")

    args = parser.parse_args()
    dispatch = {
        "init-project": cmd_init_project,
        "gemini-tts": cmd_gemini_tts,
        "polish-voice": cmd_polish_voice,
        "mix-audio": cmd_mix_audio,
        "country-map": cmd_country_map,
        "verify-mp4": cmd_verify_mp4,
    }
    try:
        dispatch[args.command](args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
