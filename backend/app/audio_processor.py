import os, math, tempfile, numpy as np
from moviepy.editor import VideoClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFilter
import librosa, scipy.signal
import librosa.display
from typing import List, Dict, Any, Callable
from datetime import timedelta
from tqdm import tqdm
import subprocess
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading

# --- color palettes for keys (12 tonics) --- 
KEY_PALETTES = {
    "CM": [["#fff6b1","#fae9b3","#dcfaff","#f1ebff","#e9ffe1"],
          ["#dda0dd","#faf0e6","#fff8dc","#b0e0e6","#dbf9f4"], 
          ["#f6c289","#f5cda1","#f6d089","#f6df89","#fbf8c5"], 
          ["#ffffff","#fdffe3","#c7fff8","#b3cfff","#aaacff"]],
    "GM": [["#5fa554","#74cd81","#9fc998","#79a088","#648060"],
          ["#ce7e00","#38761d","#b0db9d","#fff2e5","#f8eecf"], 
          ["#e5c9ab","#f2e7db","#6e7c63","#3e4935","#785633"], 
          ["#eedfc2","#ffd287","#b05b52","#5a4135","#837e60"]],
    "DM": [["#ffd289","#fcc200","#cba034","#fdb414","#fecc4b"],
          ["#f4bb02","#f1bf50","#ffd1ad","#f4ade8","#e95891"],
          ["#ffdda1","#ffd151","#f8c537","#edb230","#e77728"],
          ["#faf9e3","#f9f8d3","#f9f9f0","#f1c931","#dcb830"]],
    "AM": [["#ffd2d2","#ffecb0","#ffdac7","#fffcbd","#ffb98a"],
          ["#f87ec0","#f698a1","#f5b382","#f3cd62","#f1e743"],
          ["#ffe9e9","#ffdfd2","#ffd2b0","#fff1ab","#ffb684"],
          ["#efdb10","#f8de7e","#ffe5b4","#ffdab9","#ffc3a0"]],
    "EM": [["#73f1f1","#a8e5e8","#3364b4","#10b4d3","#69fddd"],
          ["#66eebb","#66eed3","#66eeec","#66dcee","#66b7ee"],
          ["#89f5c6","#83f8d1","#6ff9bd","#89f5e2","#79f7cc"],
          ["#64efe9","#bbdbe5","#4175ec","#41a1ec","#546da7"]],
    "BM": [["#eff3f3","#eaf6f6","#daecec","#cadcdc","#bef5f5"],
          ["#d0d1d5","#dfdfe6","#e1e6e8","#cdcbd1","#b8bcc8"],
          ["#a9c9da","#50575c","#f1f5f7","#2e4057","#484d55"],
          ["#bcd4de","#a5ccd1","#a0b9bf","#9dacb2","#949ba0"]],
    "F#M": [["#dbcfe5","#66576d","#210732","#9b83a5","#dec4f6"],
          ["#ffc7fd","#f98ce5","#d09fdc","#eda2e9","#f496d1"],
          ["#eb84cc","#df57bc","#a03e99","#67256a","#381f33"],
          ["#841683","#da4fe0","#fcb3ff","#ee62a3","#cf0d6a"]],
    "C#M": [["#610a0a","#53222c","#490f0f","#3f1b24","#6d2d2d"],
          ["#a36675","#822f43","#75192f","#6b1429","#4a0e1d"],
          ["#1e0904","#511503","#7e1b03","#7c4f36","#ebc39e"],
          ["#ff8070","#ff5c54","#621616","#a30b18","#e30019"]],
    "AbM": [["#572d14","#602e10","#6a2d0f","#7a2a10","#990c0c"],
          ["#4f0d0d","#602525","#723d3d","#4d2020","#3a0808"],
          ["#455554","#433334","#422224","#411114","#400004"],
          ["#7b3f00","#5a2e1f","#a0522d","#3b1e0d","#c68642"]],
    "EbM": [["#bc1a1a","#d62424","#a32917","#c32a20","#d60b0b"],
          ["#e8142b","#b03030","#cc7f49","#6e3b3b","#440909"],
          ["#f99290","#ff0400","#dc120f","#c60300","#900200"],
          ["#b87750","#c52c1a","#d7321e","#bf986d","#ba0012"]],
    "BbM": [["#eccc7c","#de984e","#dc8b30","#d57c31","#d96527"],
          ["#eea41c","#f5ad33","#eeb151","#eeb662","#ffc867"],
          ["#dc907f","#d99247","#dd7911","#884510","#6a223f"],
          ["#fff8e7","#ffcc33","#e1a95f","#ed872d","#9c7c38"]],
    "FM": [["#b7e4ba","#95d59d","#74c691","#52b776","#40915d"],
          ["#d7feff","#9af4d7","#a9e4ea","#afeeee","#b0e0e6"],
          ["#e0f5ea","#ccf7ed","#baf6e8","#fcfbed","#f5f4e3"],
          ["#c6e2ff","#83dbee","#88abf6","#c6e2ff","#99cae4"]],
    "Am": [["#091625","#234458","#45687d","#7ea3b8","#b8dcee"],
          ["#7d9fb5","#b7c2c8","#dde5ea","#dccbbf","#3e4f61"],
          ["#828081","#beb4aa","#808080","#beb4aa","#aab9c0"],
          ["#948a8b","#b5aea4","#adb3bc","#a8aeb8","#84797d"]],
    "Em": [["#191970","#002395","#00416a","#1560bd","#5d76cb"],
          ["#021f3f","#023167","#50627b","#627e7c","#524939"],
          ["#05161a","#072e33","#0c7075","#0f9690","#6da5c0"],
          ["#021744","#039a75","#1b344b","#005b70","#030000"]],
    "Bm": [["#000000","#2c2236","#584e62","#847a8e","#b0a6ba"],
          ["#28273b","#371f34","#261329","#293047","#18263d"],
          ["#8d5ec1","#4c225c","#5b546e","#322f3b","#1b191f"],
          ["#2c2236","#544054","#404054","#847a8e","#808080"]],
    "F#m": [["#293f53","#25384a","#233342","#222f3c","#1f2a34"],
          ["#121212","#1e1e2e","#0a0a0a","#030303","#3d3d5c"],
          ["#374252","#455271","#58678a","#64749a","#7a8bb3"],
          ["#0d141b","#0f1922","#14222f","#7493af","#abbfd2"]],
    "C#m": [["#2f123d","#3a0516","#5d000d","#88000f","#a10420"],
          ["#710000","#ae0000","#ff0000","#ae0100","#810000"],
          ["#d01212","#c70211","#e40f18","#9c0315","#d01212"],
          ["#650000","#b80000","#ff0000","#ff6767","#ff9797"]],
    "G#m": [["#5e009d","#72008a","#73006c","#540025","#430000"],
          ["#360010","#320020","#21001f","#1c0026","#010d1e"],
          ["#1e0404","#210939","#331254","#4a2173","#602f92"],
          ["#8d5ec1","#4c225c","#5b546e","#322f3b","#1b191f"]],
    "D#m": [["#2f334c","#555c67","#6f7387","#a3a3a5","#5b5a61"],
          ["#274053","#1b3850","#0b2943","#050932","#161a29"],
          ["#a1a8b3","#717d8e","#425168","#2b3c55","#132642"],
          ["#535662","#6d727d","#7e8390","#969ca8","#aeb1bc"]],
    "A#m": [["#946a6a","#775151","#603434","#461e1e","#2a0c0c"],
          ["#2f021b","#330000","#230a13","#001a1a","#000000"],
          ["#5c262f","#7c5158","#ad9297","#37161c","#491e25"],
          ["#830909","#5e0404","#3e0303","#220101","#000000"]],
    "Dm": [["#3c1518","#69140e","#a44200","#d58936","#f2f3ae"],
          ["#d5957a","#cf8565","#a36460","#705057","#503943"],
          ["#be9b7b","#f6e5dd","#753d28","#edd6c3","#e2a89a"],
          ["#c16b32","#af4f16","#a1400d","#963b1d","#8d3006"]],
    "Gm": [["#d7be69","#a47e4f","#5c6b28","#424a26","#2a3019"],
          ["#5f725d","#2e4b36","#353a31","#4f473b","#312e28"],
          ["#af9659","#d0c897","#8f782a","#938439","#726324"],
          ["#ccaa20","#ffe366","#9dd385","#70945f","#43573a"]],
    "Cm": [["#4e5d6c","#889bae","#b1c5d9","#e2dcc8","#c26868"],
          ["#6e6a7c","#842e40","#d8dadc","#3c2235","#9b7a92"],
          ["#db2416","#d5c9c0","#3d332d","#9b9496","#dbcfc5"],
          ["#ffffff","#fbf7f2","#696969","#506986","#928C8C"]],
    "Fm": [["#231709","#7b6b46","#716042","#7f7b6f","#201e13"],
          ["#71748a","#7f7b6f","#3d2513","#5d684f","#54422b"],
          ["#6e5c54","#3d332d","#372c29","#584e49","#4b3f3a"],
          ["#0f200b","#062805","#27311b","#1d3d0f","#172d16"]]

}

