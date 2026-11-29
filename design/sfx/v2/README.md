# Bumper SFX v2

The 4 s logo bumper with a derpy alien and SFX driven by the beam's real motion.

- `beam.json`: beam geometry for each of the 240 frames (shot, line `x = m*y + c`, tip), measured from `../bumper-silent.mp4`.
- `alien.html`: the alien overlay in SVG. `renderFrame(f)` draws frame `f` and must be called in order, because the pupils and antenna run a physics simulation.
- `render.py <frames_dir> beam.json <out_dir>`: renders the overlay in headless Chromium, paints out the original miss beam and composites both.
- `mix.py beam.json <out.wav>`: builds the soundtrack from the Serum renders in `../renders`. Tip speed sets the tear's grain density, level and pitch, and the sizzle's level and crackle rate. Scribble direction reversals fire spit clusters.

Rebuild:

```bash
ffmpeg -i ../bumper-silent.mp4 frames/p%03d.png
uv run --no-project --with playwright --with numpy --with pillow python -I render.py frames beam.json out
uv run --no-project --with numpy --with scipy python -I mix.py beam.json raw.wav
ffmpeg -i raw.wav -af "alimiter=limit=0.89:level=disabled,atrim=0:4" -c:a pcm_s24le ../sfx-v2.wav
ffmpeg -framerate 60 -i out/comp/c%03d.png -i ../sfx-v2.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -t 4 -movflags +faststart ../bumper-sfx-v2.mp4
```
