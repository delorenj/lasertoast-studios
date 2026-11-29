#!/usr/bin/env bash
# Renders the studio bumper for Godot: Ogg Theora video + Vorbis audio (the only video Godot 4 plays).
#   design/bumper/render-ogv.sh [source.mp4] [out.ogv]
# Defaults: the chosen bumper (design/sfx/bumper-sfx-v2b.mp4, Tom's Serum v2 tear and sizzle) to
# design/bumper/lasertoast-bumper.ogv. 1280x720 at 30 fps keeps Theora's software decode easy on phones.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="${1:-$here/../sfx/bumper-sfx-v2b.mp4}"
out="${2:-$here/lasertoast-bumper.ogv}"
ffmpeg -hide_banner -loglevel error -y -i "$src" \
	-vf "scale=1280:720:flags=lanczos,fps=30" \
	-c:v libtheora -q:v 7 -pix_fmt yuv420p \
	-c:a libvorbis -q:a 5 -ar 44100 \
	-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact \
	"$out"
ls -l "$out"