TONIC_NAMES = ["CM", "GM", "DM", "AM", "EM", "BM", "F#M", "C#M", "AbM", "BbM", "EbM", "FM", "Am", "Em", "Bm", "F#m", "C#m", "G#m", "A#m", "Dm", "Gm", "Cm", "Fm"]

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
    # Krumhansl-Schmuckler key-finding algorithm
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    mean_chroma = np.mean(chroma, axis=1)

    # Krumhansl-Schmuckler key profiles (normalized)
    major_profile = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor_profile = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

    # Normalize profiles
    major_profile = major_profile / np.sum(major_profile)
    minor_profile = minor_profile / np.sum(minor_profile)

    # Test all 24 keys (12 major + 12 minor)
    key_correlations = []

    for tonic in range(12):
        # Rotate chroma to test this tonic
        rotated_chroma = np.roll(mean_chroma, -tonic)
        # Normalize chroma
        if np.sum(rotated_chroma) > 0:
            rotated_chroma = rotated_chroma / np.sum(rotated_chroma)

        # Calculate correlation with major profile
        major_corr = np.corrcoef(rotated_chroma, major_profile)[0, 1]
        if np.isnan(major_corr):
            major_corr = 0

        # Calculate correlation with minor profile
        minor_corr = np.corrcoef(rotated_chroma, minor_profile)[0, 1]
        if np.isnan(minor_corr):
            minor_corr = 0

        key_correlations.append((tonic, 'M', major_corr))
        key_correlations.append((tonic, 'm', minor_corr))

    # Find best matching key
    best_key = max(key_correlations, key=lambda x: x[2])
    tonic_idx, mode_suffix, correlation = best_key

    # Get tonic name and add mode suffix
    key_name = TONIC_NAMES[tonic_idx].replace('M', '').replace('m', '') + mode_suffix

    return key_name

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
    # - vocal range energy -> "vocals"
    S = np.abs(librosa.stft(y, n_fft=2048))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    # get energy in bands
    high_idx = np.where(freqs > 4000)[0]
    low_idx = np.where(freqs < 200)[0]
    vocal_idx = np.where((freqs >= 200) & (freqs <= 2000))[0]  # vocal range roughly 200-2000 Hz

    band_energy_high = np.mean(S[high_idx, :], axis=0) if len(high_idx)>0 else np.zeros(S.shape[1])
    band_energy_low = np.mean(S[low_idx, :], axis=0) if len(low_idx)>0 else np.zeros(S.shape[1])
    band_energy_vocal = np.mean(S[vocal_idx, :], axis=0) if len(vocal_idx)>0 else np.zeros(S.shape[1])

    times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr)
    # threshold peaks
    high_thresh = np.mean(band_energy_high) + 1.5*np.std(band_energy_high)
    low_thresh  = np.mean(band_energy_low) + 1.2*np.std(band_energy_low)
    vocal_thresh = np.mean(band_energy_vocal) + 1.0*np.std(band_energy_vocal)

    high_events = times[band_energy_high > high_thresh]
    low_events = times[band_energy_low > low_thresh]
    vocal_events = times[band_energy_vocal > vocal_thresh]

    return {"high_events": high_events.tolist(), "low_events": low_events.tolist(), "vocal_events": vocal_events.tolist()}

