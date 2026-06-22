#!/usr/bin/env bash
# build-reel.sh — one-shot GrubShelf AI reel build.
# Generates any missing LTX clips, then composites + assembles the final reel.
#
#   ./build-reel.sh            # all 9 scenes -> grubshelf-reel-ltx.mp4
#   ./build-reel.sh hook       # just one scene, branded
#   SKIP_GEN=1 ./build-reel.sh # skip generation, only re-composite existing clips
set -euo pipefail
cd "$(dirname "$0")"

SCENE="${1:-all}"

if [[ "${SKIP_GEN:-0}" != "1" ]]; then
  echo "==> Generating clip(s): $SCENE"
  python scripts/generate-ltx-video.py --scene "$SCENE"
fi

echo "==> Compositing + assembling reel"
if [[ "$SCENE" == "all" ]]; then
  python scripts/composite-overlay.py
else
  python scripts/composite-overlay.py --scene "$SCENE"
fi

echo "==> Done: grubshelf-reel-ltx.mp4"
