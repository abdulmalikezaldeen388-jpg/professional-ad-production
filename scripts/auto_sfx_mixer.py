#!/usr/bin/env python3
"""Automated SFX peak-aligned mixer & broadcast masterer (-14 LUFS, <= -1.0 dBTP).

Implements the deterministic rules from 01_sound_decision_rules.json:
- Sound-Job Gate (omits SFX on dialogue cuts / 'none')
- 50ms RMS peak-offset alignment (start = cut - peak_offset; risers align end of climb)
- Dead-tail trim past 10% RMS with 120ms fade-out
- Smooth RMS music ducking under VO (-17.5 dB reels / -15.5 dB ads; -8.5 dB silent/outro)
- Gentle VO broadcast chain (HPF 80Hz, -2dB @ 300Hz, 3:1 compression)
- 2-pass FFmpeg loudnorm -> 48kHz stereo WAV / 192k MP3 + mono compatibility report
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import numpy as np

SR = 48000

JOB_TO_FILE = {
    "luxury_transition": ("whoosh_gold.mp3", -11.5, "peak"),
    "fast_transition":   ("whoosh_fast.mp3", -12.0, "peak"),
    "soft_enter":        ("whoosh_airy.mp3", -14.5, "peak"),
    "whoosh_soft":       ("whoosh_soft.mp3", -14.5, "peak"),
    "hook_slam":         ("impact_deep.mp3", -9.5,  "peak"),
    "impact_deep":       ("impact_deep.mp3", -9.5,  "peak"),
    "stat_land":         ("impact_soft.mp3", -12.0, "peak"),
    "pre_drop_build":    ("riser.mp3",       -12.0, "end"),
    "riser":             ("riser.mp3",       -12.0, "end"),
    "gold_shine":        ("sparkle.mp3",     -15.0, "peak"),
    "payment_success":   ("payment_ding.wav",-10.5, "peak"),
    "notification_soft": ("ping.mp3",        -13.5, "peak"),
    "task_complete":     ("chime_done.mp3",  -13.5, "peak"),
    "brand_outro":       ("logo_reveal.mp3", -9.5,  "peak"),
    "ui_pop":            ("pop_glass.mp3",   -14.0, "peak"),
    "playful_pop":       ("pop.mp3",         -13.5, "peak"),
    "ui_click":          ("click_ui.wav",    -14.5, "peak"),
    "phone_tap":         ("tap.wav",         -14.5, "peak"),
    "card_swipe":        ("swipe_ui.mp3",    -14.0, "peak"),
    "book_page":         ("page_turn.mp3",   -12.5, "peak"),
    "counter_tick":      ("tick_soft.mp3",   -18.0, "peak"),
}

SILENT_JOBS = {"none", "silence", "dialogue_cut", "normal_cut", "skip"}


def decode_stereo(path, extra_af=None, duration=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if extra_af:
        cmd += ["-af", extra_af]
    if duration is not None:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    if not raw:
        return np.zeros((0, 2), dtype=np.float32)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def measure_peak_and_trim(stereo, win_ms=50, hop_ms=10):
    mono = stereo.mean(axis=1)
    win = max(1, int(SR * win_ms / 1000))
    hop = max(1, int(SR * hop_ms / 1000))
    if len(mono) < win:
        return 0.0, len(mono) / SR, float(np.max(np.abs(mono)) + 1e-12)
    # Vectorized cumulative-sum sliding RMS
    sq = mono.astype(np.float64) ** 2
    cs = np.concatenate(([0.0], np.cumsum(sq)))
    starts = np.arange(0, len(mono) - win + 1, hop)
    rms = np.sqrt((cs[starts + win] - cs[starts]) / win)
    pk_i = int(np.argmax(rms))
    pk_val = float(rms[pk_i]) + 1e-12
    above = np.where(rms >= 0.10 * pk_val)[0]
    above_after = above[above >= pk_i]
    tail_i = int(above_after[-1]) if len(above_after) else pk_i
    peak_offset_sec = (pk_i * hop) / SR
    trim_end_sec = min(len(mono) / SR, (tail_i * hop + win) / SR)
    return peak_offset_sec, trim_end_sec, float(np.max(np.abs(stereo)) + 1e-12)


def db_to_lin(db):
    return float(10.0 ** (db / 20.0))


def apply_fade(seg, fade_in_ms=8, fade_out_ms=120):
    out = seg.copy()
    n = len(out)
    fi = min(n // 2, int(SR * fade_in_ms / 1000))
    fo = min(n // 2, int(SR * fade_out_ms / 1000))
    if fi > 1:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        out[-fo:] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fo, dtype=np.float32))))[:, None]
    return out


def build_duck_envelope(vo_stereo, n_samples, under_db, open_db, smooth_ms=180):
    env = np.full(n_samples, db_to_lin(open_db), dtype=np.float32)
    if vo_stereo is None or len(vo_stereo) == 0:
        return env
    hop = int(SR * 0.02)
    mono = vo_stereo.mean(axis=1)
    n_blocks = max(1, (n_samples + hop - 1) // hop)
    active = np.zeros(n_blocks, dtype=np.float32)
    for b in range(n_blocks):
        s, e = b * hop, min(len(mono), (b + 1) * hop)
        if e > s:
            r = float(np.sqrt(np.mean(mono[s:e] ** 2)))
            if r > 0.015:
                active[b] = 1.0
    # Hold VO activity ~260ms so music never pumps between syllables
    hold = max(1, int(0.26 / 0.02))
    held = np.zeros_like(active)
    for b in range(n_blocks):
        if active[b] > 0.5:
            held[max(0, b - 2):min(n_blocks, b + hold)] = 1.0
    under_lin = db_to_lin(under_db)
    open_lin = db_to_lin(open_db)
    target_b = open_lin + (under_lin - open_lin) * held
    k_len = max(3, int((smooth_ms / 1000.0) / 0.02))
    if k_len % 2 == 0:
        k_len += 1
    kernel = np.hanning(k_len).astype(np.float32)
    kernel /= kernel.sum()
    smooth_b = np.convolve(np.pad(target_b, k_len // 2, mode="edge"), kernel, mode="valid")
    idx = np.linspace(0, n_blocks - 1, n_samples)
    return np.interp(idx, np.arange(n_blocks), smooth_b).astype(np.float32)


def measure_ebur128(path):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True
    )
    txt = r.stderr
    def grab(pat):
        m = re.findall(pat, txt)
        return float(m[-1]) if m else None
    return {
        "integrated_lufs": grab(r'I:\s*([-\d.]+)\s*LUFS'),
        "lra_lu": grab(r'LRA:\s*([-\d.]+)\s*LU'),
        "true_peak_dbtp": grab(r'Peak:\s*([-\d.]+)\s*dBFS'),
    }


def mono_correlation(stereo):
    l, r = stereo[:, 0].astype(np.float64), stereo[:, 1].astype(np.float64)
    denom = np.sqrt(np.sum(l * l) * np.sum(r * r))
    if denom < 1e-12:
        return 1.0
    return round(float(np.sum(l * r) / denom), 3)


def loudnorm_two_pass(in_wav, out_wav, out_mp3=None, target_i=-14.0, target_tp=-1.0, target_lra=7.0):
    af_m = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", in_wav, "-af", af_m, "-f", "null", "-"],
        capture_output=True, text=True
    )
    m = re.search(r'\{\s*"input_i".*?\}', r.stderr, re.S)
    if m:
        stats = json.loads(m.group(0))
        af_apply = (
            f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
            f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
            f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
            f":offset={stats['target_offset']}:linear=true:print_format=summary"
        )
    else:
        af_apply = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", in_wav, "-af", af_apply, "-ar", str(SR), "-ac", "2", out_wav],
        check=True
    )
    if out_mp3:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", out_wav, "-c:a", "libmp3lame", "-b:a", "192k", "-ar", str(SR), out_mp3],
            check=True
        )


def main():
    ap = argparse.ArgumentParser(description="Auto SFX peak-aligned mixer (-14 LUFS / -1.0 dBTP)")
    ap.add_argument("--cues", required=True, help="Path to cues JSON list")
    ap.add_argument("--duration", type=float, required=True, help="Target mix duration in seconds")
    ap.add_argument("--mode", choices=["ads", "reels"], default="ads")
    ap.add_argument("--sfx-dir", default="/home/antigravity/خامات/03_أصوات_ومؤثرات_SFX/مختارات_سريعة")
    ap.add_argument("--voice", default=None, help="Optional voiceover file")
    ap.add_argument("--music", default=None, help="Optional background music bed")
    ap.add_argument("--music-under-db", type=float, default=None)
    ap.add_argument("--music-open-db", type=float, default=None)
    ap.add_argument("--out-wav", required=True)
    ap.add_argument("--out-mp3", default=None)
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    n_samples = int(round(args.duration * SR))
    mix = np.zeros((n_samples, 2), dtype=np.float32)

    # 1) Voiceover bus (anchor reference)
    vo = None
    vo_peak_ref = 0.70
    if args.voice and os.path.isfile(args.voice):
        vo_af = "highpass=f=80,equalizer=f=300:width_type=o:width=1.2:g=-2,acompressor=threshold=-18dB:ratio=3:attack=8:release=80:makeup=2"
        vo = decode_stereo(args.voice, extra_af=vo_af, duration=args.duration)
        if len(vo) > 0:
            cur_pk = float(np.max(np.abs(vo)) + 1e-12)
            vo = vo * (vo_peak_ref / cur_pk)
            ln = min(n_samples, len(vo))
            mix[:ln] += vo[:ln]

    # 2) Music bed bus with RMS ducking
    if args.music and os.path.isfile(args.music):
        mus_af = "highpass=f=50,treble=g=-2.5:f=9500"
        if vo is not None:
            mus_af += ",equalizer=f=2400:width_type=o:width=1.5:g=-2"
        mus = decode_stereo(args.music, extra_af=mus_af)
        if len(mus) > 0:
            # Normalize bed peak before gain envelope
            mus = mus / float(np.max(np.abs(mus)) + 1e-12) * vo_peak_ref
            # Loop cleanly if shorter than target duration
            if len(mus) < n_samples:
                reps = (n_samples + len(mus) - 1) // len(mus)
                mus = np.tile(mus, (reps, 1))
            mus = mus[:n_samples]
            under_db = args.music_under_db if args.music_under_db is not None else (-17.5 if args.mode == "reels" else -15.5)
            open_db = args.music_open_db if args.music_open_db is not None else (-9.0 if args.mode == "reels" else -7.5)
            env = build_duck_envelope(vo, n_samples, under_db=under_db, open_db=open_db)
            mus = apply_fade(mus * env[:, None], fade_in_ms=60, fade_out_ms=600)
            mix += mus

    # 3) SFX bus with Sound-Job Gate + waveform peak alignment
    cues = json.load(open(args.cues, encoding="utf-8"))
    placed = []
    skipped = []
    sfx_cache = {}
    for idx, cue in enumerate(cues):
        t_cut = float(cue.get("time", 0.0))
        job = str(cue.get("job", "")).strip().lower()
        explicit_file = cue.get("file")

        if not explicit_file and (job in SILENT_JOBS or not job):
            skipped.append({"index": idx, "time": t_cut, "job": job or "empty", "reason": "Sound-Job Gate: SILENCE_NO_SFX"})
            continue

        if explicit_file:
            fpath = explicit_file if os.path.isabs(explicit_file) else os.path.join(args.sfx_dir, explicit_file)
            def_gain, def_align = -12.0, "peak"
        elif job in JOB_TO_FILE:
            fname, def_gain, def_align = JOB_TO_FILE[job]
            fpath = os.path.join(args.sfx_dir, fname)
        else:
            skipped.append({"index": idx, "time": t_cut, "job": job, "reason": "unknown_job_mapping"})
            continue

        if not os.path.isfile(fpath):
            skipped.append({"index": idx, "time": t_cut, "job": job, "file": fpath, "reason": "file_not_found"})
            continue

        if fpath not in sfx_cache:
            seg = decode_stereo(fpath)
            pk_off, trim_end, pk_amp = measure_peak_and_trim(seg)
            sfx_cache[fpath] = (seg, pk_off, trim_end, pk_amp)
        seg, pk_off, trim_end, pk_amp = sfx_cache[fpath]

        align_mode = cue.get("align", def_align)
        gain_db = float(cue.get("gain_db", def_gain))
        trim_s = min(len(seg) / SR, float(cue.get("max_dur_sec", trim_end)))
        seg_t = seg[:max(1, int(round(trim_s * SR)))]
        seg_t = apply_fade(seg_t, fade_in_ms=6, fade_out_ms=120)
        # Scale relative to VO reference amplitude
        seg_t = seg_t * (vo_peak_ref / pk_amp) * db_to_lin(gain_db)

        anchor_sec = trim_s if align_mode == "end" else pk_off
        start_sec = t_cut - anchor_sec
        src_skip = 0
        if start_sec < 0.0:
            src_skip = int(round(-start_sec * SR))
            start_sec = 0.0
        dst_start = int(round(start_sec * SR))
        if src_skip < len(seg_t) and dst_start < n_samples:
            chunk = seg_t[src_skip:]
            copy_len = min(len(chunk), n_samples - dst_start)
            mix[dst_start:dst_start + copy_len] += chunk[:copy_len]

        placed.append({
            "index": idx,
            "job": job or os.path.basename(fpath),
            "file": os.path.basename(fpath),
            "cut_time_sec": round(t_cut, 3),
            "align": align_mode,
            "peak_offset_sec": round(pk_off, 3),
            "placed_start_sec": round(start_sec, 3),
            "trimmed_dur_sec": round(trim_s, 3),
            "gain_db": gain_db,
        })

    # Pre-normalize safety headroom (-3 dBFS) before FFmpeg 2-pass loudnorm
    mx = float(np.max(np.abs(mix)) + 1e-12)
    if mx > 0.707:
        mix = mix * (0.707 / mx)

    os.makedirs(os.path.dirname(os.path.abspath(args.out_wav)), exist_ok=True)
    if args.out_mp3:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_mp3)), exist_ok=True)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        pre_wav = tf.name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", pre_wav],
            input=mix.astype(np.float32).tobytes(),
            check=True,
        )
        loudnorm_two_pass(pre_wav, args.out_wav, args.out_mp3)
    finally:
        if os.path.exists(pre_wav):
            os.remove(pre_wav)

    final_stereo = decode_stereo(args.out_wav)
    stats = measure_ebur128(args.out_wav)
    report = {
        "mode": args.mode,
        "duration_sec": args.duration,
        "sample_rate_hz": SR,
        "out_wav": args.out_wav,
        "out_mp3": args.out_mp3,
        "loudness": stats,
        "mono_correlation": mono_correlation(final_stereo) if len(final_stereo) else None,
        "placed_cues_count": len(placed),
        "skipped_cues_count": len(skipped),
        "placed_cues": placed,
        "skipped_cues": skipped,
    }
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        open(args.report, "w", encoding="utf-8").write(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
