import os, math, tempfile, numpy as np
from moviepy.editor import VideoClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFilter
import librosa
import librosa.display
from typing import List, Dict, Any
from datetime import timedelta
from sqlmodel import SQLModel  # ADD THIS MISSING IMPORT
import logging

# --- color palettes for keys (12 tonics) --- simple example palettes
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
    
    # ... fill others or reuse
}

TONIC_NAMES = ["CM", "GM", "DM", "AM", "EM", "BM", "F#M", "C#M", "AbM", "BbM", "EbM", "FM", "Am", "Em", "Bm", "F#m", "C#m", "G#m", "A#m", "Dm", "Gm", "Cm", "Fm"]

def estimate_key(y, sr):
    try:
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        mean_chroma = np.mean(chroma, axis=1)
        tonic_idx = int(np.argmax(mean_chroma))
        tonic = TONIC_NAMES[tonic_idx]
        mode = "major"
        return f"{tonic} {mode}"
    except Exception as e:
        logging.error(f"Key estimation failed: {e}")
        return "C major"  # fallback

def detect_beats_and_onsets(y, sr):
    try:
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beats, sr=sr)
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr)
        onset_times = librosa.frames_to_time(onset_frames, sr=sr)
        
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
    except Exception as e:
        logging.error(f"Beat detection failed: {e}")
        # Return empty arrays as fallback
        return {
            "tempo": 120.0,
            "beat_times": np.array([]),
            "onset_times": np.array([]),
            "frame_times": np.array([0.0]),
            "frame_centroid": np.array([1000.0]),
            "frame_rms": np.array([0.1])
        }

def detect_instrument_events(y, sr):
    try:
        S = np.abs(librosa.stft(y, n_fft=2048))
        freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
        
        high_idx = np.where(freqs > 4000)[0]
        low_idx = np.where(freqs < 200)[0]
        band_energy_high = np.mean(S[high_idx, :], axis=0) if len(high_idx)>0 else np.zeros(S.shape[1])
        band_energy_low = np.mean(S[low_idx, :], axis=0) if len(low_idx)>0 else np.zeros(S.shape[1])
        times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr)
        
        high_thresh = np.mean(band_energy_high) + 1.5*np.std(band_energy_high)
        low_thresh  = np.mean(band_energy_low) + 1.2*np.std(band_energy_low)
        high_events = times[band_energy_high > high_thresh]
        low_events = times[band_energy_low > low_thresh]
        
        return {"high_events": high_events.tolist(), "low_events": low_events.tolist()}
    except Exception as e:
        logging.error(f"Instrument detection failed: {e}")
        return {"high_events": [], "low_events": []}

