# -*- coding: utf-8 -*-
"""check_deliverable.py —— 通用交付物一次性轻量校验（DeepSeek Harness 高效交付 Skill）。

用法：
  python check_deliverable.py <文件或目录> [更多文件...]

做格式级硬检查：存在/非空/占位符、MP4 原子与解码、WAV 头与时长、图片可打开、JSON、ZIP/Office、CSV、代码语法。
它不替代领域验收（内容正确性仍按任务卡清单人工/脚本核对）。
退出码：0 = 没有硬错误（可能有 WARN）；1 = 有 FAIL。
"""
import ast
import csv
import json
import os
import subprocess
import sys
import wave
import zipfile

TEXT_EXT = {".md", ".txt", ".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".css", ".yml", ".yaml", ".ini", ".cfg",
            ".toml", ".sh", ".ps1", ".bat", ".cmd", ".sql", ".r", ".java", ".c", ".cpp", ".h", ".log", ".srt", ".xml"}
PLACEHOLDERS = ("TODO", "TBD", "FIXME", "PLACEHOLDER", "待补充", "待完善", "示例占位", "lorem ipsum")


def _fmt_size(n):
    return "%.2f MB" % (n / 1048576.0) if n >= 1048576 else "%.1f KB" % (n / 1024.0)


def _check_mp4(path, size):
    with open(path, "rb") as fh:
        blob = fh.read()
    has_ftyp, has_moov, has_mdat = blob.find(b"ftyp") >= 0, blob.find(b"moov") >= 0, blob.find(b"mdat") >= 0
    notes = ["ftyp=%s moov=%s mdat=%s" % (has_ftyp, has_moov, has_mdat)]
    fails, warns = [], []
    if not (has_ftyp and has_moov and has_mdat):
        fails.append("MP4 原子不完整（缺 ftyp/moov/mdat）")
    try:
        import cv2
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            fails.append("OpenCV 无法打开视频")
        else:
            frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
            w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            ok, fr = cap.read()
            cap.release()
            notes.append("video=%dx%d %.3gfps frames=%d dur=%.2fs first_frame=%s" %
                         (w, h, fps, frames, (frames / fps if fps else 0), bool(ok)))
            if not ok:
                fails.append("首帧无法解码")
            if frames <= 0:
                warns.append("帧数为 0 或不可读")
    except ImportError:
        warns.append("未安装 cv2，跳过解码检查")
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        cp = subprocess.run([exe, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=20)
        txt = cp.stderr.decode("utf-8", "replace")
        streams = [ln.strip() for ln in txt.splitlines() if "Stream #" in ln]
        notes.append("streams=" + str(len(streams)) + (" audio=yes" if any("Audio:" in s for s in streams) else " audio=no"))
    except Exception as e:
        warns.append("ffmpeg 检查跳过：%r" % (e,))
    return fails, warns, "; ".join(notes)


def _check_file(path):
    ext = os.path.splitext(path)[1].lower()
    fails, warns, notes = [], [], []
    if not os.path.exists(path):
        return ["文件不存在"], [], ""
    if not os.path.isfile(path):
        return ["不是普通文件"], [], ""
    size = os.path.getsize(path)
    if size == 0:
        return ["文件为空（0 字节）"], [], ""
    notes.append(_fmt_size(size))
    if ext in (".mp4", ".m4v"):
        f, w, note = _check_mp4(path, size)
        fails += f
        warns += w
        notes.append(note)
    elif ext == ".mov":
        try:
            with open(path, "rb") as fh:
                blob = fh.read(64)
            if b"ftyp" not in blob and b"moov" not in open(path, "rb").read():
                warns.append("MOV 未识别到常见原子，建议用播放器/ffprobe 再确认")
        except Exception as e:
            warns.append("MOV 检查跳过：%r" % (e,))
    elif ext == ".wav":
        try:
            with wave.open(path, "rb") as w:
                notes.append("wav ch=%d rate=%d dur=%.2fs" % (w.getnchannels(), w.getframerate(),
                                                               w.getnframes() / max(w.getframerate(), 1)))
        except Exception as e:
            fails.append("WAV 无法解析：%s" % e)
    elif ext in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"):
        try:
            from PIL import Image
            with Image.open(path) as im:
                im.verify()
            with Image.open(path) as im:
                notes.append("image=%dx%d" % im.size)
        except ImportError:
            warns.append("未安装 Pillow，跳过图片解码检查")
        except Exception as e:
            fails.append("图片无法打开：%s" % e)
    elif ext == ".json":
        try:
            with open(path, encoding="utf-8-sig") as fh:
                json.load(fh)
        except Exception as e:
            fails.append("JSON 解析失败：%s" % e)
    elif ext == ".csv":
        try:
            with open(path, encoding="utf-8-sig", newline="") as fh:
                rows = sum(1 for _ in csv.reader(fh))
            notes.append("csv_rows=%d" % rows)
            if rows < 1:
                fails.append("CSV 为空")
        except Exception as e:
            fails.append("CSV 解析失败：%s" % e)
    elif ext in (".zip", ".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp", ".epub"):
        try:
            with zipfile.ZipFile(path) as z:
                bad = z.testzip()
            if bad:
                fails.append("压缩包损坏：%s" % bad)
            if ext in (".docx", ".xlsx", ".pptx"):
                with zipfile.ZipFile(path) as z:
                    names = set(z.namelist())
                if "[Content_Types].xml" not in names:
                    fails.append("Office 文件缺少 [Content_Types].xml")
        except Exception as e:
            fails.append("ZIP/Office 包无法解析：%s" % e)
    elif ext in TEXT_EXT:
        try:
            with open(path, "rb") as fh:
                raw = fh.read(4 * 1024 * 1024)
            text = raw.decode("utf-8-sig", "replace")
            nonblank = [ln for ln in text.splitlines() if ln.strip()]
            notes.append("lines=%d chars=%d" % (len(text.splitlines()), len(text)))
            if not nonblank:
                fails.append("文本只有空白")
            up = text.upper()
            hits = [w for w in PLACEHOLDERS if w.upper() in up]
            if hits:
                warns.append("检测到占位/未完成标记：" + ",".join(hits[:5]))
            if ext == ".py":
                try:
                    ast.parse(text)
                except SyntaxError as e:
                    fails.append("Python 语法错误：第 %s 行 %s" % (e.lineno, e.msg))
        except Exception as e:
            warns.append("文本读取异常：%r" % (e,))
    else:
        notes.append("按文件存在/非空检查（未做该格式专项校验）")
    return fails, warns, "; ".join(n for n in notes if n)


def main():
    if len(sys.argv) < 2:
        print("用法：python check_deliverable.py <文件或目录> [更多文件...]")
        return 2
    targets = []
    for a in sys.argv[1:]:
        p = os.path.abspath(a)
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                q = os.path.join(p, name)
                if os.path.isfile(q):
                    targets.append(q)
        else:
            targets.append(p)
    if not targets:
        print("没有可检查的文件")
        return 1
    any_fail = False
    for p in targets:
        fails, warns, notes = _check_file(p)
        status = "FAIL" if fails else ("WARN" if warns else "OK  ")
        print("[%s] %s  %s" % (status, p, ("· " + notes) if notes else ""))
        for f in fails:
            print("        ✗ " + f)
        for w in warns:
            print("        ! " + w)
        if fails:
            any_fail = True
    print("\n结果：%s（%d 个文件）" % ("有硬错误，需修" if any_fail else "通过硬检查", len(targets)))
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
