---
type: code
tags: [code, sh]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/roblox-animation/scripts/three_panel.sh"
lines: 19
---
> Код из `rstudio-skills/roblox-animation/scripts/three_panel.sh` (2026-12-06, 62ff3a5, 19 строк). Карточка: [[Animation Pipeline]] · Репозиторий: [[rstudio-skills]]

```bash
#!/usr/bin/env bash
# The owner's comparison panel: YOUR CLIP | MINE vN | OVERLAY + frame N (one key pose).
#   three_panel.sh <ref.png> <ours.png> <version e.g. v1> <frame> <out.png> [height=380]
# Both images are scaled to the same height; ours is padded to the ref width (centre) so the overlay lines up.
# ffmpeg drawtext needs an explicit font on Windows (no fontconfig). Stack panels: hstack / vstack=inputs=N.
set -e
REF="$1"; OURS="$2"; VER="$3"; FR="$4"; OUT="$5"; H="${6:-380}"
FONT="fontfile='C\:/Windows/Fonts/arialbd.ttf'"
W=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 "$REF" | awk -F, -v h="$H" '{printf "%d", ($1*h/$2)/2*2}')
ffmpeg -y -v error -i "$REF" -i "$OURS" -filter_complex "\
[0]scale=${W}:${H},format=rgb24,split[a][a1];\
[1]scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2:color=0x5a5a5a,format=rgb24,split[b][b1];\
[a1][b1]blend=all_mode=average[o];\
[a]drawtext=${FONT}:text='YOUR CLIP':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black[a2];\
[b]drawtext=${FONT}:text='MINE ${VER}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black[b2];\
[o]drawtext=${FONT}:text='OVERLAY':x=6:y=6:fontsize=16:fontcolor=lime:box=1:boxcolor=black,\
drawtext=${FONT}:text='frame ${FR}':x=w-tw-8:y=h-26:fontsize=16:fontcolor=white[o2];\
[a2][b2][o2]hstack=3" "$OUT"
```
