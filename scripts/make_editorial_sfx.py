"""Generate clean, tasteful Apple/Vox-style editorial SFX (48kHz stereo WAV)."""
import math
import os
import random
import struct
import wave

SR = 48000


def write_wav(path: str, samples_l: list[float], samples_r: list[float] | None = None) -> None:
    if samples_r is None:
        samples_r = samples_l
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for l, r in zip(samples_l, samples_r):
            lv = max(-0.98, min(0.98, l))
            rv = max(-0.98, min(0.98, r))
            buf.extend(struct.pack("<hh", int(lv * 32767), int(rv * 32767)))
        wf.writeframes(bytes(buf))


def marimba_pop(freq: float, dur: float = 0.28, amp: float = 0.42) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        # Soft woody attack (3ms) + warm exponential decay
        env = (min(1.0, t / 0.003)) * math.exp(-t * 17.5)
        # Subtle upward pitch transient on the first 12ms for tactile "pop" feel
        f_inst = freq * (1.0 + 0.06 * math.exp(-t * 140.0))
        # Fundamental + warm 4th harmonic (classic marimba resonance) + soft click
        s = (
            0.78 * math.sin(2 * math.pi * f_inst * t)
            + 0.16 * math.sin(2 * math.pi * f_inst * 3.98 * t) * math.exp(-t * 38.0)
            + 0.06 * math.sin(2 * math.pi * f_inst * 2.0 * t) * math.exp(-t * 25.0)
        )
        out.append(s * env * amp)
    return out


def soft_glide(dur: float = 0.65, amp: float = 0.24) -> tuple[list[float], list[float]]:
    """Airy low-pass filtered camera glide swoosh."""
    rng = random.Random(42)
    n = int(SR * dur)
    l_out, r_out = [], []
    lp_l = lp_r = 0.0
    lp2_l = lp2_r = 0.0
    for i in range(n):
        t = i / SR
        u = t / dur
        # Smooth bell envelope
        env = math.sin(math.pi * u) ** 1.7
        # Sweeping cutoff frequency (gentle 260 Hz -> 950 Hz -> 320 Hz)
        fc = 260.0 + 700.0 * (math.sin(math.pi * u) ** 1.3)
        alpha = min(0.45, 2 * math.pi * fc / SR)
        wl = rng.uniform(-1.0, 1.0)
        wr = rng.uniform(-1.0, 1.0)
        lp_l += alpha * (wl - lp_l)
        lp_r += alpha * (wr - lp_r)
        lp2_l += alpha * (lp_l - lp2_l)
        lp2_r += alpha * (lp_r - lp2_r)
        # Gentle sub-air body tone
        body = 0.12 * math.sin(2 * math.pi * (140.0 + 90.0 * u) * t)
        l_out.append((lp2_l * 2.4 + body) * env * amp)
        r_out.append((lp2_r * 2.4 + body) * env * amp)
    return l_out, r_out


def cascade(freqs: list[float], step_s: float, dur: float, amp: float = 0.30) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    l_out = [0.0] * n
    r_out = [0.0] * n
    for idx, f in enumerate(freqs):
        start = int(idx * step_s * SR)
        pan = -0.35 + 0.70 * (idx / max(1, len(freqs) - 1))
        gl = math.cos((pan + 1) * math.pi / 4)
        gr = math.sin((pan + 1) * math.pi / 4)
        note = marimba_pop(f, dur=0.22, amp=amp)
        for j, v in enumerate(note):
            k = start + j
            if k < n:
                l_out[k] += v * gl
                r_out[k] += v * gr
    return l_out, r_out


def warm_resolve(dur: float = 2.6, amp: float = 0.30) -> tuple[list[float], list[float]]:
    """Understated warm Rhodes/glass Cmaj9 chord resolve."""
    n = int(SR * dur)
    notes = [261.63, 329.63, 392.00, 493.88, 587.33]  # C4 E4 G4 B4 D5
    l_out = [0.0] * n
    r_out = [0.0] * n
    for idx, f in enumerate(notes):
        onset = idx * 0.032
        pan = -0.3 + 0.6 * (idx / (len(notes) - 1))
        gl = math.cos((pan + 1) * math.pi / 4)
        gr = math.sin((pan + 1) * math.pi / 4)
        for i in range(n):
            t = i / SR - onset
            if t < 0:
                continue
            env = min(1.0, t / 0.025) * math.exp(-t * 1.45)
            tone = (
                0.82 * math.sin(2 * math.pi * f * t)
                + 0.14 * math.sin(2 * math.pi * f * 2.0 * t) * math.exp(-t * 4.5)
                + 0.04 * math.sin(2 * math.pi * f * 3.0 * t) * math.exp(-t * 8.0)
            )
            v = tone * env * (amp / len(notes)) * 1.65
            l_out[i] += v * gl
            r_out[i] += v * gr
    return l_out, r_out


def build_sfx_kit(out_dir: str) -> None:
    # Pentatonic tactile pops (C5, D5, E5, G5, A5, C6)
    pop_freqs = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50]
    for i, f in enumerate(pop_freqs, 1):
        write_wav(os.path.join(out_dir, f"pop_{i}.wav"), marimba_pop(f, dur=0.26, amp=0.40))

    # Cluster pop arpeggio (5 staggered gentle pops over 0.9s)
    l_c, r_c = cascade([440.0, 523.25, 587.33, 659.25, 783.99], step_s=0.14, dur=1.1, amp=0.34)
    write_wav(os.path.join(out_dir, "cluster_pops.wav"), l_c, r_c)

    # Low cautionary pop arpeggio (slightly deeper warm wood for "Risky AF" trap)
    l_r, r_r = cascade([329.63, 293.66, 261.63, 246.94, 220.00], step_s=0.14, dur=1.1, amp=0.34)
    write_wav(os.path.join(out_dir, "trap_pops.wav"), l_r, r_r)

    # Bright rising winners arpeggio
    l_w, r_w = cascade([523.25, 587.33, 659.25, 783.99, 880.00, 1046.50], step_s=0.13, dur=1.25, amp=0.34)
    write_wav(os.path.join(out_dir, "winner_pops.wav"), l_w, r_w)

    # Airy camera glide
    l_g, r_g = soft_glide(dur=0.68, amp=0.24)
    write_wav(os.path.join(out_dir, "glide.wav"), l_g, r_g)

    # Frame 0 -> Empty stage gentle descending cascade
    desc = [880.0, 783.99, 659.25, 587.33, 523.25, 440.0, 392.0, 329.63]
    l_d, r_d = cascade(desc, step_s=0.075, dur=0.95, amp=0.24)
    write_wav(os.path.join(out_dir, "reset_cascade.wav"), l_d, r_d)

    # Finale full 50-node wave build ascending cascade
    asc = [329.63, 392.0, 440.0, 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66]
    l_a, r_a = cascade(asc, step_s=0.09, dur=1.35, amp=0.28)
    write_wav(os.path.join(out_dir, "build_cascade.wav"), l_a, r_a)

    # Warm understated chord resolve on white end card
    l_res, r_res = warm_resolve(dur=2.6, amp=0.32)
    write_wav(os.path.join(out_dir, "resolve.wav"), l_res, r_res)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate tactile 48kHz editorial SFX WAV kit.")
    parser.add_argument("--out", default="./sfx", help="Output directory for generated WAV files")
    args = parser.parse_args()
    build_sfx_kit(args.out)
    print("Generated clean editorial SFX kit in", os.path.abspath(args.out))
