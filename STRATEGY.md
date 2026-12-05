# Strategy — Draw the Cutest Puppy

## Concept

One original cartoon puppy, drawn entirely with code. No photo, no
clipart, no copied image: every shape in `main.py` is an ellipse, arc or
pixel drawn by hand in Python, so the puppy is ours from first pixel to
last. The scene is a single friendly portrait — a tan puppy on warm
cream and grass, facing the viewer, tail up, tongue out, ready to play.

## First-glance cuteness

Cuteness is decided in the first second, so the biggest choices are the
most obvious ones:

- **Big round eyes** — oversized dark eyes with white highlights sit
  high on the face and look straight at the viewer. Eyes are the first
  thing a judge reads; these are deliberately the largest feature after
  the head itself.
- **Floppy ears** — long brown ears flop down both sides of the face,
  breaking the round silhouette and making the head feel soft and
  touchable.
- **Tongue out** — a pink tongue and a small open smile say "happy and
  harmless" instantly; nothing in the image competes with that reading.
- **Red bandana** — a bright red bandana around the neck gives one bold
  accent colour against the warm fur and cream background, and it makes
  the puppy feel like a character, not just a drawing of a dog.
- **Blush and tail** — pink blush cheeks warm up the face, and a raised
  wagging tail behind the body adds motion, so the puppy feels alive
  rather than posed.

## Craft

- **Composition** — the puppy is centred and fills most of the frame,
  face high, body low, so it reads at thumbnail size as well as full
  size. Props sit at the edges (ball, bone, flowers, hearts) and frame
  the subject instead of crowding it.
- **Warm palette** — cream sky, tan fur, soft grass green, pink blush
  and a red bandana. Every colour is warm; nothing cold or grey enters
  the frame, which keeps the mood playful and sunny.
- **Rendering** — the image is drawn at 2x (2048×2048) and downsampled
  2×2 for smooth anti-aliased edges, with a hand-written PNG encoder
  (stdlib `struct` + `zlib` only). The props — ball, bone, flowers and
  hearts — are drawn with the same care as the puppy, so the scene feels
  finished rather than pasted together.

## Originality

The puppy is not a redraw of a known character or a stock pose. The
combination is ours: the floppy-ear silhouette, the bandana, the
tongue-out smile, and the prop set (ball + bone + flowers + hearts) were
chosen together for this one image. Because everything is procedural,
the design could be varied, but this entry is one deliberate, fixed
composition — not a generated sample.

## Theme fit

The bounty asks for the cutest puppy, so every decision is filtered
through one question: does it make the puppy cuter? The ball and bone
say "puppy" without words; the flowers and hearts say "cute" without
words; the grass and cream sky say "outdoors, happy day". Nothing in
the frame is there for any other reason.

## Determinism

`main.py` uses only the Python standard library, makes no network calls
and reads no clock or random input. Two runs produce byte-identical
`entry.png` (1024×1024), so the image the judge sees is exactly the
image we verified locally. Re-running the entry is a check, not a
gamble: the output cannot drift between runs.
