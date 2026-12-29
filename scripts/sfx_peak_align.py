#!/usr/bin/env python3
"""Measure true waveform peak offset (50ms RMS window) so AI places SFX peaks on the cut frame."""
import subprocess, sys, json, numpy as np

def analyze(path, sr=16000, win_ms=50, hop_ms=10):
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    )
    x = np.frombuffer(raw, dtype=np.float32)
    win = max(1, int(sr * win_ms / 1000))
    hop = max(1, int(sr * hop_ms / 1000))
    if len(x) < win:
        return {"file": path, "duration_sec": len(x)/sr, "peak_offset_sec": 0.0, "trim_end_sec": len(x)/sr}
    rms = np.array([np.sqrt(np.mean(x[i:i+win]**2)) for i in range(0, len(x)-win+1, hop)])
    pk_i = int(np.argmax(rms))
    pk_val = float(rms[pk_i]) + 1e-12
    tail_idx = pk_i
    for j in range(pk_i, len(rms)):
        if rms[j] >= 0.10 * pk_val:
            tail_idx = j
    return {
        "file": path,
        "duration_sec": round(len(x) / sr, 3),
        "peak_offset_sec": round(pk_i * hop / sr, 3),
        "peak_frames_30fps": round(pk_i * hop / sr * 30),
        "trim_end_sec": round(min(len(x) / sr, (tail_idx * hop + win) / sr), 3),
        "placement_formula": "sfx_start_sec = cut_time_sec - peak_offset_sec"
    }

if __name__ == "__main__":
    out = [analyze(p) for p in sys.argv[1:]]
    print(json.dumps(out if len(out) > 1 else out[0], indent=2, ensure_ascii=False))
