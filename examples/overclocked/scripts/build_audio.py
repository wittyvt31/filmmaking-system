"""Deterministic audio & voiceover synthesis for OVERCLOCKED teaser trailer."""

from __future__ import annotations

import math
import os
import random
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"


def write_stereo_wav(path: Path, left: np.ndarray, right: np.ndarray | None = None) -> None:
    if right is None:
        right = left
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6))
    if peak > 0.96:
        scale = 0.96 / peak
        left = left * scale
        right = right * scale
    interleaved = np.empty((left.size + right.size,), dtype=np.float32)
    interleaved[0::2] = left
    interleaved[1::2] = right
    pcm = np.clip(interleaved * 32767.0, -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def one_pole_lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = np.empty_like(x)
    prev = 0.0
    for i in range(x.size):
        prev += alpha * (float(x[i]) - prev)
        out[i] = prev
    return out


def env_fade(length: int, attack_s: float, release_s: float) -> np.ndarray:
    e = np.ones(length, dtype=np.float32)
    atk = min(length, max(1, int(attack_s * SR)))
    rel = min(length, max(1, int(release_s * SR)))
    e[:atk] *= np.linspace(0.0, 1.0, atk, dtype=np.float32)
    e[-rel:] *= np.linspace(1.0, 0.0, rel, dtype=np.float32)
    return e


def build_ambience_bed() -> Path:
    """0.0s - 18.0s master score/ambience bed (hurricane cooling fans -> vocal synth -> silence)."""
    dur = 18.0
    n = int(dur * SR)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(4201)

    # 1. Cooling fan hurricane hum (0.0 - 12.2s): brownian/filtered rumble + dual detuned 58Hz hum
    noise = rng.normal(0.0, 1.0, n).astype(np.float32)
    # Spectral fan air bed
    fan_air = np.cumsum(noise) * 0.008
    fan_air = fan_air - np.convolve(fan_air, np.ones(1200, dtype=np.float32) / 1200.0, mode="same")
    fan_mod = 0.72 + 0.28 * np.sin(2.0 * math.pi * 0.24 * t)
    fan_tone = (
        0.16 * np.sin(2.0 * math.pi * 58.0 * t)
        + 0.08 * np.sin(2.0 * math.pi * 116.3 * t + 0.6)
        + 0.04 * np.sin(2.0 * math.pi * 174.0 * t + 1.2)
    )
    act1_env = np.where(t < 6.2, 1.0, np.where(t < 7.53, 1.0 - 0.35 * ((t - 6.2) / 1.33), 0.0))
    # Fade in smoothly over 0.4s
    act1_env *= np.clip(t / 0.4, 0.0, 1.0)
    # Drop completely during 2-frame black cut around 7.533s..7.600s
    act1_env *= np.where((t >= 7.52) & (t <= 7.60), 0.0, 1.0)

    bed_l = (fan_air * fan_mod * 0.52 + fan_tone * 0.45) * act1_env
    bed_r = (np.roll(fan_air, 193) * fan_mod * 0.52 + fan_tone * 0.45) * act1_env

    # 2. Eerie resonant vocal-like synth chord swell (7.60s - 12.1s): D2, A2, F3, A3, E4
    chord_freqs = [73.42, 110.0, 174.61, 220.0, 329.63]
    chord_l = np.zeros(n, dtype=np.float32)
    chord_r = np.zeros(n, dtype=np.float32)
    mask2 = (t >= 7.60) & (t <= 12.15)
    t2 = t[mask2] - 7.60
    sw = np.clip(t2 / 1.2, 0.0, 1.0) * np.clip((4.55 - t2) / 0.55, 0.0, 1.0)
    for idx, f in enumerate(chord_freqs):
        # Rich vocal-formant-like harmonic stack (fundamental + 2nd + 3rd formant resonance)
        det = 1.0 + (idx - 2) * 0.0022
        vibrato = 1.0 + 0.0025 * np.sin(2.0 * math.pi * (4.1 + 0.3 * idx) * t2)
        phase = 2.0 * math.pi * f * det * vibrato * t2
        voice = (
            0.55 * np.sin(phase)
            + 0.28 * np.sin(2.0 * phase + 0.3)
            + 0.14 * np.sin(3.0 * phase + 0.7)
            + 0.06 * np.sin(5.0 * phase)
        )
        pan = 0.5 + 0.25 * math.sin(idx * 1.4)
        chord_l[mask2] += voice * sw * 0.14 * (1.1 - pan)
        chord_r[mask2] += voice * sw * 0.14 * (0.1 + pan)

    # 3. Low tense void room tone under Act III eye (12.0s - 16.12s)
    mask3 = (t >= 12.0) & (t <= 16.13)
    t3 = t[mask3] - 12.0
    env3 = np.clip(t3 / 0.3, 0.0, 1.0) * np.where(t[mask3] > 16.10, 0.0, 1.0)
    void_sub = 0.11 * np.sin(2.0 * math.pi * 46.0 * t3) + 0.03 * rng.normal(0.0, 1.0, t3.size).astype(np.float32) * 0.15
    chord_l[mask3] += void_sub * env3
    chord_r[mask3] += void_sub * env3

    out_path = AUDIO_DIR / "overclocked-bed.wav"
    write_stereo_wav(out_path, bed_l + chord_l, bed_r + chord_r)
    return out_path


def build_sfx_track() -> Path:
    """Crisp relay clicks, ECU key press, deafening shockwave thud, heartbeat->HDD morph, and synth sting."""
    dur = 18.0
    n = int(dur * SR)
    sfx_l = np.zeros(n, dtype=np.float32)
    sfx_r = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(777)

    def add_at(time_s: float, mono: np.ndarray, pan: float = 0.5, gain: float = 1.0):
        idx = int(time_s * SR)
        end = min(n, idx + mono.size)
        if idx < n and end > idx:
            seg = mono[: end - idx] * gain
            sfx_l[idx:end] += seg * math.cos(pan * math.pi * 0.5)
            sfx_r[idx:end] += seg * math.sin(pan * math.pi * 0.5)

    # 1. Crisp electrical relay clicks during Act I (0.0 - 6.0s)
    relay_times = [0.65, 1.28, 2.05, 2.82, 3.60, 4.18, 4.82, 5.42, 5.80]
    for i, rt in enumerate(relay_times):
        m = int(0.045 * SR)
        tt = np.arange(m, dtype=np.float32) / SR
        click = (
            np.sin(2.0 * math.pi * 2450.0 * tt) * np.exp(-tt * 220.0) * 0.55
            + np.sin(2.0 * math.pi * 4900.0 * tt) * np.exp(-tt * 340.0) * 0.35
            + rng.normal(0.0, 0.25, m).astype(np.float32) * np.exp(-tt * 280.0)
        )
        add_at(rt, click, pan=0.35 if i % 2 == 0 else 0.65, gain=0.45)

    # 2. ECU tactile illuminated keystroke click at t = 7.13s (frame 214)
    m = int(0.09 * SR)
    tt = np.arange(m, dtype=np.float32) / SR
    key_click = (
        np.sin(2.0 * math.pi * 180.0 * tt) * np.exp(-tt * 75.0) * 0.65
        + np.sin(2.0 * math.pi * 3200.0 * tt) * np.exp(-tt * 210.0) * 0.50
        + rng.normal(0.0, 0.35, m).astype(np.float32) * np.exp(-tt * 260.0)
    )
    add_at(7.13, key_click, pan=0.5, gain=0.75)

    # 3. Deafening sub-bass shockwave THUD at t = 7.60s (frame 228)
    m = int(1.8 * SR)
    tt = np.arange(m, dtype=np.float32) / SR
    freq_sweep = 40.0 + 130.0 * np.exp(-tt * 22.0)
    phase = 2.0 * math.pi * np.cumsum(freq_sweep) / SR
    sub_thud = np.tanh(np.sin(phase) * 2.2) * np.exp(-tt * 2.4)
    impact_snap = rng.normal(0.0, 1.0, m).astype(np.float32) * np.exp(-tt * 38.0) * 0.55
    add_at(7.60, sub_thud * 0.92 + impact_snap, pan=0.5, gain=0.98)

    # 4. Act III (12.0s - 16.0s): Erratic human heartbeat morphing into cold mechanical hard drive clicks
    # First 6 beats are organic lub-dub slowing + tightening into mechanical metallic clicks
    beat_spec = [
        # (time_s, mechanical_mix 0..1, gain)
        (12.12, 0.0, 0.78),
        (12.30, 0.05, 0.55),
        (12.82, 0.12, 0.80),
        (13.02, 0.22, 0.58),
        (13.58, 0.42, 0.75),
        (13.84, 0.62, 0.58),
        (14.32, 0.82, 0.62),
        (14.68, 0.92, 0.58),
        (15.04, 1.0, 0.56),
        (15.38, 1.0, 0.54),
        (15.72, 1.0, 0.52),
        (16.00, 1.0, 0.48),
    ]
    for bt, mech, gn in beat_spec:
        mb = int(0.18 * SR)
        tb = np.arange(mb, dtype=np.float32) / SR
        hb = np.sin(2.0 * math.pi * (48.0 + 35.0 * np.exp(-tb * 40.0)) * tb) * np.exp(-tb * 22.0)
        hdd = (
            np.sin(2.0 * math.pi * 2900.0 * tb) * np.exp(-tb * 260.0) * 0.6
            + np.sin(2.0 * math.pi * 5400.0 * tb) * np.exp(-tb * 350.0) * 0.45
            + rng.normal(0.0, 0.35, mb).astype(np.float32) * np.exp(-tb * 320.0)
        )
        wave_mix = (1.0 - mech) * hb + mech * hdd
        add_at(bt, wave_mix, pan=0.5, gain=gn)

    # 5. Smash Cut Synth Sting at t = 16.133s (frame 484), cutting abruptly to DEAD SILENCE at 16.65s
    ms = int(0.52 * SR)
    ts = np.arange(ms, dtype=np.float32) / SR
    sting_raw = (
        0.5 * np.sin(2.0 * math.pi * 146.83 * ts)
        + 0.45 * np.sin(2.0 * math.pi * 293.66 * ts)
        + 0.35 * np.sin(2.0 * math.pi * 622.25 * ts)  # tritone tension
        + 0.25 * np.sin(2.0 * math.pi * 1244.5 * ts)
        + 0.20 * rng.normal(0.0, 1.0, ms).astype(np.float32)
    )
    sting_env = np.exp(-ts * 4.5) * env_fade(ms, 0.003, 0.015)
    add_at(16.133, sting_raw * sting_env, pan=0.5, gain=0.88)

    out_path = AUDIO_DIR / "overclocked-sfx.wav"
    write_stereo_wav(out_path, sfx_l, sfx_r)
    return out_path


def synth_sapi(text: str, voice_match: str, rate: int, raw_wav: Path) -> None:
    raw_wav.parent.mkdir(parents=True, exist_ok=True)
    ps_script = f"""
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice = $synth.GetInstalledVoices() | Where-Object {{ $_.VoiceInfo.Name -like '*{voice_match}*' }} | Select-Object -First 1
if ($voice) {{ $synth.SelectVoice($voice.VoiceInfo.Name) }}
$synth.Rate = {rate}
$synth.Volume = 100
$synth.SetOutputToWaveFile('{str(raw_wav)}')
$synth.Speak('{text.replace("'", "''")}')
$synth.Dispose()
"""
    subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        check=True,
        capture_output=True,
        text=True,
    )


