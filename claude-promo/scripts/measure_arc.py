#!/usr/bin/env python3
"""Deterministic arc-promo measurement (no eyeballing).

Measures, with scripts only:
  - beat peaks in the BGM (spectral flux),
  - cut points in a rendered video (ffmpeg scene detection),
  - per-shot arc apex coordinates (background-distance boundary + parabola fit),
  - per-shot color stats (HSV saturation / brightness, R/B ratio).

Usage:
  python3 measure_arc.py --video promo.mp4 --bgm bgm.wav \
      [--cuts 1.367,2.433,...] [--order s01,s02,...] [--duration 20.1] \
      [--pool-dir raw_videos/] [--out report.json]

--cuts/--order describe the intended shot grid; without them, shot mids are
derived from detected cuts. --pool-dir additionally measures every clip in a
directory at several timestamps (apex drift), which is how you pick stable
segments and spot shots that must be regenerated.
Requires: ffmpeg, numpy, Pillow, scipy.
"""
import argparse, glob, json, os, re, subprocess, sys
import numpy as np
from PIL import Image

def frame(path, t, out="/tmp/measure_arc_frame.png"):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", path,
                    "-frames:v", "1", "-vf", "scale=960:540", out], check=True)
    return np.asarray(Image.open(out).convert("RGB").resize((1920, 1080))).astype(float)

def apex(img, ystart=330):
    """Arc apex in 1920x1080 coords: boundary where pixels leave the top
    background color, parabola fit over column boundary points."""
    im = img[::2, ::2]; ys = ystart // 2
    ref = np.median(im[150:165], axis=0)
    dist = np.sqrt(((im - ref[None, :, :]) ** 2).sum(axis=2))
    d = np.apply_along_axis(lambda c: np.convolve(c, np.ones(3) / 3, mode="same"), 0, dist)
    pts = []
    for x in range(180, 781, 10):
        col = d[ys:460, x]; y = None
        for i in np.where(col > 45)[0]:
            if col[i:i + 8].mean() > 45:
                y = ys + i; break
        if y:
            pts.append((x * 2, float(y * 2)))
    if len(pts) < 10:
        return None
    x = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts], float)
    m = np.ones(len(x), bool)
    for _ in range(3):
        c = np.polyfit(x[m] - 960, y[m], 2); r = y - np.polyval(c, x)
        m = np.abs(r) < max(25, 2.5 * np.median(np.abs(r[m])) + 10)
        if m.sum() < 10:
            break
    c = np.polyfit(x[m] - 960, y[m], 2)
    if c[0] <= 1e-6:  # flat/inverted: report highest boundary point, flag via curv
        i = np.argmin(y[m])
        return {"y": float(y[m][i]), "x": float(x[m][i]), "inliers": int(m.sum()),
                "pts": len(pts), "curv": float(c[0])}
    vx = -c[1] / (2 * c[0])
    return {"y": float(np.polyval(c, vx)), "x": float(vx + 960),
            "inliers": int(m.sum()), "pts": len(pts), "curv": float(c[0])}

def beats(bgm):
    from scipy.io import wavfile
    from scipy.signal import stft, find_peaks
    sr, x = wavfile.read(bgm)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = x.astype(float); x /= np.abs(x).max()
    f, t, Z = stft(x, sr, window="hann", nperseg=2048, noverlap=2048 - 256)
    mag = np.abs(Z)
    w = np.where(f < 250, 3., np.where(f < 2000, 1., 0.3))
    flux = np.concatenate([[0], np.sum(w[:, None] * np.maximum(np.diff(mag, axis=1), 0), axis=0)])
    flux /= flux.max()
    pk, pr = find_peaks(flux, distance=18, prominence=0.05)
    return [{"t": float(t[p]), "env": float(flux[p])} for p in pk]

def cuts(path, thr=0.25):
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf",
                          f"select='gt(scene,{thr})',metadata=print", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    r = []
    for v in [float(m) for m in re.findall(r"pts_time:([0-9.]+)", out)]:
        if not r or v - r[-1] > 0.1:
            r.append(v)
    return r

def stats(a):
    a = np.array(a, float)
    return {"n": len(a), "mean": float(a.mean()), "median": float(np.median(a)),
            "std": float(a.std()), "min": float(a.min()), "max": float(a.max()),
            "mad": float(np.median(np.abs(a - np.median(a))))}

