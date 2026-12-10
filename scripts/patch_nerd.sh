#!/bin/sh
# patch_nerd.sh - patch Edlo Mono variants with Nerd Fonts glyphs via Docker
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FONTS_DIR="$ROOT/fonts/nerd"
STAGE_DIR="$ROOT/.nerd_stage"

rm -rf "$STAGE_DIR"
mkdir -p "$FONTS_DIR" "$STAGE_DIR"
trap 'rm -rf "$STAGE_DIR"' EXIT

# Remove previous Nerd Font builds and stage only base TTFs
rm -f "$FONTS_DIR"/EdloMonoNerdFont*.ttf
cp "$ROOT/fonts/ttf"/EdloMono-*.ttf "$STAGE_DIR"/

docker run --rm -v "$STAGE_DIR:/in:Z" -v "$FONTS_DIR:/out:Z" nerdfonts/patcher --complete
docker run --rm -v "$STAGE_DIR:/in:Z" -v "$FONTS_DIR:/out:Z" nerdfonts/patcher --complete --mono