def build_voiceovers() -> dict[str, tuple[Path, float]]:
    """Generate processed Julian + AI voiceovers and return path + exact duration in seconds."""
    results: dict[str, tuple[Path, float]] = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)

        # 1. Julian V.O. 1 (Dry, close, intense)
        j1_raw = tmp_dir / "julian1_raw.wav"
        j1_out = AUDIO_DIR / "vo-julian-1.wav"
        synth_sapi(
            "They built gods out of silicon. And kept them in cages.",
            "David",
            1,
            j1_raw,
        )
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(j1_raw),
                "-af",
                "silenceremove=start_periods=1:start_threshold=-45dB,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "aresample=48000,asetrate=48000*0.92,aresample=48000,atempo=1.18,"
                "highpass=f=90,equalizer=f=220:t=q:w=1.2:g=3,equalizer=f=3200:t=q:w=1.4:g=2,"
                "acompressor=threshold=-16dB:ratio=3:attack=5:release=60,volume=1.6,pan=stereo|c0=c0|c1=c0",
                str(j1_out),
            ],
            check=True,
        )

        # 2. AI Voice (Layered, calm, echoing)
        ai_raw = tmp_dir / "ai_raw.wav"
        ai_out = AUDIO_DIR / "vo-ai.wav"
        synth_sapi(
            "The diseases are cured, Julian. One variable remains flawed. The architect.",
            "Zira",
            2,
            ai_raw,
        )
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(ai_raw),
                "-filter_complex",
                "[0:a]silenceremove=start_periods=1:start_threshold=-45dB,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "aresample=48000,atempo=1.18,asplit=2[main][low];"
                "[low]asetrate=48000*0.86,aresample=48000,atempo=1.163,volume=0.44[sub];"
                "[main][sub]amix=inputs=2:duration=longest:normalize=0,"
                "highpass=f=120,aecho=0.82:0.78:42|95:0.35|0.18,volume=1.7,pan=stereo|c0=c0|c1=c0[out]",
                "-map", "[out]", str(ai_out),
            ],
            check=True,
        )

        # 3. Julian V.O. 2 (Quiet whisper: "What am I?")
        j2_raw = tmp_dir / "julian2_raw.wav"
        j2_out = AUDIO_DIR / "vo-julian-2.wav"
        synth_sapi("What am I?", "David", 0, j2_raw)
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(j2_raw),
                "-af",
                "silenceremove=start_periods=1:start_threshold=-45dB,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "aresample=48000,asetrate=48000*0.95,aresample=48000,atempo=1.08,"
                "highpass=f=360,lowpass=f=4800,equalizer=f=2200:t=q:w=1.0:g=4,"
                "aecho=0.8:0.8:25:0.25,volume=0.98,pan=stereo|c0=c0|c1=c0",
                str(j2_out),
            ],
            check=True,
        )

        for key, p in [("julian1", j1_out), ("ai", ai_out), ("julian2", j2_out)]:
            probe = subprocess.run(
                [
                    "ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "default=nw=1:nk=1", str(p),
                ],
                check=True, capture_output=True, text=True,
            )
            results[key] = (p, float(probe.stdout.strip()))
    return results


if __name__ == "__main__":
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    bed = build_ambience_bed()
    sfx = build_sfx_track()
    vos = build_voiceovers()
    print("Generated:", bed, sfx)
    for k, (p, d) in vos.items():
        print(f"  {k}: {p} ({d:.3f}s, {math.ceil(d * 30)} frames)")