def measure_video(path, bgm, bounds=None, order=None):
    pk = beats(bgm); c = cuts(path)
    diffs = []
    for v in c:
        near = min(pk, key=lambda p: abs(p["t"] - v))
        diffs.append({"cut": v, "peak": near["t"], "d_ms": (v - near["t"]) * 1000})
    d = np.array([x["d_ms"] for x in diffs]) if diffs else np.array([0.])
    b = bounds if bounds else [0] + c + [20.0]
    shots = []
    for i in range(len(b) - 1):
        t = (b[i] + b[i + 1]) / 2; img = frame(path, t); a = apex(img)
        hsv = np.asarray(Image.fromarray(img.astype("uint8")).convert("HSV")).astype(float)
        shots.append({"i": i, "id": order[i] if order and i < len(order) else None,
                      "t": round(t, 3), "apex": a,
                      "sat": float(hsv[:, :, 1].mean() / 255),
                      "val": float(hsv[:, :, 2].mean() / 255),
                      "rb": float(img[:, :, 0].mean() / max(img[:, :, 2].mean(), 1))})
    ys = [s["apex"]["y"] for s in shots if s["apex"]]
    xs = [s["apex"]["x"] for s in shots if s["apex"]]
    return {"video": path, "cuts_detected": c, "cut_vs_peak": diffs,
            "beat": {**stats(d), "meanabs": float(np.abs(d).mean()),
                     "maxabs": float(np.abs(d).max()),
                     "within33_pct": float((np.abs(d) <= 33).mean() * 100)},
            "apex_y": stats(ys), "apex_x": stats(xs), "shots": shots,
            "color": {k: stats([s[k] for s in shots]) for k in ["sat", "val", "rb"]}}

def measure_pool(pool_dir, times=(0.7, 1.7, 2.7, 3.7, 4.7, 5.7, 6.7)):
    """Apex per clip per timestamp -> drift; shots whose apex cannot be
    calibrated into range at any timestamp are regeneration candidates."""
    res = {}
    for vid in sorted(glob.glob(os.path.join(pool_dir, "*.mp4"))):
        sid = os.path.splitext(os.path.basename(vid))[0]; rows = []
        for t in times:
            a = apex(frame(vid, t)); rows.append({"t": t, **(a or {})})
        ys = [r["y"] for r in rows if "y" in r]
        res[sid] = {"rows": rows, "y_drift": (max(ys) - min(ys)) if ys else None}
        print(sid, "y_drift", round(res[sid]["y_drift"]) if ys else None,
              [(round(r["y"]), round(r["x"])) if "y" in r else None for r in rows])
    return res

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--video"); ap.add_argument("--bgm")
    ap.add_argument("--cuts", help="comma-separated intended cut times (s)")
    ap.add_argument("--order", help="comma-separated shot ids")
    ap.add_argument("--duration", type=float, default=20.1)
    ap.add_argument("--pool-dir")
    ap.add_argument("--out", default="measure_arc.json")
    a = ap.parse_args()
    out = {}
    if a.pool_dir:
        out["pool"] = measure_pool(a.pool_dir)
    if a.bgm and not a.video:
        out["beats"] = beats(a.bgm)
        print("beats", len(out["beats"]),
              " ".join("%.3f" % b["t"] for b in out["beats"]))
    if a.video and a.bgm:
        bounds = order = None
        if a.cuts:
            bounds = [0] + [float(v) for v in a.cuts.split(",")] + [a.duration]
        if a.order:
            order = a.order.split(",")
        out["video"] = measure_video(a.video, a.bgm, bounds, order)
        v = out["video"]
        print("cuts", len(v["cuts_detected"]),
              "beat meanabs %.0f maxabs %.0f within33 %.0f%% mean %+.0f" % (
                  v["beat"]["meanabs"], v["beat"]["maxabs"], v["beat"]["within33_pct"], v["beat"]["mean"]),
              "apexY med %.0f std %.0f mad %.0f range %.0f-%.0f" % (
                  v["apex_y"]["median"], v["apex_y"]["std"], v["apex_y"]["mad"],
                  v["apex_y"]["min"], v["apex_y"]["max"]),
              "sat %.3f val %.3f rb %.2f" % (
                  v["color"]["sat"]["mean"], v["color"]["val"]["mean"], v["color"]["rb"]["mean"]))
        for s in v["shots"]:
            if s["apex"]:
                print(s["i"], s["id"], "t=%.2f apexY=%.0f apexX=%.0f" % (s["t"], s["apex"]["y"], s["apex"]["x"]))
    json.dump(out, open(a.out, "w"), indent=1)
    print("wrote", a.out)
