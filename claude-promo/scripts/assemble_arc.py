#!/usr/bin/env python3
"""Config-driven arc-promo assembler: hard cuts on a beat grid, per-shot
apex calibration (uniform zoom + translate, never stretch), optional grade
and per-shot text overlay PNGs, BGM mux.

Config JSON example:
{
  "fps": 30, "target_y": 412, "zoom": 1.18,
  "cuts": [1.367, 2.433, ...],            // cut times in seconds
  "duration_frames": 603,
  "order": ["s01", "s02", ...],           // len == len(cuts)+1
  "pool_apex": "pool_apex.json",          // from measure_arc.py --pool-dir
  "video_dirs": {"default": "raw_videos", "s03": "raw_videos_v2"},
  "text_dir": "text",                     // optional <id>.png overlays
  "text_overrides": {"32": "finale1"},    // optional index -> overlay name
  "grade": "eq=saturation=1.32:contrast=1.12:brightness=-0.07:gamma=0.90",
  "corrections": {"3": 44},               // per-index cy correction from re-measure
  "bgm": "bgm/bgm.wav", "out": "review/promo.mp4", "out_720p": "review/promo_720p.mp4",
  "work_dir": "review/seg"
}
Calibration: each shot picks the pool timestamp whose apex, after zoom and
clamped translation, lands closest to (960, target_y); reused shots prefer
timestamps >=2s away from previous picks. Iterate: assemble -> measure_arc.py
-> put per-shot apex deviations into "corrections" -> reassemble.
"""
import json, os, subprocess, sys

def main(cfg_path):
    cfg = json.load(open(cfg_path))
    fps = cfg.get("fps", 30); target_y = cfg.get("target_y", 412); z = cfg.get("zoom", 1.18)
    bounds = [0] + [round(t * fps) for t in cfg["cuts"]] + [cfg["duration_frames"]]
    order = cfg["order"]
    assert len(order) == len(bounds) - 1, (len(order), len(bounds) - 1)
    pool = json.load(open(cfg["pool_apex"]))
    if "pool" in pool:  # measure_arc.py output shape
        pool = {k: v["rows"] for k, v in pool["pool"].items()}
    grade = cfg.get("grade", "")
    W, H = int(1920 * z) // 2 * 2, int(1080 * z) // 2 * 2
    work = cfg.get("work_dir", "review/seg"); os.makedirs(work, exist_ok=True)
    corr = {int(k): v for k, v in cfg.get("corrections", {}).items()}
    used, segs, meta = {}, [], []
    for i, sid in enumerate(order):
        nf = bounds[i + 1] - bounds[i]
        rows = [r for r in pool[sid] if "y" in r and abs(r["x"] - 960) < 260]
        med_y = sorted(r["y"] for r in rows)[len(rows) // 2]
        def score(r):
            cy = min(max(r["y"] * z - target_y, 0), H - 1080)
            return abs(r["y"] * z - cy - target_y) + abs(r["x"] - 960) * 0.05 + abs(r["y"] - med_y) * 0.5
        rows.sort(key=score)
        prev = used.get(sid, [])
        pick = next((r for r in rows if all(abs(r["t"] - p) >= 2 for p in prev)), rows[0])
        used.setdefault(sid, []).append(pick["t"])
        cy = int(min(max(round(pick["y"] * z - target_y) + corr.get(i, 0), 0), H - 1080))
        cx = int(min(max(round(pick["x"] * z - 960), 0), W - 1920))
        seg = os.path.join(work, f"{i:02d}_{sid}.mp4"); segs.append(seg)
        calib = f"scale={W}:{H},crop=1920:1080:{cx}:{cy}" + (f",{grade}" if grade else "")
        vdir = cfg["video_dirs"].get(sid, cfg["video_dirs"]["default"])
        vid = os.path.join(vdir, sid + ".mp4")
        text_name = cfg.get("text_overrides", {}).get(str(i), sid)
        text = os.path.join(cfg["text_dir"], text_name + ".png") if cfg.get("text_dir") else None
        if text and os.path.exists(text):
            fc = f"[0:v]{calib},fps={fps},trim=end_frame={nf},setpts=PTS-STARTPTS[base];[base][1:v]overlay=0:0[v]"
            cmd = ["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", str(pick["t"]),
                   "-i", vid, "-i", text, "-filter_complex", fc, "-map", "[v]",
                   "-frames:v", str(nf), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", seg]
        else:
            fc = f"{calib},fps={fps},trim=end_frame={nf},setpts=PTS-STARTPTS"
            cmd = ["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", str(pick["t"]),
                   "-i", vid, "-vf", fc, "-frames:v", str(nf),
                   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", seg]
        subprocess.run(cmd, check=True)
        meta.append({"i": i, "id": sid, "src_t": pick["t"], "apex_y": pick["y"],
                     "apex_x": pick["x"], "cx": cx, "cy": cy, "frames": nf})
        print(i, sid, f"{bounds[i]/fps:.2f}-{bounds[i+1]/fps:.2f}", "src", pick["t"],
              "apex %.0f,%.0f" % (pick["y"], pick["x"]), flush=True)
    concat = os.path.join(work, "concat.txt")
    open(concat, "w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", concat,
                    "-i", cfg["bgm"], "-map", "0:v", "-map", "1:a", "-r", str(fps),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                    "-c:a", "aac", "-b:a", "192k", "-t", str(bounds[-1] / fps), cfg["out"]], check=True)
    if cfg.get("out_720p"):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cfg["out"], "-vf", "scale=1280:720",
                        "-c:v", "libx264", "-crf", "23", "-c:a", "aac", "-b:a", "128k",
                        cfg["out_720p"]], check=True)
    json.dump({"bounds_frames": bounds, "order": order, "shots": meta},
              open(os.path.join(work, "assemble_meta.json"), "w"), indent=1)
    print("done", cfg["out"])

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assemble_arc.json")
