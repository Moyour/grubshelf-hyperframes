#!/usr/bin/env python3
"""
composite-overlay.py — GrubShelf brand overlay + reel assembler
===============================================================

Reads ltx-clips/manifest.json, burns GrubShelf branding (wordmark, eyebrow,
headline, sub-copy, bottom scrim) onto every clip, scales each to 1080x1920
(Instagram Reels), concatenates them in scene order, lays a 110 BPM beat under
the cut, and writes grubshelf-reel-ltx.mp4 to the repo root.

Pipeline per clip:
  1. Pillow renders a transparent 1080x1920 overlay PNG (text + scrim).
  2. ffmpeg scales/crops the clip to fill 1080x1920, overlays the PNG with a
     fade in/out, writes a normalized processed clip.
  3. All processed clips are concatenated (identical encode params → stream copy).
  4. A procedural 110 BPM beat (or --music FILE) is muxed under the video.

Usage:
  python scripts/composite-overlay.py                 # full reel
  python scripts/composite-overlay.py --scene hook     # one clip, branded
  python scripts/composite-overlay.py --dry-run        # only render overlay PNGs
  python scripts/composite-overlay.py --music track.mp3
  python scripts/composite-overlay.py --no-audio

Requires: Pillow, numpy, ffmpeg on PATH.
"""

from __future__ import annotations

import argparse
import json
import math
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------- #
# Paths / constants
# --------------------------------------------------------------------------- #
REPO_ROOT = Path(__file__).resolve().parent.parent
CLIPS_DIR = REPO_ROOT / "ltx-clips"
MANIFEST_PATH = CLIPS_DIR / "manifest.json"
FONT_DIR = REPO_ROOT / "design-system" / "fonts"
WORK_DIR = CLIPS_DIR / "_composited"
OUTPUT = REPO_ROOT / "grubshelf-reel-ltx.mp4"

W, H = 1080, 1920
FPS = 24
BPM = 110

# Brand tokens (RGB)
DEEP = (4, 52, 44)        # #04342c dark teal
AMBER = (232, 160, 32)    # #e8a020 marketing CTA
GREEN = (29, 158, 117)    # #1d9e75 brand green
MINT = (225, 245, 238)    # #e1f5ee text on dark
WHITE_80 = (242, 239, 234)

FONT_DISPLAY = FONT_DIR / "Outfit-Variable.ttf"   # headlines
FONT_BODY = FONT_DIR / "Inter-Variable.ttf"       # sub copy
FONT_MONO = FONT_DIR / "IBMPlexMono-SemiBold.ttf"  # eyebrow / labels

# --------------------------------------------------------------------------- #
# Per-scene copy (no copy = clip shows clean). Order follows manifest.
# --------------------------------------------------------------------------- #
CAPTIONS: dict[str, dict] = {
    "hook":    {"eyebrow": "THE PROBLEM",    "headline": "Food goes bad\nbefore you use it.", "sub": "The average home wastes $1,500 of groceries a year."},
    "scan":    {"eyebrow": "MEET GRUBSHELF", "headline": "Scan it in\nseconds.",              "sub": "Snap your groceries — we track the rest."},
    "shelf":   {"eyebrow": "YOUR PANTRY",    "headline": "Know what's\nin stock.",            "sub": "Every item, every shelf, always organized."},
    "alert":   {"eyebrow": "SMART ALERTS",   "headline": "We warn you\nbefore it expires.",   "sub": "Timely nudges. Zero waste."},
    "recipe":  {"eyebrow": "USE IT UP",      "headline": "Recipes from\nwhat you have.",      "sub": "Cook smarter with what's already on hand."},
    "savings": {"eyebrow": "THE PAYOFF",     "headline": "Save up to\n$1,200 a year.",        "sub": "Waste less. Keep more."},
    "fresh":   {"eyebrow": "STAY FRESH",     "headline": "Eat fresher,\nfor longer.",         "sub": "Freshness tracked down to the day."},
    "phone":   {"eyebrow": "IN YOUR POCKET", "headline": "Your kitchen,\nin one app.",        "sub": "GrubShelf keeps it all together."},
    "cta":     {"eyebrow": "GET GRUBSHELF",  "headline": "Stop wasting.\nStart shelving.",    "sub": "Download free on iOS & Android."},
}

