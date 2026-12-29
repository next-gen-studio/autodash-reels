# AUDIO LEVELS (user rule, 29 Dec 2026): a quiet source is raised automatically, sound effects are 15 % quieter than before.
# Shared by make_reel.py and make_photo_reel.py. Change levels only here.
import subprocess,re
TARGET=-15.0      # LUFS wanted for the main (source) audio; same level as the ad
MAX_GAIN=24.0     # dB, never boost more than this (avoids blowing up pure noise)
SFX=0.68          # was 0.8  (-15 %)
SFX_SLIDE=0.595   # was 0.7  (-15 %), whoosh on photo slide changes
FINAL_LIMIT="alimiter=limit=0.84:level=disabled"  # final peak about -1.5 dB; level=disabled stops ffmpeg from re-raising to 0 dB

def _lufs(path,af):
    r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",path,"-vn","-af",af+"ebur128","-f","null","-"],capture_output=True,text=True).stderr
    m=re.findall(r"I:\s+(-?[\d.]+) LUFS",r)
    return float(m[-1]) if m else None

def _chain(g): return f"volume={g:.2f}dB,alimiter=limit=0.8:attack=3:release=60:level=disabled"

def main_audio_filter(path):
    """ffmpeg filter that raises a quiet source to TARGET; a source that is already loud enough is left unchanged."""
    i=_lufs(path,"")
    if i is None or i<=-60: print("AUDIO: source is silent or unmeasurable, no gain"); return "volume=1.0"
    if i>=TARGET: print(f"AUDIO: source {i} LUFS, loud enough, unchanged"); return "volume=1.0"
    g=min(MAX_GAIN,TARGET-i); now=i
    for _ in range(4):               # the limiter eats part of the gain on peaky audio, so correct and re-measure
        now=_lufs(path,_chain(g)+",")
        if now is None or abs(TARGET-now)<0.5 or g>=MAX_GAIN: break
        g=min(MAX_GAIN,g+TARGET-now)
    print(f"AUDIO: source {i} LUFS -> {now} LUFS (gain {g:.1f} dB), sfx volume {SFX}")
    return _chain(g)
