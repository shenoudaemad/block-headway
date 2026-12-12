"""Checks block-headway against the formulas it claims to implement, plus the
analytic peak speed, monotonicity, and the solver round-trip.

    python3 verify.py
"""
from __future__ import annotations

import sys
from dataclasses import replace

from model import Line, compute, peak_speed_kmh, required_for, sweep_speed

failures = []


def check(name, got, want, tol):
    ok = abs(got - want) <= tol
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got:.6f}, expected {want:.6f} (+/-{tol:g})")
    if not ok:
        failures.append(name)


p = Line()
r = compute(p)

# 1. Unit conversion and braking distance identity.
check("120 km/h in m/s", r["v"], 33.333333, 1e-5)
check("braking distance v^2/(2b)", r["dBrake"], r["v"] ** 2 / (2 * p.brake), 1e-9)

# 2. Headway identities.
check("signal headway", r["hSignal"], p.react + (r["dBrake"] + p.trainLen + p.blockLen) / r["v"] + p.margin, 1e-9)
check("station headway adds dwell", r["hStation"], r["hSignal"] + p.dwell, 1e-9)
check("capacity is 3600 / headway", r["capacity"], 3600 / r["hStation"], 1e-9)
check("minimum block = braking distance + train", r["minBlock"], r["dBrake"] + p.trainLen, 1e-9)

# 3. The numeric sweep finds the analytic peak v* = sqrt(2b(L_train + L_block)).
pts = sweep_speed(p, 20, 260, 0.5)
best = max(pts, key=lambda kv: kv[1])
check("sweep peak speed vs sqrt(2b(L_train+L_block))", best[0], peak_speed_kmh(p), 0.6)

# 4. Direction of the effects.
caps = [compute(replace(p, dwell=d))["capacity"] for d in (0, 30, 60, 120)]
assert all(caps[i] > caps[i + 1] for i in range(len(caps) - 1)), "capacity should fall as dwell grows"
print("PASS  capacity falls as dwell grows: " + ", ".join(f"{c:.1f}" for c in caps))

blocks = [compute(replace(p, blockLen=b))["capacity"] for b in (1200, 1500, 2500)]
assert blocks[0] > blocks[1] > blocks[2], "a longer block should cost capacity"
print("PASS  capacity falls as the block gets longer: " + ", ".join(f"{c:.1f}" for c in blocks))

at_peak = compute(replace(p, speedKmh=peak_speed_kmh(p)))["capacity"]
faster = compute(replace(p, speedKmh=250))["capacity"]
slower = compute(replace(p, speedKmh=60))["capacity"]
assert faster < at_peak, "beyond the peak, more speed should cost capacity"
assert slower < at_peak, "below the peak, less speed should cost capacity too"
print(f"PASS  the peak is a maximum: 60 km/h {slower:.1f}, {peak_speed_kmh(p):.0f} km/h {at_peak:.1f}, "
      f"250 km/h {faster:.1f}")

# 5. Too-short block is flagged.
short = compute(replace(p, blockLen=300))
assert short["blockTooShort"] is True
print("PASS  a 300 m block is flagged too short at 120 km/h")

# 6. Solver round-trip: at the returned dwell the target is met, 5% more dwell misses it.
for target in (18, 24):
    d = required_for("dwell", target, p)
    assert d is not None, f"no dwell reaches {target} trains/h"
    at = compute(replace(p, dwell=d))["capacity"]
    over = compute(replace(p, dwell=d * 1.05))["capacity"]
    ok = at >= target - 1e-6 and over < target
    print(f"{'PASS' if ok else 'FAIL'}  dwell solver for {target}/h: {d:.2f} s -> {at:.3f}/h, "
          f"5% more -> {over:.3f}/h")
    if not ok:
        failures.append(f"dwell solver {target}")

b = required_for("blockLen", 24, p)
assert b is not None, "no block length reaches 24 trains/h"
at = compute(replace(p, blockLen=b))["capacity"]
over = compute(replace(p, blockLen=b * 1.05))["capacity"]
ok = at >= 24 - 1e-6 and over < 24
print(f"{'PASS' if ok else 'FAIL'}  block solver for 24/h: {b:.0f} m -> {at:.3f}/h, 5% longer -> {over:.3f}/h")
if not ok:
    failures.append("block solver")

# 7. A dwell of zero cannot be beaten, and an impossible target returns None.
assert required_for("dwell", 1000, p) is None
print("PASS  an impossible target returns None")

print()
if failures:
    print(f"{len(failures)} FAILED: {failures}")
    sys.exit(1)
print("all checks passed")