def detect_harmonic_changes(y, sr):
    """
    Detect significant harmonic changes (chord progressions) using chromagram analysis.
    These represent moments where the harmonic content shifts significantly.
    """
    # Extract chromagram (pitch class profile over time)
    hop_length = 1024
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop_length)

    # Compute frame times
    times = librosa.frames_to_time(np.arange(chroma.shape[1]), sr=sr, hop_length=hop_length)

    # Calculate harmonic change by comparing consecutive chroma vectors
    harmonic_changes = []
    window_size = 3  # Compare across 3 frames for stability

    for i in range(window_size, len(times) - window_size):
        # Compare current window with previous window
        curr_chroma = np.mean(chroma[:, i-window_size:i+window_size], axis=1)
        prev_chroma = np.mean(chroma[:, i-2*window_size:i-window_size], axis=1)

        # Normalize both vectors
        if np.sum(curr_chroma) > 0:
            curr_chroma = curr_chroma / np.sum(curr_chroma)
        if np.sum(prev_chroma) > 0:
            prev_chroma = prev_chroma / np.sum(prev_chroma)

        # Calculate cosine distance (1 - cosine similarity)
        dot_product = np.dot(curr_chroma, prev_chroma)
        magnitude_product = np.linalg.norm(curr_chroma) * np.linalg.norm(prev_chroma)

        if magnitude_product > 0:
            cosine_similarity = dot_product / magnitude_product
            harmonic_distance = 1 - cosine_similarity
        else:
            harmonic_distance = 0

        harmonic_changes.append(harmonic_distance)

    # Convert to numpy array and find peaks
    harmonic_changes = np.array(harmonic_changes)
    valid_times = times[window_size:len(times) - window_size]

    # Find significant harmonic changes
    threshold = np.mean(harmonic_changes) + 1.0 * np.std(harmonic_changes)
    peak_indices = scipy.signal.find_peaks(harmonic_changes, height=threshold, distance=int(sr/hop_length))[0]

    harmonic_events = valid_times[peak_indices]

    return harmonic_events.tolist()

