"""block-headway: the same fixed-block headway model as model.js, in Python.

    python3 model.py
    python3 model.py --speed 160 --block 1200 --dwell 60 --brake 0.5
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, replace, asdict


@dataclass
class Line:
    speedKmh: float = 120.0
    brake: float = 0.6
    react: float = 3.0
    trainLen: float = 200.0
    blockLen: float = 1500.0
    dwell: float = 45.0
    margin: float = 20.0


def compute(p: Line) -> dict:
    v = p.speedKmh / 3.6
    d_brake = v * v / (2 * p.brake)
    t_clear = (d_brake + p.trainLen + p.blockLen) / v
    h_signal = p.react + t_clear + p.margin
    h_station = h_signal + p.dwell
    return {
        "v": v,
        "dBrake": d_brake,
        "tClear": t_clear,
        "hSignal": h_signal,
        "hStation": h_station,
        "capacity": 3600.0 / h_station,
        "minBlock": d_brake + p.trainLen,
        "blockTooShort": p.blockLen < d_brake + p.trainLen,
        "runningShare": h_signal / h_station,
    }


def peak_speed_kmh(p: Line) -> float:
    """Speed at which the headway is shortest: v* = sqrt(2b(L_train + L_block))."""
    return 3.6 * (2 * p.brake * (p.trainLen + p.blockLen)) ** 0.5


def sweep_speed(p: Line, lo: float = 20.0, hi: float = 220.0, step: float = 2.0):
    out = []
    v = lo
    while v <= hi + 1e-9:
        out.append((v, compute(replace(p, speedKmh=v))["capacity"]))
        v += step
    return out


def required_for(kind: str, target: float, p: Line):
    """Smallest change that reaches `target` trains/h (for dwell: the largest dwell that still does)."""

    def cap(v):
        return compute(replace(p, **{kind: v}))["capacity"]

    if kind == "dwell":
        if cap(0.0) < target:
            return None
        if cap(900.0) >= target:
            return 900.0
        lo, hi = 0.0, 900.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if cap(mid) >= target:
                lo = mid
            else:
                hi = mid
        return lo

    if kind == "blockLen":
        # a longer block always costs capacity, and never below braking distance + train
        lo = compute(p)["minBlock"]
        hi = 20000.0
        if cap(lo) < target:
            return None
        if cap(hi) >= target:
            return hi
        for _ in range(60):
            mid = (lo + hi) / 2
            if cap(mid) >= target:
                lo = mid
            else:
                hi = mid
        return lo

    lo, hi = 0.1, 3.0
    if cap(hi) < target:
        return None
    if cap(lo) >= target:
        return lo
    for _ in range(60):
        mid = (lo + hi) / 2
        if cap(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi


def main() -> None:
    ap = argparse.ArgumentParser(description="Fixed-block headway and line capacity.")
    ap.add_argument("--speed", type=float, help="line speed, km/h")
    ap.add_argument("--brake", type=float, help="service braking deceleration, m/s^2")
    ap.add_argument("--react", type=float, help="reaction and brake build-up time, s")
    ap.add_argument("--train", type=float, help="train length, m")
    ap.add_argument("--block", type=float, help="block section length, m")
    ap.add_argument("--dwell", type=float, help="station dwell, s")
    ap.add_argument("--margin", type=float, help="separation margin, s")
    ap.add_argument("--target", type=float, default=20.0, help="capacity to solve for, trains/h")
    args = ap.parse_args()

    p = Line()
    for name, attr in [("speed", "speedKmh"), ("brake", "brake"), ("react", "react"),
                       ("train", "trainLen"), ("block", "blockLen"),
                       ("dwell", "dwell"), ("margin", "margin")]:
        v = getattr(args, name)
        if v is not None:
            p = replace(p, **{attr: v})

    r = compute(p)
    print("line:", {k: v for k, v in asdict(p).items()})
    print(f"braking distance       {r['dBrake']:.0f} m")
    print(f"block must be at least {r['minBlock']:.0f} m "
          f"({'TOO SHORT: ' + format(p.blockLen, '.0f') + ' m' if r['blockTooShort'] else 'block is long enough'})")
    print(f"signal headway         {r['hSignal']:.1f} s")
    print(f"headway with dwell     {r['hStation']:.1f} s")
    print(f"capacity               {r['capacity']:.1f} trains/h one direction")
    print(f"shortest headway at    {peak_speed_kmh(p):.0f} km/h")
    print()
    print(f"to reach {args.target:.0f} trains/h you would need:")
    for kind, unit in (("dwell", "s dwell at most"), ("blockLen", "m block at most"), ("brake", "m/s^2 braking at least")):
        v = required_for(kind, args.target, p)
        print(f"  {kind:<9} " + ("impossible at this speed" if v is None else f"{v:.3g} {unit}"))


if __name__ == "__main__":
    main()
