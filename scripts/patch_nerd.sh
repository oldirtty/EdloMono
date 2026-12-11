#!/bin/sh
# patch_nerd.sh - patch EdloMono variants with Nerd Fonts glyphs via Docker,
# then rename the family from "EdloMono Nerd Font" to "EdloMono Nerd".
set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC_DIR="$ROOT/fonts/EdloMono"
OUT_DIR="$ROOT/fonts/EdloMonoNerd"
STAGE_IN="$ROOT/.nerd_stage"
STAGE_OUT="$ROOT/.nerd_out"

rm -rf "$STAGE_IN" "$STAGE_OUT"
mkdir -p "$OUT_DIR" "$STAGE_IN" "$STAGE_OUT"
trap 'rm -rf "$STAGE_IN" "$STAGE_OUT"' EXIT

# Stage only the base TTFs
cp "$SRC_DIR"/EdloMono-*.ttf "$STAGE_IN"/

docker run --rm -v "$STAGE_IN:/in:Z" -v "$STAGE_OUT:/out:Z" nerdfonts/patcher --complete

# Replace the previous build with the renamed fonts (written by the current user)
rm -f "$OUT_DIR"/*.ttf
python3 - "$STAGE_OUT" "$OUT_DIR" <<'EOF'
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
NAME_IDS = {1, 3, 4, 6, 16}  # family, unique id, full name, PostScript name, typographic family


def rename(text):
  text = re.sub(r"Nerd Font\b", "Nerd", text)  # "EdloMono Nerd Font Light" -> "EdloMono Nerd Light"
  return text.replace("NerdFont", "Nerd")  # "EdloMonoNerdFont-Light" -> "EdloMonoNerd-Light"


for path in sorted(src.glob("*.ttf")):
  font = TTFont(path)
  for record in font["name"].names:
    if record.nameID in NAME_IDS:
      record.string = rename(record.toUnicode())
  out = dst / path.name.replace("NerdFont", "Nerd")
  font.save(out)
  print(f"Generated: {out}")
EOF