# --------------------------------------------------------------------------- #
# Fonts
# --------------------------------------------------------------------------- #
def load_font(path: Path, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size)
    if weight is not None:
        try:
            font.set_variation_by_axes([weight])
        except Exception:
            pass
    return font


def wrapped_size(draw, text, font, spacing):
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


# --------------------------------------------------------------------------- #
# Overlay rendering
# --------------------------------------------------------------------------- #
def render_overlay(scene: str, out_png: Path) -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Bottom scrim for legibility: transparent -> deep teal, lower 45%.
    scrim_top = int(H * 0.55)
    grad = np.zeros((H - scrim_top, W, 4), dtype=np.uint8)
    ys = np.linspace(0, 1, H - scrim_top) ** 1.6
    grad[..., 0] = DEEP[0]; grad[..., 1] = DEEP[1]; grad[..., 2] = DEEP[2]
    grad[..., 3] = (ys * 235).astype(np.uint8)[:, None]
    img.alpha_composite(Image.fromarray(grad, "RGBA"), (0, scrim_top))
    draw = ImageDraw.Draw(img)

    margin = 80

    # Wordmark top-left: "GrubShelf" + amber dot.
    wm_font = load_font(FONT_DISPLAY, 46, 700)
    draw.text((margin, 80), "GrubShelf", font=wm_font, fill=MINT)
    wm_w = draw.textlength("GrubShelf", font=wm_font)
    draw.ellipse([margin + wm_w + 14, 92, margin + wm_w + 14 + 16, 108], fill=AMBER)

    cap = CAPTIONS.get(scene)
    if not cap:
        img.save(out_png)
        return

    eyebrow_font = load_font(FONT_MONO, 34)
    headline_font = load_font(FONT_DISPLAY, 110, 700)
    sub_font = load_font(FONT_BODY, 40, 500)

    # Build the text block bottom-up.
    line_spacing = 8
    head_w, head_h = wrapped_size(draw, cap["headline"], headline_font, line_spacing)
    sub_w, sub_h = wrapped_size(draw, cap["sub"], sub_font, 6)

    block_bottom = H - 230
    y_sub = block_bottom - sub_h
    y_head = y_sub - 36 - head_h
    y_eyebrow = y_head - 70

    # Eyebrow: amber, letter-spaced caps with a small leading tick.
    draw.rectangle([margin, y_eyebrow + 8, margin + 46, y_eyebrow + 14], fill=AMBER)
    spaced = " ".join(cap["eyebrow"])
    draw.text((margin + 64, y_eyebrow - 8), spaced, font=eyebrow_font, fill=AMBER)

    draw.multiline_text((margin, y_head), cap["headline"], font=headline_font,
                        fill=MINT, spacing=line_spacing)
    draw.multiline_text((margin, y_sub), cap["sub"], font=sub_font,
                        fill=WHITE_80, spacing=6)

    img.save(out_png)


# --------------------------------------------------------------------------- #
# Audio: procedural 110 BPM beat
# --------------------------------------------------------------------------- #
def make_beat(duration: float, out_wav: Path, sr: int = 44100) -> None:
    n = int(duration * sr)
    t = np.arange(n) / sr
    audio = np.zeros(n)
    beat = 60.0 / BPM
    # Kick on every beat, hat on the offbeats — simple funky pulse.
    step = 0
    bt = 0.0
    while bt < duration:
        i = int(bt * sr)
        env = np.exp(-np.linspace(0, 1, int(0.18 * sr)) * 22)
        if step % 2 == 0:  # kick
            freq = np.linspace(120, 45, env.size)
            tone = np.sin(2 * np.pi * np.cumsum(freq) / sr) * env * 0.9
        else:              # hat
            tone = (np.random.randn(env.size) * np.exp(-np.linspace(0, 1, env.size) * 60)) * 0.25
        end = min(i + env.size, n)
        audio[i:end] += tone[:end - i]
        bt += beat / 2
        step += 1
    # Soft bass groove
    audio += 0.08 * np.sin(2 * np.pi * 55 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * (BPM / 60) * t))
    audio = np.clip(audio, -1, 1)
    pcm = (audio * 32767).astype(np.int16)
    with wave.open(str(out_wav), "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


# --------------------------------------------------------------------------- #
# ffmpeg helpers
# --------------------------------------------------------------------------- #
def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr[-2000:] + "\n")
        raise RuntimeError(f"ffmpeg failed: {' '.join(cmd[:6])} ...")


