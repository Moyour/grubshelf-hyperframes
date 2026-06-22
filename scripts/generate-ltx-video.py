#!/usr/bin/env python3
"""
generate-ltx-video.py — GrubShelf × LTX-Video clip generator
============================================================

Generates cinematic 9:16 vertical clips with Fal.ai LTX-Video (13B 0.9.8
Distilled), downloads them to ./ltx-clips/, and writes a manifest.json that
scripts/composite-overlay.py reads to burn on GrubShelf branding.

WHY THE PREVIOUS VERSION FAILED
-------------------------------
The old script submitted text-only scenes to the IMAGE-to-video endpoint
(`.../image-to-video`), which requires an `image_url` body field, producing:

    {'loc': ['body', 'image_url'], 'msg': 'Field required'}

It also sent `width`, `height`, `fps`, `guidance_scale`, and
`num_inference_steps` — none of which exist on the 0.9.8 distilled
text-to-video schema. That schema uses `resolution`, `aspect_ratio`,
`frame_rate`, and `first/second_pass_num_inference_steps` instead.

FIX
---
The endpoint is now chosen by the scene itself: a scene with no source image
goes to the text-to-video endpoint with the correct fields; a scene with an
`image` URL/path goes to image-to-video with `image_url`. See ENDPOINTS and
build_arguments().

Schema reference:
  text-to-video  : https://fal.ai/models/fal-ai/ltxv-13b-098-distilled/api
  image-to-video : https://fal.ai/models/fal-ai/ltxv-13b-098-distilled/image-to-video/api

Usage:
  python scripts/generate-ltx-video.py --scene hook
  python scripts/generate-ltx-video.py --scene all
  python scripts/generate-ltx-video.py --scene hook --dry-run   # no API call
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
REPO_ROOT = Path(__file__).resolve().parent.parent
CLIPS_DIR = REPO_ROOT / "ltx-clips"
MANIFEST_PATH = CLIPS_DIR / "manifest.json"
ENV_PATH = REPO_ROOT / ".env"

# --------------------------------------------------------------------------- #
# Fal endpoints — chosen automatically per scene (see build_request)
# --------------------------------------------------------------------------- #
ENDPOINTS = {
    "text-to-video": "fal-ai/ltxv-13b-098-distilled",
    "image-to-video": "fal-ai/ltxv-13b-098-distilled/image-to-video",
}

# --------------------------------------------------------------------------- #
# Generation defaults (overridable via CLI)
# --------------------------------------------------------------------------- #
DEFAULTS = {
    "resolution": "720p",      # "480p" | "720p"  (720p 9:16 == 720x1280)
    "aspect_ratio": "9:16",    # "9:16" | "1:1" | "16:9"
    "num_frames": 121,         # ~5s at 24fps
    "frame_rate": 24,
    "first_pass_num_inference_steps": 8,
    "second_pass_num_inference_steps": 8,
}

NEGATIVE_PROMPT = (
    "text, watermark, logo, caption, subtitle, blurry, low quality, "
    "overexposed, cartoon, anime, drawing, illustration, static, frozen, "
    "deformed, distorted, jittery, inconsistent motion"
)

# Shared look so every clip cuts together. No on-screen text — branding is
# composited later by composite-overlay.py.
STYLE = (
    "Cinematic 9:16 vertical video, moody teal and amber color palette, "
    "high-end smartphone commercial quality, shallow depth of field, natural "
    "lighting with warm golden accents. Shot on 4K, smooth cinematic motion, "
    "24fps film look. Color grade: deep teal shadows, warm amber highlights."
)

# --------------------------------------------------------------------------- #
# Scenes
# --------------------------------------------------------------------------- #
# Each scene: {"prompt": str, "image": Optional[str]}
#   image == None  -> text-to-video endpoint
#   image == URL/path -> image-to-video endpoint (uploaded if a local path)
# `hook` is the verbatim prompt from the prior run.
SCENES: dict[str, dict] = {
    "hook": {
        "image": None,
        "prompt": (
            "Cinematic 9:16 vertical video, moody teal and amber color palette, "
            "high-end smartphone commercial quality, shallow depth of field, "
            "natural lighting with warm golden accents, modern minimal kitchen "
            "setting. Close-up of expired yoghurt and wilted vegetables being "
            "placed into a bin. Slow motion, dramatic. Then cut to a confused "
            "person standing in front of an open fridge, looking frustrated, "
            "holding a phone. Teal-tinted ambient light. Shot on 4K, smooth "
            "cinematic motion, 24fps film look. Color grade: deep teal shadows, "
            "warm amber highlights."
        ),
    },
    "scan": {
        "image": None,
        "prompt": (
            f"{STYLE} Close-up of a hand holding a smartphone, scanning fresh "
            "groceries on a clean kitchen counter — leafy greens, tomatoes, a "
            "carton of milk. The phone screen glows softly. Gentle parallax push-in, "
            "items catching warm rim light against a deep teal background."
        ),
    },
    "shelf": {
        "image": None,
        "prompt": (
            f"{STYLE} Slow dolly across a beautifully organized smart pantry: "
            "neat rows of jars and fresh produce on warm wooden shelves, soft "
            "amber spotlights, subtle teal ambient glow behind. Calm, premium, "
            "orderly. Dust motes drifting in golden light."
        ),
    },
    "alert": {
        "image": None,
        "prompt": (
            f"{STYLE} A single ripe avocado and a carton of milk on a dark teal "
            "surface, a soft amber pulse of light sweeping over them like a gentle "
            "notification glow. Macro shot, condensation droplets, shallow focus, "
            "cinematic rack focus from one item to the next."
        ),
    },
    "recipe": {
        "image": None,
        "prompt": (
            f"{STYLE} Overhead shot of fresh ingredients arranging themselves on a "
            "cutting board — herbs, garlic, a sizzling pan in soft focus behind. "
            "Steam rising, warm amber kitchen light, teal shadows. Appetizing, "
            "smooth slow-motion food cinematography."
        ),
    },
    "savings": {
        "image": None,
        "prompt": (
            f"{STYLE} Abstract elegant kitchen still life: a full fruit bowl and "
            "neatly stacked fresh groceries glowing in warm light, nothing wasted. "
            "Slow orbit around the arrangement, deep teal background, amber key light, "
            "premium and aspirational mood."
        ),
    },
    "fresh": {
        "image": None,
        "prompt": (
            f"{STYLE} Extreme close-up of vibrant fresh produce — crisp lettuce, "
            "glistening peppers, dewy berries — water droplets falling in slow "
            "motion. Lush, saturated yet cinematic, teal-amber grade, shallow depth "
            "of field, gentle camera drift."
        ),
    },
    "phone": {
        "image": None,
        "prompt": (
            f"{STYLE} A hand sets a smartphone on a kitchen counter beside fresh "
            "groceries; the screen emits a soft teal-and-amber glow (no readable "
            "text). Smooth push-in, bokeh kitchen background, warm and modern."
        ),
    },
    "cta": {
        "image": None,
        "prompt": (
            f"{STYLE} A calm, satisfied person gently closes a well-stocked fridge "
            "door, soft smile, holding a phone. Warm amber light spills out, fading "
            "to deep teal as the door closes. Cinematic ending beat, slow motion, "
            "elegant and reassuring."
        ),
    },
}

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def load_env(path: Path) -> None:
    """Minimal .env loader (no dependency). Only sets keys not already set."""
    if not path.exists():
        return
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def on_queue_update(update) -> None:
    """Print queue logs as they arrive. Guards every attribute access because
    Fal sends queue/position updates where `logs` is None or absent."""
    try:
        logs = getattr(update, "logs", None) or []
        for log in logs:
            if isinstance(log, dict):
                msg = log.get("message")
            else:
                msg = getattr(log, "message", None)
            if msg:
                print(f"    · {msg}")
    except Exception as exc:  # never let logging crash the run
        print(f"    (log update skipped: {exc})")


def build_request(scene_name: str, scene: dict, cfg: dict) -> tuple[str, dict]:
    """Return (endpoint, arguments) with the endpoint chosen by scene type."""
    image = scene.get("image")
    args: dict = {
        "prompt": scene["prompt"],
        "negative_prompt": NEGATIVE_PROMPT,
        "resolution": cfg["resolution"],
        "aspect_ratio": cfg["aspect_ratio"],
        "num_frames": cfg["num_frames"],
        "frame_rate": cfg["frame_rate"],
        "first_pass_num_inference_steps": cfg["first_pass_num_inference_steps"],
        "second_pass_num_inference_steps": cfg["second_pass_num_inference_steps"],
    }
    if cfg.get("seed") is not None:
        args["seed"] = cfg["seed"]

    if image:
        # image-to-video requires image_url; aspect_ratio/resolution are
        # inferred from the source image so we drop them.
        endpoint = ENDPOINTS["image-to-video"]
        args.pop("aspect_ratio", None)
        args.pop("resolution", None)
        args["image_url"] = image  # may be a URL or local path (uploaded below)
    else:
        endpoint = ENDPOINTS["text-to-video"]
    return endpoint, args


def download(url: str, dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url) as resp, open(dest, "wb") as fh:
        data = resp.read()
        fh.write(data)
    return len(data)


def update_manifest(entry: dict) -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {"clips": []}
    if MANIFEST_PATH.exists():
        try:
            manifest = json.loads(MANIFEST_PATH.read_text())
        except json.JSONDecodeError:
            pass
    manifest.setdefault("clips", [])
    manifest["clips"] = [c for c in manifest["clips"] if c.get("scene") != entry["scene"]]
    manifest["clips"].append(entry)
    manifest["clips"].sort(key=lambda c: list(SCENES).index(c["scene"]) if c["scene"] in SCENES else 999)
    manifest["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))


# --------------------------------------------------------------------------- #
# Core
# --------------------------------------------------------------------------- #
def generate_one(scene_name: str, cfg: dict, dry_run: bool) -> bool:
    scene = SCENES[scene_name]
    endpoint, args = build_request(scene_name, scene, cfg)
    mode = "image-to-video" if scene.get("image") else "text-to-video"

    secs = round(cfg["num_frames"] / cfg["frame_rate"], 1)
    print(f"\n[{scene_name}]  {secs}s  →  {cfg['num_frames']} frames @ {cfg['frame_rate']}fps")
    print(f"  Prompt: {scene['prompt'][:80]}...")
    print(f"  Mode: {mode}")
    print(f"  Endpoint: {endpoint}")

    if dry_run:
        print("  DRY RUN — request that WOULD be sent:")
        print(json.dumps({"endpoint": endpoint, "arguments": args}, indent=2))
        return True

    try:
        import fal_client  # imported here so --dry-run works without the dep
    except ImportError:
        print("  ERROR: fal-client not installed. Run: pip install fal-client")
        return False

    if not os.environ.get("FAL_KEY"):
        print("  ERROR: FAL_KEY not set (expected in .env or environment).")
        return False

    # Upload a local source image if the scene points at a file path.
    if scene.get("image") and not str(scene["image"]).startswith(("http://", "https://", "data:")):
        local = (REPO_ROOT / scene["image"]).resolve()
        if not local.exists():
            print(f"  ERROR: image not found: {local}")
            return False
        print(f"  Uploading source image: {local.name} ...")
        args["image_url"] = fal_client.upload_file(str(local))

    print(f"  Submitting to {endpoint} ...")
    try:
        result = fal_client.subscribe(
            endpoint,
            arguments=args,
            with_logs=True,
            on_queue_update=on_queue_update,
        )
    except Exception as exc:
        print(f"\n  ERROR on {scene_name}: {exc}")
        return False

    # Result shape: {"video": {"url": ...}, "prompt": ..., "seed": ...}
    print(f"  Response keys: {list(result.keys())}")
    video = result.get("video") or {}
    url = video.get("url")
    if not url:
        print(f"  ERROR: no video url in response: {json.dumps(result)[:500]}")
        return False

    dest = CLIPS_DIR / f"{scene_name}.mp4"
    size = download(url, dest)
    print(f"  Downloaded: {dest}  ({size/1_000_000:.2f} MB)")

    update_manifest({
        "scene": scene_name,
        "file": str(dest.relative_to(REPO_ROOT)),
        "url": url,
        "mode": mode,
        "endpoint": endpoint,
        "num_frames": cfg["num_frames"],
        "frame_rate": cfg["frame_rate"],
        "seed": result.get("seed", cfg.get("seed")),
    })
    print(f"  Manifest updated: {MANIFEST_PATH}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate GrubShelf LTX-Video clips.")
    ap.add_argument("--scene", default="hook",
                    help=f"Scene name or 'all'. Available: {', '.join(SCENES)}")
    ap.add_argument("--dry-run", action="store_true",
                    help="Print the request without calling the API.")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--frames", type=int, default=DEFAULTS["num_frames"])
    ap.add_argument("--fps", type=int, default=DEFAULTS["frame_rate"])
    ap.add_argument("--resolution", default=DEFAULTS["resolution"], choices=["480p", "720p"])
    ap.add_argument("--aspect", default=DEFAULTS["aspect_ratio"], choices=["9:16", "1:1", "16:9"])
    args = ap.parse_args()

    load_env(ENV_PATH)

    cfg = dict(DEFAULTS)
    cfg.update({
        "num_frames": args.frames,
        "frame_rate": args.fps,
        "resolution": args.resolution,
        "aspect_ratio": args.aspect,
        "seed": args.seed,
    })

    if args.scene == "all":
        targets = list(SCENES)
    elif args.scene in SCENES:
        targets = [args.scene]
    else:
        print(f"Unknown scene '{args.scene}'. Available: {', '.join(SCENES)}, all")
        return 2

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    ok = 0
    for name in targets:
        if generate_one(name, cfg, args.dry_run):
            ok += 1

    print(f"\nDone: {ok}/{len(targets)} scene(s) succeeded.")
    if ok and not args.dry_run:
        print("\nNext step:\n  python scripts/composite-overlay.py")
    return 0 if ok == len(targets) else 1


if __name__ == "__main__":
    sys.exit(main())
