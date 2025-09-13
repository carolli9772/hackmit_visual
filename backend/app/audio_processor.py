import os, math, tempfile, numpy as np
from moviepy.editor import VideoClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFilter
import librosa
import librosa.display
from typing import List, Dict, Any
from datetime import timedelta

# --- color palettes for keys (12 tonics) --- simple example palettes
KEY_PALETTES = {
    "C": [["#0f172a","#1e293b","#7c3aed","#a78bfa","#ffffff"],
          ["#021124","#0b3a52","#0f766e","#34d399","#f0f9ff"]],
    "C#": [["#0b1220","#1f2937","#ef4444","#fca5a5","#ffffff"]],
    "D": [["#020617","#064e3b","#10b981","#a7f3d0","#ffffff"]],
    # ... fill others or reuse
}

TONIC_NAMES = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]

def estimate_key(y, sr):
    # simple heuristic: mean chroma -> largest index = tonic
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    mean_chroma = np.mean(chroma, axis=1)
    tonic_idx = int(np.argmax(mean_chroma))
    tonic = TONIC_NAMES[tonic_idx]
    # naive mode detection: compare energy of major vs minor templates (Krumhansl)
    # for hackathon, we'll assume major
    mode = "major"
    return f"{tonic} {mode}"

def detect_beats_and_onsets(y, sr):
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beats, sr=sr)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr)
    onset_times = librosa.frames_to_time(onset_frames, sr=sr)
    # RMS and centroids over short frames
    hop_length = 512
    frame_centroid = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop_length)[0]
    frame_rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
    frame_times = librosa.frames_to_time(np.arange(len(frame_rms)), sr=sr, hop_length=hop_length)
    return {
        "tempo": tempo,
        "beat_times": beat_times,
        "onset_times": onset_times,
        "frame_times": frame_times,
        "frame_centroid": frame_centroid,
        "frame_rms": frame_rms
    }

def detect_instrument_events(y, sr):
    # Very simple "instrument detection" heuristics:
    # - high-frequency onsets -> "tinkling"/"bells"
    # - strong low-frequency energy bouts -> "bass hits"
    S = np.abs(librosa.stft(y, n_fft=2048))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    # get energy in bands
    high_idx = np.where(freqs > 4000)[0]
    low_idx = np.where(freqs < 200)[0]
    band_energy_high = np.mean(S[high_idx, :], axis=0) if len(high_idx)>0 else np.zeros(S.shape[1])
    band_energy_low = np.mean(S[low_idx, :], axis=0) if len(low_idx)>0 else np.zeros(S.shape[1])
    times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr)
    # threshold peaks
    high_thresh = np.mean(band_energy_high) + 1.5*np.std(band_energy_high)
    low_thresh  = np.mean(band_energy_low) + 1.2*np.std(band_energy_low)
    high_events = times[band_energy_high > high_thresh]
    low_events = times[band_energy_low > low_thresh]
    return {"high_events": high_events.tolist(), "low_events": low_events.tolist()}

def choose_palette_for_key(key_str):
    tonic = key_str.split()[0]
    palettes = KEY_PALETTES.get(tonic, list(KEY_PALETTES.values())[0])
    # pick one randomly
    import random
    return random.choice(palettes)