def choose_palette_for_key(key_str):
    tonic = key_str.split()[0]
    palettes = KEY_PALETTES.get(tonic, KEY_PALETTES["C"])  # fallback to C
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
    try:
        logging.info(f"Starting video generation for {audio_path}")
        
        # load audio
        y, sr = librosa.load(audio_path, sr=22050, mono=True)
        duration = librosa.get_duration(y=y, sr=sr)
        
        if duration <= 0:
            raise ValueError("Audio file has no duration")
            
        logging.info(f"Audio loaded: {duration:.2f} seconds")
        
        analysis = detect_beats_and_onsets(y, sr)
        inst = detect_instrument_events(y, sr)
        key = estimate_key(y, sr)
        palette = choose_palette_for_key(key)

        # normalize feature arrays to 0..1
        centroid = analysis["frame_centroid"]
        rms = analysis["frame_rms"]
        
        # avoid zero-divide with better checks
        if len(centroid) > 0 and centroid.max() - centroid.min() > 1e-6:
            centroid_norm = (centroid - centroid.min()) / (centroid.max() - centroid.min())
        else:
            centroid_norm = np.zeros_like(centroid) if len(centroid) > 0 else np.array([0.5])
            
        if len(rms) > 0 and rms.max() - rms.min() > 1e-6:
            rms_norm = (rms - rms.min()) / (rms.max() - rms.min())
        else:
            rms_norm = np.zeros_like(rms) if len(rms) > 0 else np.array([0.1])

        frame_times = analysis["frame_times"]

        # helper to sample centroid/rms at time t
        def sample_feature(t, times, arr, default=0.0):
            if len(times) == 0 or len(arr) == 0:
                return default
            idx = np.searchsorted(times, t) - 1
            if idx < 0: idx = 0
            if idx >= len(arr): idx = len(arr) - 1
            return float(arr[idx])

        W, H = 1080, 1920  # vertical wallpaper default (phone)
        
        # More robust color parsing
        def parse_hex_color(hex_str):
            try:
                hex_str = hex_str.lstrip("#")
                return tuple(int(hex_str[i:i+2], 16) for i in (0,2,4))
            except:
                return (128, 128, 128)  # fallback gray
        
        base_bg = parse_hex_color(palette[0])
        accent = parse_hex_color(palette[-1])

        beat_times = analysis["beat_times"]
        
        def beat_envelope(t):
            if len(beat_times) == 0:
                return 0.0
            idx = np.searchsorted(beat_times, t) - 1
            idx = max(0, min(idx, len(beat_times)-1))
            b = beat_times[idx]
            dt = abs(t - b)
            sigma = 0.12
            return math.exp(- (dt*dt) / (2*sigma*sigma))

        # precompute embellishment times
        twinkles = inst["high_events"][:200]  # limit
        bass_hits = inst["low_events"][:200]

        # MoviePy frame generator
        def make_frame(t):
            try:
                # base image
                img = Image.new("RGB", (W, H), base_bg)
                draw = ImageDraw.Draw(img)

                # sample features
                c = sample_feature(t, frame_times, centroid_norm, 0.5)
                r = sample_feature(t, frame_times, rms_norm, 0.1)

                # main radius modulated by beat + rms
                base_radius = int(min(W, H) * 0.28)
                pulse = beat_envelope(t) * (0.35 + 0.65 * r)
                radius = int(base_radius * (1.0 + 0.6 * pulse))

                # shape sharpness: centroid -> polygon sides (higher = more corners)
                sides = int(3 + c * 9)  # 3..12 sides
                center = (W//2, H//2 - 150)
                
                # create a circular gradient/shape
                shape = Image.new("RGBA", img.size, (0,0,0,0))
                sd = ImageDraw.Draw(shape)
                
                # color modulation by rms
                col_low = parse_hex_color(palette[1] if len(palette) > 1 else palette[0])
                col_high = parse_hex_color(palette[2] if len(palette) > 2 else palette[-1])
                fill_col = tuple(int(col_low[i] * (1-r) + col_high[i]*r) for i in range(3))
                
                # draw ellipse as base
                sd.ellipse((center[0]-radius, center[1]-radius, center[0]+radius, center[1]+radius), 
                          fill=fill_col+(230,))

                # apply softness based on centroid
                blur_amount = max(0, 18 - int(c * 18))
                if blur_amount > 0:
                    shape = shape.filter(ImageFilter.GaussianBlur(radius=blur_amount))

                img.paste(shape, (0,0), shape)

                # FIXED: small embellishments using proper RGB colors
                for te in twinkles:
                    dt = abs(t - te)
                    if dt < 0.08:
                        rng = int((te*1000) % 300)
                        angle = (rng % 360) * math.pi/180
                        dist = 0.5 * radius + ((rng%100)/100)*radius
                        x = int(center[0] + math.cos(angle)*dist)
                        y = int(center[1] + math.sin(angle)*dist)
                        size = int(4 + (1 - dt/0.08) * 14)
                        alpha = int(255*(1-dt/0.08))
                        # Use RGB for base image drawing
                        brightness = alpha / 255.0
                        color = tuple(int(255 * brightness) for _ in range(3))
                        draw.ellipse((x-size, y-size, x+size, y+size), fill=color)

                # bass hits -> subtle radial rings
                for bh in bass_hits:
                    dt = t - bh
                    if 0 <= dt < 0.5:
                        ring_radius = int(radius * (1.0 + dt*2.0))
                        thickness = max(1, int(3 + (1 - dt/0.5)*8))
                        draw.ellipse((center[0]-ring_radius, center[1]-ring_radius, 
                                    center[0]+ring_radius, center[1]+ring_radius),
                                   outline=accent, width=thickness)

                # small decorative corner shapes (static)
                corner_size = 80
                corner_color = parse_hex_color(palette[3] if len(palette) > 3 else "#ffffff")
                draw.rectangle((40, H - 40 - corner_size, 40 + corner_size, H - 40), 
                             fill=corner_color)

                return np.array(img)
                
            except Exception as e:
                logging.error(f"Frame generation error at t={t}: {e}")
                # Return a simple fallback frame
                img = Image.new("RGB", (W, H), (50, 50, 50))
                return np.array(img)

        # build video clip
        logging.info("Creating video clip...")
        clip = VideoClip(make_frame, duration=duration)
        
        # attach audio
        logging.info("Attaching audio...")
        audio = AudioFileClip(audio_path)
        clip = clip.set_audio(audio)
        
        # ensure dir exists
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        
        # write file with better error handling
        logging.info(f"Writing video to {out_path}")
        clip.write_videofile(
            out_path, 
            fps=fps, 
            codec="libx264", 
            audio_codec="aac", 
            temp_audiofile=out_path + ".temp_audio.m4a", 
            remove_temp=True, 
            threads=4,
            verbose=False,  # Reduce moviepy verbosity
            logger=None     # Disable moviepy's logger
        )
        
        # Cleanup
        clip.close()
        audio.close()
        
        logging.info(f"Video generation completed: {out_path}")
        return out_path
        
    except Exception as e:
        logging.error(f"Video generation failed: {e}")
        raise