# -*- coding: utf-8 -*-
"""new_eval_project.py —— 30 秒创建模型评测工程（固定金标准题）。

用法：
   python new_eval_project.py --project ./eval_xxx --model "Model-X" --tasks all --seeds 1
  python new_eval_project.py --project ... --model "Model-X" --tasks pelican,palace,station --seeds 3

生成：
  eval_plan.md / scores.csv / report.md
  tasks/<slug>/prompt.txt, checks.md, outputs/
"""
import argparse
import csv
import datetime
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "references", "golden_tests.json")
HEADER = ["task", "model", "seed", "run_date", "prompt_adherence", "consistency", "motion_physics", "camera",
          "stability", "visual", "audio", "tech", "weighted_total", "tech_pass", "fatal_issue", "elapsed_s",
          "queue_s", "cost", "notes"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--tasks", default="all", help="all 或逗号分隔的 key：pelican,palace,station")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--date", default="")
    ap.add_argument("--force", action="store_true", help="目标目录已有同一工程文件时覆盖")
    a = ap.parse_args()
    if a.seeds < 1:
        print("错误：--seeds 至少为 1", file=sys.stderr)
        return 2
    with open(DATA, encoding="utf-8") as fh:
        data = json.load(fh)
    tasks = data["tasks"]
    keys = list(tasks.keys()) if a.tasks.strip().lower() == "all" else [x.strip() for x in a.tasks.split(",") if x.strip()]
    bad = [k for k in keys if k not in tasks]
    if bad:
        print("错误：未知任务 %s；可选：all 或 %s" % (bad, ",".join(tasks.keys())), file=sys.stderr)
        return 2
    proj = os.path.abspath(a.project)
    if os.path.exists(proj) and os.listdir(proj) and not a.force:
        # 只拒绝覆盖本脚本的生成物，允许向已有目录新增/续跑
        existing = [f for f in ("eval_plan.md", "scores.csv", "report.md") if os.path.exists(os.path.join(proj, f))]
        if existing:
            print("错误：%s 已有评测工程文件 %s；确认覆盖请加 --force。" % (proj, existing), file=sys.stderr)
            return 2
    os.makedirs(proj, exist_ok=True)
    date = a.date or datetime.date.today().isoformat()
    defaults = data.get("defaults", {})
    for k in keys:
        t = tasks[k]
        tdir = os.path.join(proj, "tasks", t["slug"])
        os.makedirs(os.path.join(tdir, "outputs"), exist_ok=True)
        prompt_txt = (
            "任务：%s\n目标：%s\n统一规格：画幅 %s / %s fps；本题基础时长 %s 秒；种子数 %d\n\n"
            "【固定文生视频提示词】\n%s\n\n【图生视频提示词（仅图生/首尾帧模型使用，需统一参考图）】\n%s\n\n"
            "【记录】模型：%s；实际时长/分辨率/fps/种子/参考图/耗时/费用/平台水印限制：填到 eval_plan.md。\n"
            "输出放到本目录 outputs/ 下：seed_1.mp4、seed_2.mp4 ...\n"
            % (t["name"], t["goal"], defaults.get("aspect", "16:9"), defaults.get("fps", 24), t["duration"], a.seeds,
               t["prompt"], t.get("i2v_prompt", ""), a.model))
        with open(os.path.join(tdir, "prompt.txt"), "w", encoding="utf-8") as fh:
            fh.write(prompt_txt)
        checks = ["# %s · 验收检查\n\n目标：%s\n\n## 画面/内容硬检查\n" % (t["name"], t["goal"])]
        checks += ["- [ ] " + c for c in t["checks"]]
        checks += ["\n## 一票否决\n"] + ["- " + c for c in t.get("fatal", [])]
        checks += ["\n## 技术硬门\n- [ ] 能正常打开/播放；时长/分辨率/fps 与统一设置一致或已记录差异\n"
                   "- [ ] 非黑屏/纯色/冻结，首中尾均可解码\n"
                   "- [ ] 无意外叠加文字/字幕/水印/标志（平台强制水印单独记平台项）\n"]
        with open(os.path.join(tdir, "checks.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(checks) + "\n")
    # eval_plan.md
    plan = ["# 模型评测计划\n",
            "- 评测日期：%s\n- 模型/版本/入口：%s\n- 种子数：%d\n- 统一规格：%s / %sfps（时长按题）\n- 模式：文生视频（若用图生/首尾帧，请记录统一参考图路径）\n" %
            (date, a.model, a.seeds, defaults.get("aspect", "16:9"), defaults.get("fps", 24)),
            "\n## 待填参数（生成前）\n",
            "- 模型版本/API/网页入口：\n- 实际分辨率/fps/时长：\n- 文生/图生/首尾帧：\n- 参考图路径（图生/首尾帧）：\n- 固定种子（能设则填）：\n- 平台/模型强制水印或限制：\n- 费用预估：\n",
            "\n## 任务清单\n"]
    for k in keys:
        t = tasks[k]
        plan.append("- [ ] `%s` %s（目标 %s 秒，slug：%s）\n" % (k, t["name"], t["duration"], t["slug"]))
    plan += ["\n## 实际耗时/费用（生成后）\n",
             "| 任务 | 种子 | 实际时长 | 分辨率/fps | 生成+排队秒 | 费用 | 重试/超时 | 输出文件 |\n|---|---:|---:|---|---:|---:|---|---|\n"]
    for k in keys:
        plan.append("| %s |  |  |  |  |  |  |  |\n" % tasks[k]["name"])
    with open(os.path.join(proj, "eval_plan.md"), "w", encoding="utf-8") as fh:
        fh.write("".join(plan))
    # scores.csv
    with open(os.path.join(proj, "scores.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        for k in keys:
            for seed in range(1, a.seeds + 1):
                w.writerow([tasks[k]["name"], a.model, seed, date, "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""])
    # report.md
    tpl = os.path.join(ROOT, "templates", "eval-report.md")
    if os.path.exists(tpl):
        with open(tpl, encoding="utf-8") as fh:
            rep = fh.read()
        rep = rep.replace("{MODEL_NAME}", a.model).replace("{DATE}", date).replace("{SEEDS}", str(a.seeds))
        rep = rep.replace("{MODEL_INFO}", a.model)
        with open(os.path.join(proj, "report.md"), "w", encoding="utf-8") as fh:
            fh.write(rep)
    print("评测工程已就绪：%s" % proj)
    print("  模型：%s，任务：%s，种子数：%d" % (a.model, "、".join(tasks[k]["name"] for k in keys), a.seeds))
    print("下一步：")
    print("  1) 填 eval_plan.md 的模型参数，然后按 tasks/<slug>/prompt.txt 生成到对应 outputs/seed_N.mp4")
    print("  2) 拼版：python \"%s\\contact_sheet.py\" --out \"%s\\review\\compare.jpg\" --frames 4 --title \"...\" <视频...>"
          % (HERE, proj))
    print("  3) 机检：python \"%s\\video_audit.py\" <视频...>" % HERE)
    print("  4) 按 references/scoring.md 打分，填 scores.csv 与 report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
