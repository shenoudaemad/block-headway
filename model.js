/* block-headway: how many trains an hour can a signalled line carry?
 *
 * Simplified fixed-block headway model, all distances in metres, speeds in m/s
 * internally, times in seconds.
 *
 *   braking distance      d_b = v^2 / (2b)
 *   signal headway        h_s = t_r + (d_b + L_train + L_block) / v
 *   station headway       h_st = h_s + dwell
 *   capacity              C   = 3600 / h_st          (trains per hour, one direction)
 *
 * The headway falls with speed while the braking distance is small and rises
 * once it dominates, so capacity peaks at v* = sqrt(2b(L_train + L_block)).
 *
 * Works in the browser (window.BlockHeadway) and in node (module.exports).
 */
(function (root) {
  'use strict';

  var DEFAULTS = {
    speedKmh: 120,     // line speed
    brake: 0.6,        // service braking deceleration, m/s^2
    react: 3,          // sighting + brake build-up + driver reaction, s
    trainLen: 200,     // train length, m
    blockLen: 1500,    // fixed block / signal section length, m
    dwell: 45,         // station dwell, s
    margin: 20         // extra separation margin, s
  };

  function toMs(kmh) { return kmh / 3.6; }

  function compute(p) {
    var v = toMs(p.speedKmh);
    var dBrake = v * v / (2 * p.brake);
    var tClear = (dBrake + p.trainLen + p.blockLen) / v;
    var hSignal = p.react + tClear + p.margin;
    var hStation = hSignal + p.dwell;
    var capacity = 3600 / hStation;
    var minBlock = dBrake + p.trainLen;          // block must at least hold the braking distance and the train
    return {
      params: p,
      v: v,
      dBrake: dBrake,
      tClear: tClear,
      hSignal: hSignal,
      hStation: hStation,
      capacity: capacity,
      minBlock: minBlock,
      blockTooShort: p.blockLen < minBlock,
      // share of the station headway that is pure running separation
      runningShare: hSignal / hStation
    };
  }

  function simulate(options) {
    var p = {}, k;
    for (k in DEFAULTS) { if (DEFAULTS.hasOwnProperty(k)) p[k] = DEFAULTS[k]; }
    if (options) { for (k in options) { if (options.hasOwnProperty(k) && options[k] !== undefined) p[k] = options[k]; } }
    return compute(p);
  }

  // v* = sqrt(2 b (L_train + L_block)), returned in km/h
  function peakSpeed(p) {
    return 3.6 * Math.sqrt(2 * p.brake * (p.trainLen + p.blockLen));
  }

  function sweepSpeed(options, loKmh, hiKmh, step) {
    var p = {}, k;
    for (k in DEFAULTS) { if (DEFAULTS.hasOwnProperty(k)) p[k] = DEFAULTS[k]; }
    if (options) { for (k in options) { if (options.hasOwnProperty(k)) p[k] = options[k]; } }
    loKmh = loKmh === undefined ? 20 : loKmh;
    hiKmh = hiKmh === undefined ? 220 : hiKmh;
    step = step === undefined ? 2 : step;
    var out = [], v;
    for (v = loKmh; v <= hiKmh + 1e-9; v += step) {
      var q = {}, kk;
      for (kk in p) { if (p.hasOwnProperty(kk)) q[kk] = p[kk]; }
      q.speedKmh = v;
      out.push({ speedKmh: v, capacity: compute(q).capacity });
    }
    return out;
  }

  // Value of one input that just reaches a target capacity (trains/h).
  // kind: 'dwell' -> the most dwell allowed; 'blockLen' -> the longest block allowed
  // (never below braking distance + train); 'brake' -> the least braking allowed.
  function requiredFor(kind, targetCapacity, options) {
    var p = {}, k;
    for (k in DEFAULTS) { if (DEFAULTS.hasOwnProperty(k)) p[k] = DEFAULTS[k]; }
    if (options) { for (k in options) { if (options.hasOwnProperty(k)) p[k] = options[k]; } }

    function cap(v) {
      var q = {}, kk;
      for (kk in p) { if (p.hasOwnProperty(kk)) q[kk] = p[kk]; }
      q[kind] = v;
      return compute(q).capacity;
    }

    if (kind === 'dwell') {
      // less dwell is better: find the largest dwell that still meets the target
      if (cap(0) < targetCapacity) { return null; }
      var lo = 0, hi = 900;
      if (cap(hi) >= targetCapacity) { return hi; }
      for (var i = 0; i < 50; i++) {
        var mid = (lo + hi) / 2;
        if (cap(mid) >= targetCapacity) { lo = mid; } else { hi = mid; }
      }
      return lo;
    }

    if (kind === 'blockLen') {
      // a longer block always costs capacity, and it can never be shorter than
      // the braking distance plus the train
      var minBlock = compute(p).minBlock;
      if (cap(minBlock) < targetCapacity) { return null; }
      var loB = minBlock, hiB = 20000;
      if (cap(hiB) >= targetCapacity) { return hiB; }
      for (var j = 0; j < 60; j++) {
        var mB = (loB + hiB) / 2;
        if (cap(mB) >= targetCapacity) { loB = mB; } else { hiB = mB; }
      }
      return loB;
    }

    // braking rate: more is better
    var a = 0.1, b = 3;
    if (cap(b) < targetCapacity) { return null; }
    if (cap(a) >= targetCapacity) { return a; }
    for (var k2 = 0; k2 < 60; k2++) {
      var m2 = (a + b) / 2;
      if (cap(m2) >= targetCapacity) { b = m2; } else { a = m2; }
    }
    return b;
  }

  var api = {
    DEFAULTS: DEFAULTS,
    simulate: simulate,
    peakSpeed: peakSpeed,
    sweepSpeed: sweepSpeed,
    requiredFor: requiredFor
  };

  if (typeof module !== 'undefined' && module.exports) { module.exports = api; }
  root.BlockHeadway = api;
})(typeof window !== 'undefined' ? window : globalThis);
