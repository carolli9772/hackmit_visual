import os, math, tempfile, numpy as np
from moviepy.editor import VideoClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFilter
import librosa, scipy.signal
import librosa.display
from typing import List, Dict, Any
from datetime import timedelta
import subprocess, os

# --- color palettes for keys (12 tonics) --- simple example palettes
KEY_PALETTES = {
    "C": [["#0f172a","#1e293b","#7c3aed","#a78bfa","#ffffff"],
          ["#021124","#0b3a52","#0f766e","#34d399","#f0f9ff"]],
    "C#": [["#0b1220","#1f2937","#ef4444","#fca5a5","#ffffff"]],
    "D": [["#020617","#064e3b","#10b981","#a7f3d0","#ffffff"]],
    # ... fill others or reuse
}

TONIC_NAMES = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]

def ensure_wav(audio_path):
    """
    Convert audio to a temporary WAV file for MoviePy compatibility.
    """
    wav_path = os.path.splitext(audio_path)[0] + "_temp.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", audio_path, "-ac", "2", "-ar", "44100", wav_path
    ], check=True)
    return wav_path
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
    Loads audio, extracts features, then renders a video with synced audio.
    """
    # --- STEP 1: load audio for analysis (librosa) ---
    y, sr = librosa.load(audio_path, sr=22050, mono=True)

    # Split audio into harmonic (melody/chords) and percussive (drums) layers
    y_harmonic, y_percussive = librosa.effects.hpss(y)

    # Treat harmonic as "background music"
    analysis_bg = detect_beats_and_onsets(y_harmonic, sr)
    bg_rms = analysis_bg["frame_rms"]
    bg_frame_times = analysis_bg["frame_times"]

    # Normalize background energy
    bg_rms_norm = (bg_rms - bg_rms.min()) / (bg_rms.max() - bg_rms.min() + 1e-6)

    # (Optional) You can also use y_percussive to drive drum stripes/flashes
    analysis_drums = detect_beats_and_onsets(y_percussive, sr)
    drum_rms = analysis_drums["frame_rms"]
    drum_frame_times = analysis_drums["frame_times"]
    drum_rms_norm = (drum_rms - drum_rms.min()) / (drum_rms.max() - drum_rms.min() + 1e-6)

    # Detect beats and onsets
    analysis = detect_beats_and_onsets(y, sr)
    inst = detect_instrument_events(y, sr)
    key = estimate_key(y, sr)
    palette = choose_palette_for_key(key)

    # normalize feature arrays
    centroid = analysis["frame_centroid"]
    rms = analysis["frame_rms"]

    centroid_norm = (centroid - centroid.min()) / (centroid.max() - centroid.min() + 1e-6)
    rms_norm = (rms - rms.min()) / (rms.max() - rms.min() + 1e-6)
    frame_times = analysis["frame_times"]

    # --- STEP 2: load audio for MoviePy (convert if needed) ---
    wav_path = ensure_wav(audio_path)
    audio = AudioFileClip(wav_path)
    duration = audio.duration

    # helper to sample centroid/rms at time t
    def sample_feature(t, times, arr, default=0.0):
        idx = np.searchsorted(times, t) - 1
        if idx < 0: idx = 0
        if idx >= len(arr): idx = len(arr) - 1
        return float(arr[idx])

    W, H = 1440, 1440  # more square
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
        # base image (square canvas)
        img = Image.new("RGB", (W, H), base_bg)
        draw = ImageDraw.Draw(img)

        # sample features
        c = sample_feature(t, frame_times, centroid_norm)
        r = sample_feature(t, frame_times, rms_norm)
        bg = sample_feature(t, bg_frame_times, bg_rms_norm) if "bg_frame_times" in globals() else 0

        # main radius modulated by beat + rms
        base_radius = int(min(W, H) * 0.25)
        pulse = beat_envelope(t) * (0.35 + 0.65 * r)
        radius = int(base_radius * (1.0 + 0.6 * pulse))

        # center in the middle of the square
        center = (W // 2, H // 2)

        # --- Foreground main shape ---
        shape = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shape)
        col_low = tuple(int(palette[1].lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
        col_high = tuple(int(palette[2].lstrip("#")[i:i+2], 16) for i in (0, 2, 4)) if len(palette) > 2 else accent
        fill_col = tuple(int(col_low[i] * (1-r) + col_high[i] * r) for i in range(3))
        sd.ellipse(
            (center[0]-radius, center[1]-radius, center[0]+radius, center[1]+radius),
            fill=fill_col + (230,)
        )
        blur_amount = max(0, 18 - int(c * 18))
        if blur_amount > 0:
            shape = shape.filter(ImageFilter.GaussianBlur(radius=blur_amount))
        img.paste(shape, (0, 0), shape)

        # --- Background harmonic layer: pinker circle ---
        if bg > 0.3:
            bg_radius = int(base_radius * (1.3 + 0.5 * bg))
            pink = (255, 105, 180)  # hot pink
            draw.ellipse(
                (center[0]-bg_radius, center[1]-bg_radius, center[0]+bg_radius, center[1]+bg_radius),
                outline=pink,
                width=6
            )

        # --- Twinkles (high events) ---
        for te in twinkles:
            dt = abs(t - te)
            if dt < 0.08:
                rng = int((te * 1000) % 300)
                angle = (rng % 360) * math.pi / 180
                dist = 0.5 * radius + ((rng % 100) / 100) * radius
                x = int(center[0] + math.cos(angle) * dist)
                y = int(center[1] + math.sin(angle) * dist)
                size = int(4 + (1 - dt / 0.08) * 14)
                draw.ellipse(
                    (x-size, y-size, x+size, y+size),
                    fill=(255, 255, 255, int(255 * (1 - dt / 0.08)))
                )

        # --- Bass hits: radial rings ---
        for bh in bass_hits:
            dt = t - bh
            if 0 <= dt < 0.5:
                ring_radius = int(radius * (1.0 + dt * 2.0))
                thickness = int(3 + (1 - dt / 0.5) * 8)
                draw.ellipse(
                    (center[0]-ring_radius, center[1]-ring_radius,
                    center[0]+ring_radius, center[1]+ring_radius),
                    outline=accent,
                    width=thickness
                )

        # --- Extra visuals ---
        # High centroid -> polygons
        if c > 0.7:
            poly_sides = 6 if c < 0.85 else 8
            poly_radius = int(80 + 120 * r)
            poly_center = (W // 2, H // 2 + int(H * 0.3))  # place below main shape
            vertices = [
                (poly_center[0] + poly_radius * math.cos(2 * math.pi * i / poly_sides),
                poly_center[1] + poly_radius * math.sin(2 * math.pi * i / poly_sides))
                for i in range(poly_sides)
            ]
            draw.polygon(vertices, outline=accent, fill=None, width=4)

        # Bass energy -> waves at the bottom
        if r > 0.5 and any(abs(t - bh) < 0.2 for bh in bass_hits):
            for j in range(3):
                wave_y = H - 150 - j * 40
                for x in range(0, W, 20):
                    offset = int(20 * math.sin(0.05 * x + 10 * t + j))
                    draw.line(
                        [(x, wave_y+offset), (x+20, wave_y+offset)],
                        fill=col_high,
                        width=3
                    )

        # --- Static corner decoration ---
        corner_size = 80
        draw.rectangle(
            (40, 40, 40+corner_size, 40+corner_size),
            fill=palette[3] if len(palette) > 3 else "#ffffff"
        )
        draw.rectangle(
            (W-40-corner_size, H-40-corner_size, W-40, H-40),
            fill=palette[3] if len(palette) > 3 else "#ffffff"
        )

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