def parallel_audio_analysis(y, sr):
    """
    Run all audio analysis functions in parallel for significant speedup.
    """
    results = {}

    def analyze_beats_and_onsets():
        results['beats_onsets'] = detect_beats_and_onsets(y, sr)

    def analyze_instruments():
        results['instruments'] = detect_instrument_events(y, sr)

    def analyze_harmonics():
        results['harmonics'] = detect_harmonic_changes(y, sr)

    def analyze_key():
        results['key'] = estimate_key(y, sr)

    def analyze_hpss():
        y_harmonic, y_percussive = librosa.effects.hpss(y)

        # Analyze both layers in parallel
        bg_analysis = detect_beats_and_onsets(y_harmonic, sr)
        drum_analysis = detect_beats_and_onsets(y_percussive, sr)

        results['hpss'] = {
            'y_harmonic': y_harmonic,
            'y_percussive': y_percussive,
            'bg_analysis': bg_analysis,
            'drum_analysis': drum_analysis
        }

    # Run all analysis functions in parallel
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(analyze_beats_and_onsets),
            executor.submit(analyze_instruments),
            executor.submit(analyze_harmonics),
            executor.submit(analyze_key),
            executor.submit(analyze_hpss)
        ]

        # Wait for all to complete
        for future in futures:
            future.result()

    return results

def choose_palette_for_key(key_str):
    tonic = key_str.split()[0]
    palettes = KEY_PALETTES.get(tonic, list(KEY_PALETTES.values())[0])
    # pick one randomly
    import random
    return random.choice(palettes)

