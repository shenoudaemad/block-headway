# changelog

## v1.0.0 — 2026-12-12

First release.

- Fixed-block headway model: braking distance, signal headway, station dwell,
  separation margin, and the capacity that comes out of them.
- The headway minimum at v* = sqrt(2b(L_train + L_block)), found numerically in
  the page and checked against the closed form in `verify.py`.
- A warning when the block is shorter than braking distance + train length.
- Browser UI in Arabic and English: eight inputs, capacity/headway/braking
  distance, a headway breakdown bar, a "what would get you to the target" table,
  capacity against line speed, and capacity against dwell.
- `model.py` runs the same model from the command line.
