# -*- coding: utf-8 -*-
"""video_audit.py —— 视频技术体检：时长/分辨率/fps/音轨/黑屏/冻结比例。

用法：python video_audit.py <视频1> [<视频2> ...] [--json report.json]
也能直接读取图片（打印尺寸）。
"""
import argparse
import json
import os
import subprocess
import sys

try:
    import cv2
    import numpy as np
except ImportError:
    print("错误：需要 opencv-python 与 numpy", file=sys.stderr)
    sys.exit(2)

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def ffmpeg_streams(path):
    try:
        import imageio_ffmpeg
        cp = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", path],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        txt = cp.stderr.decode("utf-8", "replace")
        streams = [ln.strip() for ln in txt.splitlines() if "Stream #" in ln]
        return streams
    except Exception as e:
        return ["(流信息检查跳过: %r)" % (e,)]


def audit(path):
    info = {"file": os.path.abspath(path), "exists": os.path.exists(path), "ok": False}
    if not info["exists"]:
        info["error"] = "文件不存在"
        return info
    ext = os.path.splitext(path)[1].lower()
    info["size_mb"] = round(os.path.getsize(path) / 1048576.0, 2)
    if ext in IMG_EXT:
        try:
            from PIL import Image
            with Image.open(path) as im:
                info.update(ok=True, kind="image", width=im.width, height=im.height)
        except Exception as e:
            info["error"] = "图片打不开：%r" % (e,)
        return info
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        info["error"] = "OpenCV 无法打开视频"
        return info
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    info.update(kind="video", width=w, height=h, fps=round(fps, 3), frames=frames,
                duration=round(frames / fps, 2) if fps else None)
    step = max(1, int(round(fps / 6.0))) if fps > 8 else max(1, frames // 60 or 1)
    prev = None
    sampled = black = static = 0
    brightness = []
    idx = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if idx % step == 0:
            small = cv2.resize(fr, (160, 90), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            b = float(gray.mean())
            brightness.append(b)
            sampled += 1
            if b < 12.0:
                black += 1
            if prev is not None and float(np.mean(cv2.absdiff(gray, prev))) < 0.8:
                static += 1
            prev = gray
        idx += 1
    cap.release()
    info["decoded_frames"] = idx
    info["ok"] = idx > 0
    if not info["ok"]:
        info["error"] = "没有可解码帧"
        return info
    info["sampled"] = sampled
    info["black_ratio"] = round(black / sampled, 3) if sampled else None
    info["static_ratio"] = round(static / max(sampled - 1, 1), 3) if sampled else None
    info["mean_brightness"] = round(sum(brightness) / len(brightness), 1) if brightness else None
    streams = ffmpeg_streams(path)
    info["audio"] = any("Audio:" in s for s in streams)
    info["stream_lines"] = [s[:160] for s in streams if s.startswith("Stream") or "Audio:" in s or "Video:" in s][:4]
    flags = []
    if info["black_ratio"] and info["black_ratio"] > 0.35:
        flags.append("黑屏比例偏高")
    if info["static_ratio"] and info["static_ratio"] > 0.35:
        flags.append("冻结/静止比例偏高")
    if info.get("duration") and info["duration"] <= 0:
        flags.append("时长异常")
    info["flags"] = flags
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    results = []
    any_fail = False
    for f in a.files:
        info = audit(f)
        results.append(info)
        print("=" * 78)
        print(os.path.basename(f), "  [%s]" % ("OK" if info.get("ok") else "FAIL"))
        if not info.get("ok"):
            print("  ✗", info.get("error"))
            any_fail = True
            continue
        if info["kind"] == "image":
            print("  图片 %dx%d  %.2f MB" % (info["width"], info["height"], info["size_mb"]))
            continue
        print("  %dx%d  %.3gfps  %s帧  %.2fs  %.2f MB  audio=%s" %
              (info["width"], info["height"], info["fps"], info["frames"], info.get("duration") or 0, info["size_mb"],
               "yes" if info["audio"] else "no"))
        print("  解码=%d帧  抽样=%d  平均亮度=%.1f  黑屏=%.0f%%  冻结=%.0f%%" %
              (info["decoded_frames"], info["sampled"], info["mean_brightness"] or 0,
               100 * (info["black_ratio"] or 0), 100 * (info["static_ratio"] or 0)))
        if info["flags"]:
            print("  ! 注意：" + "；".join(info["flags"]))
        for s in info["stream_lines"]:
            print("    " + s)
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=1)
        print("\n已写 %s" % a.json)
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
