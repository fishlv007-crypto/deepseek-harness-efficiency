# -*- coding: utf-8 -*-
"""contact_sheet.py —— 把一个或多个视频/图片做成等间隔抽帧对比拼版。

用法：
  python contact_sheet.py --out "compare.jpg" --title "鹈鹕骑自行车 · 模型对比" --frames 4 ^
      --labels "模型A|模型B" "a.mp4" "b.mp4"
  python contact_sheet.py --out "palace.jpg" --frames 5 --tile-width 420 "palace_seed1.mp4"
  （labels 用 | 分隔，数量与输入一致；不填用文件名）

每个视频一行、每行均匀抽 N 帧（默认 4；范围 6%~94% 时长）；图片按 1 格显示。
依赖：opencv-python、Pillow、numpy。Windows 下自动用微软雅黑粗体显示中文。
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    import cv2
except ImportError:
    print("错误：需要 opencv-python（pip install opencv-python）", file=sys.stderr)
    sys.exit(2)

BG = (15, 18, 32)
FG = (255, 255, 255)
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def _font(size):
    for p in (r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\simhei.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _fit(im, w, h):
    im = im.convert("RGB")
    iw, ih = im.size
    sc = min(w / iw, h / ih)
    nw, nh = max(1, int(iw * sc)), max(1, int(ih * sc))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    out = Image.new("RGB", (w, h), (0, 0, 0))
    out.paste(im2, ((w - nw) // 2, (h - nh) // 2))
    return out


def _extract(path, n, tw, th):
    ext = os.path.splitext(path)[1].lower()
    if ext in IMG_EXT:
        im = Image.open(path).convert("RGB")
        return [(_fit(im, tw, th), "")]
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError("无法打开视频：%s" % path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    if total <= 0:
        # 有些容器帧数不可靠：按 30fps 估算并顺序读
        fps = fps or 30.0
        cap.release()
        cap = cv2.VideoCapture(path)
        fr = []
        i = 0
        while True:
            ok, f = cap.read()
            if not ok:
                break
            if i % 30 == 0:
                fr.append((i / 30.0, f))
            i += 1
        cap.release()
        if not fr:
            raise RuntimeError("视频没有可读帧：%s" % path)
        total = i
        sel = [int(round(k * (len(fr) - 1) / max(n - 1, 1))) for k in range(n)] if n > 1 else [len(fr) // 2]
        picks = [fr[j] for j in sel]
    else:
        if n == 1:
            poss = [int(total * 0.5)]
        else:
            poss = [int(total * (0.06 + 0.88 * k / (n - 1))) for k in range(n)]
        picks = []
        for p in poss:
            p = max(0, min(total - 1, p))
            cap.set(cv2.CAP_PROP_POS_FRAMES, p)
            ok, f = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, p - 1))
                ok, f = cap.read()
            if not ok:
                continue
            picks.append(((p / fps) if fps else 0.0, f))
        cap.release()
        if not picks:
            raise RuntimeError("视频抽帧失败：%s" % path)
    tiles = []
    for t, f in picks:
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        tiles.append((_fit(im, tw, th), "%.1fs" % t))
    return tiles


def _draw_time_tile(tile, text, font):
    if not text:
        return tile
    im = tile.copy()
    d = ImageDraw.Draw(im)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.rectangle([8, tile.height - th - 16, 8 + tw + 12, tile.height - 8], fill=(0, 0, 0))
    d.text((14, tile.height - th - 12), text, font=font, fill=FG)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--frames", type=int, default=4, help="每个视频抽帧数（默认 4）")
    ap.add_argument("--tile-width", type=int, default=480)
    ap.add_argument("--tile-height", type=int, default=270)
    ap.add_argument("--labels", default="", help="用 | 分隔，数量与输入一致")
    ap.add_argument("--quality", type=int, default=92)
    a = ap.parse_args()
    labels = [x.strip() for x in a.labels.split("|")] if a.labels else []
    n = max(1, a.frames)
    rows = []
    for i, path in enumerate(a.inputs):
        label = labels[i] if i < len(labels) and labels[i] else os.path.basename(path)
        try:
            tiles = _extract(path, n, a.tile_width, a.tile_height)
        except Exception as e:
            print("错误：" + str(e), file=sys.stderr)
            return 2
        rows.append((label, tiles))
    title_font = _font(28)
    label_font = _font(22)
    small_font = _font(16)
    top = 58 if a.title else 18
    label_h, time_h, gap = 38, 6, 8
    W = max(len(t) for _, t in rows) * (a.tile_width + gap) - gap + 32
    H = top + sum(label_h + a.tile_height + 10 + 6 for _ in rows) + 10
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    if a.title:
        d.text((16, 12), a.title, font=title_font, fill=(255, 226, 90))
    y = top
    for label, tiles in rows:
        d.text((16, y + 4), label, font=label_font, fill=FG)
        y += label_h
        x = 16
        for k in range(n):
            if k < len(tiles):
                tile, tm = tiles[k]
                sheet.paste(_draw_time_tile(tile, tm, small_font), (x, y))
            x += a.tile_width + gap
        y += a.tile_height + 10 + 6
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=a.quality)
    print("saved %s  (%dx%d, %d inputs, %d frames each)" % (a.out, W, H, len(rows), n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