def generate_wallpaper_video(audio_path: str, out_path: str, title="synesthesia", fps=24, progress_callback: Callable[[float], None] = None):
    """
    Loads audio, extracts features, then renders a video with synced audio.
    """
    # --- STEP 1: load audio for analysis (librosa) ---
    y, sr = librosa.load(audio_path, sr=22050, mono=True)

    # Progress update for analysis phase
    if progress_callback:
        progress_callback(0.1)  # 10% - loaded audio

    # --- PARALLEL ANALYSIS PHASE ---
    print("Running parallel audio analysis...")
    parallel_results = parallel_audio_analysis(y, sr)

    # Extract results
    analysis = parallel_results['beats_onsets']
    inst = parallel_results['instruments']
    harmonic_events = parallel_results['harmonics']
    key = parallel_results['key']
    hpss_data = parallel_results['hpss']

    # Extract HPSS data
    y_harmonic = hpss_data['y_harmonic']
    y_percussive = hpss_data['y_percussive']
    analysis_bg = hpss_data['bg_analysis']
    analysis_drums = hpss_data['drum_analysis']

    bg_rms = analysis_bg["frame_rms"]
    bg_frame_times = analysis_bg["frame_times"]
    bg_rms_norm = (bg_rms - bg_rms.min()) / (bg_rms.max() - bg_rms.min() + 1e-6)

    drum_rms = analysis_drums["frame_rms"]
    drum_frame_times = analysis_drums["frame_times"]
    drum_rms_norm = (drum_rms - drum_rms.min()) / (drum_rms.max() - drum_rms.min() + 1e-6)

    palette = choose_palette_for_key(key)

    # Progress update after analysis
    if progress_callback:
        progress_callback(0.3)  # 30% - completed analysis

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

    W, H = 720, 900  # slightly rectangular to accommodate full circle animation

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

    # precompute embellishment times - no artificial limit needed
    twinkles = inst["high_events"]
    bass_hits = inst["low_events"]
    vocal_events = inst["vocal_events"]
    print(f"Using {len(twinkles)} twinkle events, {len(bass_hits)} bass hit events, {len(vocal_events)} vocal events, and {len(harmonic_events)} harmonic change events")

    from PIL import ImageFont

    # Pre-compute expensive operations and palette colors
    total_frames = int(duration * fps)
    frame_progress = 0

    # Pre-compute all palette colors for faster access during rendering
    palette_colors = []
    for color_hex in palette:
        rgb = tuple(int(color_hex.lstrip("#")[i:i+2], 16) for i in (0,2,4))
        palette_colors.append(rgb)

    # Pre-compute base colors for performance
    base_bg = palette_colors[0]
    accent = palette_colors[-1]

    # MoviePy frame generator
    def make_frame(t):
        nonlocal frame_progress
        frame_progress += 1
        if progress_callback and frame_progress % 10 == 0:  # Update every 10 frames
            # Map frame progress from 30% to 90% (analysis was 0-30%, leave 10% for final processing)
            frame_completion = frame_progress / total_frames
            overall_progress = 0.3 + (frame_completion * 0.6)  # 30% + (frame_progress * 60%)
            progress_callback(overall_progress)
        # sample features
        c = sample_feature(t, frame_times, centroid_norm)
        r = sample_feature(t, frame_times, rms_norm)
        bg = sample_feature(t, bg_frame_times, bg_rms_norm)

        # base image with black background
        img = Image.new("RGB", (W, H), (0, 0, 0))
        draw = ImageDraw.Draw(img)

        # main radius modulated by beat + rms
        base_radius = int(min(W, H) * 0.25)
        pulse = beat_envelope(t) * (0.35 + 0.65 * r)
        radius = int(base_radius * (1.0 + 0.6 * pulse))

        # shape sharpness: centroid -> polygon sides (higher = more corners)
        sides = int(3 + c * 9)  # 3..12 sides
        # draw center polygon approximated as circle with mask for softness
        center = (W//2, H//2)
        # create a circular gradient/shape
        shape = Image.new("RGBA", img.size, (0,0,0,0))
        sd = ImageDraw.Draw(shape)
        # color modulation: use spectral centroid to select from full palette
        # map centroid (0-1) to palette index, ensuring full range usage
        palette_idx = c * (len(palette) - 1)  # scale to full palette range
        idx1 = int(palette_idx)
        idx2 = min(idx1 + 1, len(palette) - 1)
        blend = palette_idx - idx1

        col_low = palette_colors[idx1]
        col_high = palette_colors[idx2]

        # use RMS for color intensity mixing
        fill_col = tuple(int(col_low[i] * (1-blend) + col_high[i] * blend) for i in range(3))
        # draw ellipse as base
        sd.ellipse((center[0]-radius, center[1]-radius, center[0]+radius, center[1]+radius), fill=fill_col+(230,))

        # apply softness based on centroid (optimized blur)
        blur_amount = max(0, 12 - int(c * 12))  # Reduced max blur for performance
        if blur_amount > 2:  # Skip very light blur for performance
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
                # draw small star near random positions around center
                rng = int((te*1000) % 300)  # deterministic-ish pseudo-random
                angle = (rng % 360) * math.pi/180
                dist = 0.5 * radius + ((rng%100)/100)*radius
                x = int(center[0] + math.cos(angle)*dist)
                y = int(center[1] + math.sin(angle)*dist)
                size = int(4 + (1 - dt/0.08) * 14)

                # randomized color from palette
                color_idx = int((te * 47) % len(palette_colors))  # deterministic random palette selection
                twinkle_color = palette_colors[color_idx]
                alpha = int(255*(1-dt/0.08))

                draw.ellipse((x-size, y-size, x+size, y+size), fill=twinkle_color + (alpha,))

        # --- Bass hits: radial rings ---
        for bh in bass_hits:
            dt = t - bh
            if 0 <= dt < 0.5:
                ring_radius = int(radius * (1.0 + dt*2.0))
                thickness = int(3 + (1 - dt/0.5)*8)

                # randomized color from palette
                color_idx = int((bh * 73) % len(palette_colors))  # deterministic random palette selection
                ring_color = palette_colors[color_idx]

                draw.ellipse((center[0]-ring_radius, center[1]-ring_radius, center[0]+ring_radius, center[1]+ring_radius),
                             outline=ring_color, width=thickness)

        # vocal events -> thick flowing disc rings
        for ve in vocal_events:
            dt = t - ve
            if 0 <= dt < 3.0:  # longer duration for flowing effect
                # smooth expanding rings
                ring_radius = int(radius * 0.8 + dt * 150)  # start closer, expand faster

                # very thick disc-like rings that fade out - some extra thick
                # randomize thickness for variety
                thickness_multiplier = 1.0 + (int((ve * 17) % 100) / 100) * 2.0  # 1.0 to 3.0x multiplier
                max_thickness = int(40 * thickness_multiplier)  # 40px to 120px
                thickness_fade = max(0, 1.0 - dt/3.0)  # fade over 3 seconds
                thickness = int(max_thickness * thickness_fade)

                if thickness > 2:  # only draw if thick enough to see
                    # randomized color from palette with transparency
                    color_idx = int((ve * 113) % len(palette_colors))  # deterministic random palette selection
                    ring_color = palette_colors[color_idx]

                    # add transparency based on time
                    alpha = int(128 * thickness_fade)  # semi-transparent, fading

                    # create thick ring by drawing filled circles (outer - inner)
                    outer_radius = ring_radius + thickness//2
                    inner_radius = max(0, ring_radius - thickness//2)

                    # create a separate shape for the ring with transparency
                    ring_shape = Image.new("RGBA", img.size, (0,0,0,0))
                    ring_draw = ImageDraw.Draw(ring_shape)

                    # draw outer circle
                    ring_draw.ellipse((center[0]-outer_radius, center[1]-outer_radius,
                                     center[0]+outer_radius, center[1]+outer_radius),
                                    fill=ring_color + (alpha,))

                    # cut out inner circle (create donut shape)
                    if inner_radius > 0:
                        ring_draw.ellipse((center[0]-inner_radius, center[1]-inner_radius,
                                         center[0]+inner_radius, center[1]+inner_radius),
                                        fill=(0,0,0,0))

                    # paste the ring onto main image
                    img.paste(ring_shape, (0,0), ring_shape)

        # --- Harmonic changes: broad wavy curves ---
        def draw_wavy_curve(width, height, color, alpha, angle, wave_amplitude, wave_frequency, thickness):
            """Draw a broad, translucent wavy curve across the entire frame"""
            curve_shape = Image.new("RGBA", (width, height), (0,0,0,0))
            curve_draw = ImageDraw.Draw(curve_shape)

            # Generate wavy curve points
            points_top = []
            points_bottom = []

            # Extend beyond frame to handle rotation
            extended_width = int(width * 1.5)
            for x in range(-extended_width//4, extended_width):
                # Create smooth sine wave
                wave_y = wave_amplitude * math.sin(wave_frequency * x * 2 * math.pi / width)

                # Base y position (center of frame)
                base_y = height // 2

                # Top and bottom of the thick curve
                y_top = base_y + wave_y - thickness // 2
                y_bottom = base_y + wave_y + thickness // 2

                points_top.append((x, y_top))
                points_bottom.append((x, y_bottom))

            # Create polygon by combining top and reversed bottom points
            all_points = points_top + points_bottom[::-1]
            curve_draw.polygon(all_points, fill=color + (alpha,))

            # Apply rotation if needed
            if abs(angle) > 1:  # Only rotate if angle is significant
                curve_shape = curve_shape.rotate(angle, expand=False, fillcolor=(0,0,0,0))

            return curve_shape

        for he in harmonic_events:
            dt = t - he
            if 0 <= dt < 3.5:  # 3.5 second duration, same as before
                # Slow fade in and out over the full duration
                fade_progress = dt / 3.5

                if fade_progress < 0.3:  # Fade in over first 30%
                    alpha_factor = fade_progress / 0.3
                elif fade_progress > 0.7:  # Fade out over last 30%
                    alpha_factor = (1.0 - fade_progress) / 0.3
                else:  # Sustain in middle 40%
                    alpha_factor = 1.0

                # Very low opacity for subtle effect
                alpha = int(60 * alpha_factor)  # Much lower than hexagons (max 60 vs 180)

                if alpha > 8:  # Only draw if visible enough
                    # Deterministic pseudo-random parameters for this event
                    rng = int((he * 1337) % 10000)

                    # Random angle relative to x-axis (-30 to +30 degrees)
                    angle = ((rng % 60) - 30)

                    # Wave parameters for variety
                    wave_amplitude = 30 + (rng % 40)  # 30-70px wave height
                    wave_frequency = 1.5 + ((rng % 200) / 100)  # 1.5-3.5 cycles across frame

                    # Very thick curve with area - up to 1/3 of frame height
                    max_thickness = H // 3  # 1/3 of frame height (300px for 900px frame)
                    thickness = max_thickness // 2 + (rng % (max_thickness // 2))  # 150-300px thickness

                    # Color selection from palette
                    color_idx = int((he * 199) % len(palette_colors))
                    curve_color = palette_colors[color_idx]

                    # Draw the wavy curve
                    curve_shape = draw_wavy_curve(W, H, curve_color, alpha, angle,
                                                 wave_amplitude, wave_frequency, thickness)
                    img.paste(curve_shape, (0,0), curve_shape)

        return np.array(img)



    # build video clip
    clip = VideoClip(make_frame, duration=duration)
    # attach audio
    audio = AudioFileClip(audio_path)
    # ensure audio and video durations match
    audio_duration = audio.duration
    print(f"Video duration: {duration}, Audio duration: {audio_duration}")

    if abs(audio_duration - duration) > 0.1:  # More than 0.1 second difference
        print(f"Duration mismatch detected, trimming to shorter duration")
        min_duration = min(duration, audio_duration)
        clip = clip.subclip(0, min_duration)
        audio = audio.subclip(0, min_duration)

    clip = clip.set_audio(audio)

    # Debug audio attachment
    print(f"Audio info - fps: {audio.fps}, duration: {audio.duration}, channels: {getattr(audio, 'nchannels', 'unknown')}")
    print(f"Video clip has audio: {clip.audio is not None}")

    # write file
    # ensure dir exists
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    # No progress logger - let frontend handle animation
    logger = None

    # Common audio issues and solutions:
    # 1. Audio file format incompatible - ensure AAC encoding
    # 2. Audio duration mismatch - already handled above
    # 3. Missing ffmpeg - but would cause other errors
    # 4. Corrupted audio file
    # 5. Browser doesn't support the container format

    clip.write_videofile(out_path,
                        fps=fps,
                        codec="libx264",
                        audio_codec="aac",  # Force AAC for better compatibility
                        temp_audiofile=out_path + ".temp_audio.m4a",
                        remove_temp=True,
                        threads=4,
                        logger=logger,
                        preset='ultrafast',
                        audio_bitrate='128k')  # Explicit audio bitrate

    # Final progress update
    if progress_callback:
        progress_callback(1.0)  # 100% complete

    return out_path