def clip_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True).stdout.strip()
    return float(out)


def composite_clip(src: Path, overlay_png: Path, dest: Path) -> None:
    dur = clip_duration(src)
    fade = min(0.6, dur / 4)
    vf = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H},setsar=1,fps={FPS}[bg];"
        f"[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,"
        f"fade=t=out:st={dur - fade:.2f}:d={fade:.2f}:alpha=1[ov];"
        f"[bg][ov]overlay=0:0:format=auto[v]"
    )
    run([
        "ffmpeg", "-y", "-i", str(src), "-loop", "1", "-t", f"{dur:.3f}",
        "-i", str(overlay_png), "-filter_complex", vf, "-map", "[v]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-profile:v", "high", "-preset", "medium", "-crf", "18", "-an", str(dest),
    ])


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description="Composite GrubShelf branding and assemble the reel.")
    ap.add_argument("--scene", default=None, help="Only process one scene (still writes a single-clip mp4).")
    ap.add_argument("--dry-run", action="store_true", help="Only render overlay PNGs to ltx-clips/_overlays/.")
    ap.add_argument("--music", default=None, help="Audio file to use instead of the procedural beat.")
    ap.add_argument("--no-audio", action="store_true")
    args = ap.parse_args()

    if not MANIFEST_PATH.exists():
        print(f"ERROR: {MANIFEST_PATH} not found. Run generate-ltx-video.py first.")
        return 2

    manifest = json.loads(MANIFEST_PATH.read_text())
    clips = manifest.get("clips", [])
    if args.scene:
        clips = [c for c in clips if c["scene"] == args.scene]
    if not clips:
        print("ERROR: no clips to process.")
        return 2

    # Dry run: just render overlay previews so branding can be eyeballed.
    if args.dry_run:
        ov_dir = CLIPS_DIR / "_overlays"
        ov_dir.mkdir(parents=True, exist_ok=True)
        for c in clips:
            png = ov_dir / f"{c['scene']}.png"
            render_overlay(c["scene"], png)
            print(f"  overlay → {png}")
        print(f"\nRendered {len(clips)} overlay preview(s) to {ov_dir}")
        return 0

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    processed: list[Path] = []
    for c in clips:
        scene = c["scene"]
        src = REPO_ROOT / c["file"]
        if not src.exists():
            print(f"  SKIP {scene}: missing {src}")
            continue
        png = WORK_DIR / f"{scene}_overlay.png"
        dest = WORK_DIR / f"{scene}_branded.mp4"
        render_overlay(scene, png)
        print(f"  compositing {scene} ...")
        composite_clip(src, png, dest)
        processed.append(dest)

    if not processed:
        print("ERROR: nothing composited.")
        return 1

    # Concatenate (identical encode params → safe stream copy via demuxer).
    concat_list = WORK_DIR / "concat.txt"
    concat_list.write_text("".join(f"file '{p.as_posix()}'\n" for p in processed))
    silent = WORK_DIR / "_reel_silent.mp4"
    print("  concatenating ...")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
         "-c", "copy", str(silent)])

    if args.no_audio:
        silent.replace(OUTPUT)
        print(f"\nReel (no audio): {OUTPUT}")
        return 0

    total = clip_duration(silent)
    if args.music:
        audio_in = Path(args.music)
        if not audio_in.exists():
            print(f"ERROR: music file not found: {audio_in}")
            return 2
    else:
        audio_in = WORK_DIR / "beat.wav"
        print(f"  generating {BPM} BPM beat ({total:.1f}s) ...")
        make_beat(total, audio_in)

    print("  muxing audio ...")
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(audio_in),
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
         "-map", "0:v:0", "-map", "1:a:0", str(OUTPUT)])

    print(f"\nReel ready: {OUTPUT}")
    print(f"  {len(processed)} clip(s), {total:.1f}s, 1080x1920 @ {FPS}fps, {BPM} BPM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
