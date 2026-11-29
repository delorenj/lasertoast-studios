# Bumper SFX v2

The 4 s logo bumper with a derpy alien and SFX driven by the beam's real motion.

- `beam.json`: beam geometry for each of the 240 frames (shot, line `x = m*y + c`, tip), measured from `../bumper-silent.mp4`.
- `alien.html`: the alien overlay in SVG. `renderFrame(f)` draws frame `f` and must be called in order, because the pupils and antenna run a physics simulation.
- `render.py <frames_dir> beam.json <out_dir>`: renders the overlay in headless Chromium, paints out the original miss beam and composites both.
- `mix.py beam.json <out.wav> [v2b]`: builds the soundtrack from the Serum renders in `../renders`. Tip speed sets the tear's grain density, level and pitch, and the sizzle's level and crackle rate. Scribble direction reversals fire spit clusters.

Rebuild:

```bash
ffmpeg -i ../bumper-silent.mp4 frames/p%03d.png
uv run --no-project --with playwright --with numpy --with pillow python -I render.py frames beam.json out
uv run --no-project --with numpy --with scipy python -I mix.py beam.json raw.wav
ffmpeg -i raw.wav -af "alimiter=limit=0.89:level=disabled,atrim=0:4" -c:a pcm_s24le ../sfx-v2.wav
ffmpeg -framerate 60 -i out/comp/c%03d.png -i ../sfx-v2.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -t 4 -movflags +faststart ../bumper-sfx-v2.mp4
```

## v2b

`mix.py beam.json raw.wav v2b` uses tom's second Serum pass: `paper_tear_v2`, `sizzle_v2_fry` and `sizzle_v2_crackle`. The tear is one Serum rip per letter, varispeeded to fit the crossing and shaped by tip speed, with only a light dusting of fibre grains. The sizzle is the v2 fry bed plus the crackle stem (+19 dB), with the stem panned to follow the tip. There are no synthetic Poisson crackles. The spits and embers are kept, about 4 dB quieter. Mastering limits at 4x oversampling to hold the true peak under -1 dBTP:

```bash
ffmpeg -i raw.wav -af "volume=2.2dB,aresample=192000,alimiter=limit=0.85:level=disabled:attack=1:release=40,aresample=48000,atrim=0:4" -c:a pcm_s24le ../sfx-v2b.wav
ffmpeg -i ../bumper-sfx-v2.mp4 -i ../sfx-v2b.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 4 -movflags +faststart ../bumper-sfx-v2b.mp4
```