def generate_wallpaper_video(audio_path: str, out_path: str, title="synesthesia", fps=30):
    """
    Loads audio, extracts features, then renders a video where:
    - main shape pulses at tempo
    - sharpness depends on spectral centroid
    - saturation depends on RMS
    - small embellishments appear at high-frequency events
    """
    # load audio
    y, sr = librosa.load(audio_path, sr=22050, mono=True)
    duration = librosa.get_duration(y=y, sr=sr)
    analysis = detect_beats_and_onsets(y, sr)
    inst = detect_instrument_events(y, sr)
    key = estimate_key(y, sr)
    palette = choose_palette_for_key(key)

    # normalize feature arrays to 0..1
    centroid = analysis["frame_centroid"]
    rms = analysis["frame_rms"]
    # avoid zero-divide
    if centroid.max() - centroid.min() > 1e-6:
        centroid_norm = (centroid - centroid.min()) / (centroid.max() - centroid.min())
    else:
        centroid_norm = np.zeros_like(centroid)
    if rms.max() - rms.min() > 1e-6:
        rms_norm = (rms - rms.min()) / (rms.max() - rms.min())
    else:
        rms_norm = np.zeros_like(rms)

    frame_times = analysis["frame_times"]

    # helper to sample centroid/rms at time t
    def sample_feature(t, times, arr, default=0.0):
        idx = np.searchsorted(times, t) - 1
        if idx < 0: idx = 0
        if idx >= len(arr): idx = len(arr) - 1
        return float(arr[idx])

    W, H = 1080, 1920  # vertical wallpaper default (phone)
    base_bg = tuple(int(palette[0].lstrip("#")[i:i+2], 16) for i in (0,2,4))
    accent = tuple(int(palette[-1].lstrip("#")[i:i+2], 16) for i in (0,2,4))

    beat_times = analysis["beat_times"]
    # create a beat envelope function (attenuated Gaussian at beats)
    def beat_envelope(t):
        # take nearest beat
        if len(beat_times) == 0:
            return 0.0
        idx = np.searchsorted(beat_times, t) - 1
        idx = max(0, min(idx, len(beat_times)-1))
        b = beat_times[idx]
        dt = abs(t - b)
        # gaussian falloff - control sigma relative to tempo (rough)
        sigma = 0.12
        return math.exp(- (dt*dt) / (2*sigma*sigma))

    # precompute embellishment times
    twinkles = inst["high_events"][:200]  # limit
    bass_hits = inst["low_events"][:200]

    from PIL import ImageFont
    # MoviePy frame generator
    def make_frame(t):
        # base image
        img = Image.new("RGB", (W, H), base_bg)
        draw = ImageDraw.Draw(img)

        # sample features
        c = sample_feature(t, frame_times, centroid_norm)
        r = sample_feature(t, frame_times, rms_norm)

        # main radius modulated by beat + rms
        base_radius = int(min(W, H) * 0.28)
        pulse = beat_envelope(t) * (0.35 + 0.65 * r)
        radius = int(base_radius * (1.0 + 0.6 * pulse))

        # shape sharpness: centroid -> polygon sides (higher = more corners)
        sides = int(3 + c * 9)  # 3..12 sides
        # draw center polygon approximated as circle with mask for softness
        center = (W//2, H//2 - 150)
        # create a circular gradient/shape
        shape = Image.new("RGBA", img.size, (0,0,0,0))
        sd = ImageDraw.Draw(shape)
        # color modulation by rms: interpolate between palette[1] and palette[-1]
        col_low = tuple(int(palette[1].lstrip("#")[i:i+2], 16) for i in (0,2,4))
        col_high = tuple(int(palette[2].lstrip("#")[i:i+2], 16) for i in (0,2,4)) if len(palette)>2 else accent
        fill_col = tuple(int(col_low[i] * (1-r) + col_high[i]*r) for i in range(3))
        # draw ellipse as base
        sd.ellipse((center[0]-radius, center[1]-radius, center[0]+radius, center[1]+radius), fill=fill_col+(230,))

        # apply softness based on centroid (higher centroid -> sharper -> less blur)
        blur_amount = max(0, 18 - int(c * 18))
        if blur_amount > 0:
            shape = shape.filter(ImageFilter.GaussianBlur(radius=blur_amount))

        img.paste(shape, (0,0), shape)

        # small embellishments: twinkles (high events)
        for te in twinkles:
            dt = abs(t - te)
            if dt < 0.08:
                # draw small star near random positions around center
                rng = int((te*1000) % 300)  # deterministic-ish pseudo-random
                angle = (rng % 360) * math.pi/180
                dist = 0.5 * radius + ((rng%100)/100)*radius
                x = int(center[0] + math.cos(angle)*dist)
                y = int(center[1] + math.sin(angle)*dist)
                size = int(4 + (1 - dt/0.08) * 14)
                draw.ellipse((x-size, y-size, x+size, y+size), fill=(255,255,255, int(255*(1-dt/0.08))))

        # bass hits -> subtle radial rings
        for bh in bass_hits:
            dt = t - bh
            if 0 <= dt < 0.5:
                ring_radius = int(radius * (1.0 + dt*2.0))
                thickness = int(3 + (1 - dt/0.5)*8)
                draw.ellipse((center[0]-ring_radius, center[1]-ring_radius, center[0]+ring_radius, center[1]+ring_radius),
                             outline=accent, width=thickness)

        # small decorative corner shapes (static)
        corner_size = 80
        draw.rectangle((40, H - 40 - corner_size, 40 + corner_size, H - 40), fill=palette[3] if len(palette)>3 else "#ffffff")

        return np.array(img)

    # build video clip
    clip = VideoClip(make_frame, duration=duration)
    # attach audio
    audio = AudioFileClip(audio_path)
    clip = clip.set_audio(audio)
    # write file
    # ensure dir exists
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    clip.write_videofile(out_path, fps=fps, codec="libx264", audio_codec="aac", temp_audiofile=out_path + ".temp_audio.m4a", remove_temp=True, threads=4)
    return out_path