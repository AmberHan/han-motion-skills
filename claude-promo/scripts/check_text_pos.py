#!/usr/bin/env python3
"""压字 PNG 文字位置校验：逐张量中文行/英文行的包围盒，查上下不一致。

全幅压字图（透明底、白色字）逐镜叠加时，生成参数只要有一镜不一致，
文字就会在切镜时上下跳一截，目检很容易漏。组装前先跑本脚本量一遍。

用法:
    python3 check_text_pos.py <text目录> [更多目录...]
    python3 check_text_pos.py text/ --tol-top 3 --tol-cx 4

达标线（默认，中段镜相对全组中位数）:
  中文行顶偏差 <= ±3px，英文行顶 <= ±3px，中心 x 偏差 <= ±4px
  （相对画幅中心）。文件名含 finale/opening 或字高 >80px 的大字镜
  单独列出，不参与中段统计。

量法: 白色字像素 (RGB>200 且 alpha>200) 的行投影按间隙分行
（上=中文行，下=英文行）。有不合格镜时退出码为 1。
"""
import argparse
import glob
import os
import statistics
import sys

import numpy as np
from PIL import Image


def measure(path):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(int)
    mask = (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] > 200) & (a[..., 3] > 200)
    rows = np.where(mask.any(axis=1))[0]
    if len(rows) == 0:
        return None
    lines = []
    start = prev = rows[0]
    for r in rows[1:]:
        if r - prev > 8:  # 行间隙 >8px 断开
            lines.append((start, prev))
            start = r
        prev = r
    lines.append((start, prev))
    out = {"file": os.path.basename(path), "width": a.shape[1], "lines": []}
    for y0, y1 in lines:
        sub = mask[y0:y1 + 1]
        cols = np.where(sub.any(axis=0))[0]
        out["lines"].append({
            "top": int(y0), "bot": int(y1), "h": int(y1 - y0 + 1),
            "cx": float((cols[0] + cols[-1]) / 2),
            "w": int(cols[-1] - cols[0] + 1),
        })
    return out


def check(d, tol_top, tol_cx):
    files = sorted(glob.glob(os.path.join(d, "*.png")))
    print(f"\n== {d} ({len(files)} 张) ==")
    print(f"{'file':16s} {'CN顶':>5s} {'CN底':>5s} {'CN高':>5s} {'CN中心x':>8s} "
          f"{'CN宽':>5s} {'EN顶':>5s} {'EN底':>5s} {'EN高':>5s}")
    rows = []
    for f in files:
        m = measure(f)
        if not m or len(m["lines"]) < 1:
            print(f"{os.path.basename(f):16s} 无字")
            continue
        cn = m["lines"][0]
        en = m["lines"][1] if len(m["lines"]) > 1 else None
        special = any(k in m["file"] for k in ("finale", "opening")) or cn["h"] > 80
        rows.append((m["file"], cn, en, special, m["width"]))
        print(f"{m['file']:16s} {cn['top']:5d} {cn['bot']:5d} {cn['h']:5d} "
              f"{cn['cx']:8.1f} {cn['w']:5d} "
              + (f"{en['top']:5d} {en['bot']:5d} {en['h']:5d}" if en else "    -     -     -")
              + ("  [大字]" if special else ""))
    ok = True
    mid = [r for r in rows if not r[3]]
    if len(mid) >= 3:
        vals = [r[1]["top"] for r in mid]
        med = statistics.median(vals)
        bad = [(r[0], r[1]["top"] - med) for r in mid if abs(r[1]["top"] - med) > tol_top]
        print(f"中段{len(mid)}镜 CN顶 中位={med:.0f} 范围={min(vals)}..{max(vals)} "
              f"极差={max(vals) - min(vals)}px 超±{tol_top}px: {bad or '无'}")
        ok = ok and not bad
        vals = [r[1]["h"] for r in mid]
        print(f"         CN高 中位={statistics.median(vals):.0f} 范围={min(vals)}..{max(vals)}")
        center = mid[0][4] / 2
        bad = [(r[0], round(r[1]["cx"] - center, 1)) for r in mid
               if abs(r[1]["cx"] - center) > tol_cx]
        vals = [r[1]["cx"] for r in mid]
        print(f"         CN中心x 范围={min(vals):.1f}..{max(vals):.1f} "
              f"(目标{center:.0f}) 超±{tol_cx}px: {bad or '无'}")
        ok = ok and not bad
        ens = [r for r in mid if r[2]]
        if ens:
            vals = [r[2]["top"] for r in ens]
            med = statistics.median(vals)
            bad = [(r[0], r[2]["top"] - med) for r in ens if abs(r[2]["top"] - med) > tol_top]
            print(f"         EN顶 中位={med:.0f} 范围={min(vals)}..{max(vals)} "
                  f"极差={max(vals) - min(vals)}px 超±{tol_top}px: {bad or '无'}")
            ok = ok and not bad
    print("结果:", "达标" if ok else "有不合格镜，按固定参数重生后复测")
    return ok


def main():
    ap = argparse.ArgumentParser(description="压字 PNG 文字位置校验")
    ap.add_argument("dirs", nargs="+", help="压字 PNG 目录（可多个）")
    ap.add_argument("--tol-top", type=float, default=3, help="行顶偏差达标线 px（默认 3）")
    ap.add_argument("--tol-cx", type=float, default=4, help="中心 x 偏差达标线 px（默认 4）")
    args = ap.parse_args()
    ok = all([check(d, args.tol_top, args.tol_cx) for d in args.dirs])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
