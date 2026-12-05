[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/oliversmith74928-oss/mini-cutest-puppy-20261205/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/oliversmith74928-oss/mini-cutest-puppy-20261205/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

# Draw the Cutest Puppy

A make.fun entry for the bounty
[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8).

`main.py` draws one original cute puppy entirely with code — big round
eyes, floppy ears, a red bandana, a wagging tail, a ball and a bone on the
grass — using only the Python standard library (no Pillow). It renders at
2x supersampling for smooth edges, hand-encodes the PNG with `struct` and
`zlib`, and writes exactly one file, `entry.png` (1024×1024), to
`$MAKEFUN_OUTPUT_DIR`. Two runs produce byte-identical output.

Run it:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/puppy-out python3 main.py
```
