# DeepSeek Harness 高效交付 Skill

> **少一点雷霆大思考，多一点有效交付。**  
> 少绕弯 · 少返工 · 质量不降

**原名「高效 Skill / gaoxiao」** · 非官方社区项目，与 DeepSeek 官方无关。

## 效率提升数倍 · 交付更快 · 质量不降

**把“做完”变成“按硬门验收通过”，把无效步骤压到最低。**  
一个让 AI 真正交付结果的 DeepSeek Harness（DSH）通用工作流 Skill：适用于写代码、做网页、小程序 / 小游戏、修 Bug、写测试、写文档、做调研、处理数据、设计、视频、自动化等有明确交付物的任务。

> 在重复性高、可复用资产多的任务中，交付效率可提升数倍、速度更快；硬门验收标准一条不放宽，质量不打折。实际幅度因任务、模型与现有资产而异，建议用自己的任务做一次有无 Skill 的对照实测。

## 为什么能更快几倍，还不降质

1. **先定验收再开工** — 目标、硬门、加分项一次写清，避免做完才发现方向错了。
2. **复用优先** — 先搜已有 Skill、旧项目和模板，不重复造轮子。
3. **最小闭环** — 先跑通最小样例再扩展，错得早、改得快。
4. **批处理 + 脚本化** — 重复动作交给脚本与并行任务，不手工一个个点。
5. **一次验收，只修阻断** — 按清单和脚本一次查完，不在无关紧要的小偏好上反复打转。
6. **交付即归档** — 每次踩坑写回 `lessons.md`，下一次同类任务直接复用。

### 质量为什么不降

- **硬门先写死**：能运行、主流程通过测试、无语法错误、无占位或半成品、指定格式能打开。
- **时间紧只砍加分项**，不砍硬门，不交坏文件，不把半成品说成完成。
- **脚本兜底 + 清单复核**：`check_deliverable.py` 做存在 / 非空 / 占位 / 格式 / 语法的一次轻量检查；领域本身的硬门照常走。
- **交付即复盘**：把真实卡点和可复用资产写回 Skill，越用越准。

### 适用场景

写一个网页小游戏、做小程序原型、修补项目 Bug、写测试、做交付报告、写方案、做调研、处理表格、比较新视频模型、把 AI 生成内容整理成可交付成品。

> 它不是代码生成插件，也不替代具体平台知识。做微信小程序仍需要微信开发者工具与对应框架；`check_deliverable.py` 对 JS / TS / HTML / CSS 只做文本级轻量检查，不替代真正的构建、单测或真机预览。

## 安装

要求：DeepSeek Harness（DSH）+ Python 3.10+。展示图与评测视频工具还需要见下方“依赖”。

```powershell
git clone https://github.com/fishlv007-crypto/deepseek-harness-efficiency.git
cd deepseek-harness-efficiency
```

没有 Git 也可以在本仓库页面 **Code → Download ZIP** 下载后解压。不要直接运行压缩包里的脚本，先解压。

### Windows 一键安装

在仓库目录打开 PowerShell：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

脚本会把技能安装到 `%USERPROFILE%\.dsh\skills\deepseek-harness-efficiency`；如果该目录已存在，会先自动备份到 `%USERPROFILE%\.dsh\skill-backups\`。如果检测到旧版 `%USERPROFILE%\.dsh\skills\gaoxiao`，也会自动移入备份目录，避免新旧两个 Skill 同时被加载。然后**新开一个 DSH 会话**（或重新加载技能）即可。

### 手动安装 / macOS / Linux

把以下项目复制到 `~/.dsh/skills/deepseek-harness-efficiency/`（Windows 为 `%USERPROFILE%\.dsh\skills\deepseek-harness-efficiency\`）：

```text
SKILL.md   references/   scripts/   templates/
```

复制整个仓库目录也可以（目标文件夹名必须是 `deepseek-harness-efficiency`）。不要只复制 README。

### 验证是否加载

新会话里输入 `/deepseek-harness-efficiency`，或直接说：

> 用 DeepSeek Harness 高效交付 Skill 做……
> （旧口令「用高效 Skill 做……」也仍然能触发。）

看到技能被加载即成功。也可以先手动确认脚本可运行：

```powershell
python "$env:USERPROFILE\.dsh\skills\deepseek-harness-efficiency\scripts\check_deliverable.py" "$env:USERPROFILE\.dsh\skills\deepseek-harness-efficiency\SKILL.md"
```

## 使用示例

- “用 DeepSeek Harness 高效交付 Skill 画一个 3D 蓝色卫生纸人骑自行车的网页动画。”
- “用 DeepSeek Harness 高效交付 Skill 做一个能离线玩的网页小游戏：接住下落的纸人，手机触屏也能玩；先给最小闭环，再补功能。”
- “用 DeepSeek Harness 高效交付 Skill 做一个微信小程序：番茄计时器。先给一个可运行的最小闭环，再补功能，并列出微信开发者工具里的验收步骤。”
- “高效地修一下这个项目：先复现报错，再做最小修改，最后跑测试。”
- “用 DeepSeek Harness 高效交付 Skill 设计一个模型评测工程，用三套固定题面横评两个新模型。”

## 实际交付样例

以下是使用本 Skill 的工作流交付的两个可交互网页动画样例（已压缩为静态图）：

| 3D 鹈鹕骑自行车 | 蓝色卫生纸人骑单车 |
| --- | --- |
| ![3D 鹈鹕骑自行车的海边场景](assets/pelican-bike.jpg) | ![蓝色卫生纸人在海边骑单车](assets/blue-tissue-bike.jpg) |

两个样例都走完了“任务卡 → 复用优先 → 最小闭环 → 一次验收 → 复盘”的流程，按本机会话时钟实测约 2 分 48 秒 / 6 分 14 秒。耗时取决于任务与机器，且 3D 动画只是本 Skill 能交付的样例类型之一，不是它的核心定位。

## 实测记录：从 51 分钟到 8 分 34 秒

同一套「高效交付」方法（配合独立的 MV 领域 Skill 与已沉淀的角色库）用在 2D 动画 MV 制作上的前后对照，成片均为 1920×1080 / 30fps：

| 阶段 | 成片规格 | 端到端用时 | 结果 |
| --- | --- | --- | --- |
| 首次制作（旧做法） | 41.3 秒 / 8 句歌词唱两遍 | **约 51 分钟** | 成片可用；其中约 18 分钟耗在验证卡死 + 首次成片损坏重渲，8–10 分钟耗在重复语音识别 |
| 流程优化后 A | 45.6 秒 | **8 分 34 秒** | 一次渲染、一次校验通过；比首次约快 **6 倍** |
| 流程优化后 B | 31.7 秒 | **9 分 40 秒** | 含从源视频提取音频到交付全流程，一次校验通过 |
| 流程优化后 C | 33.6 秒 | **9 分 43 秒** | 含音频裁切，一次校验通过 |
| 流程优化后 D | 15.1 秒 | **4 分 28 秒** | 短视频，一次校验通过 |

**第一次为什么慢，后来为什么快：**

- **删掉无效步骤**：歌词已经给了就直接用，不做不必要的语音识别、重复听写和重复核对；断句只测能量间隙或字幕 OCR。
- **复用资产**：复用已经画好的角色库、舞台模板、字幕和特效，不再从零写每一帧。
- **压缩重复创作**：第二遍歌词复用第一遍的镜头和角色动作，不重新设计一整套分镜。
- **脚本化**：计时、工程脚手架、MP4 完整性校验都交给脚本，不手工一步步点。
- **一次成片、一次验收**：修掉「验证挂起 → 第一次成片无效 → 重新渲染」这个 18 分钟的大坑；先写临时文件，确认 `moov` 完整后再替换。
- **质量硬门一条没少**：角色与歌词逐句对应、字幕同步、音轨正常、1920×1080 / 30fps、成片能播放并一次校验通过。

**怎么理解「提升几倍」：**

- 上面的 51 分钟 → 8 分 34 秒是**同类型 MV 的前后对照**，约 **6 倍**；不同歌曲长度与角色复用程度不同，不是同一道题的控制变量 A/B。
- 提速的关键不是省掉检查，而是把无效步骤、重复劳动和返工去掉；验收硬门一条没少。
- 实际幅度因任务、模型、可复用资产而异：重复性高、资产齐全的任务提升数倍是现实的；全新、探索性强的任务不保证同样倍数。建议在自己的任务上做一次对照实测，记录用时、轮次、返工次数和硬门通过率。

### 其他实测（网页交付）

| 日期 | 任务 | 用时 | 硬门验收结果 |
| --- | --- | --- | --- |
| 2026-12-18 | 网页 3D 动画（鹈鹕骑自行车） | 约 2 分 48 秒 | 真实 Chromium 60 fps、0 页面错误、单文件离线、外部请求 0 |
| 2026-12-18 | 网页 3D 动画（蓝色卫生纸人骑单车） | 约 6 分 14 秒 | 60 fps、0 页面错误、固定机位连拍可见运动、390px 竖屏无重叠 |

以上时间为端到端“从收到需求到成品通过硬门验收并交付”，不是单次模型调用耗时（按会话时钟与产物校验时间戳估算；环境 RTX 4060 Ti / Chromium）；MV 成片保留在本机，未随仓库上传。

## 里面有什么

| 路径 | 内容 |
| --- | --- |
| [`SKILL.md`](SKILL.md) | 主流程：触发词、八条铁律、通用节奏、动画制作模式、模型评测模式、反模式、交付话术 |
| [`references/task-cards.md`](references/task-cards.md) | 文档 / 代码 / 调研 / 数据 / 设计 / 视频 / 自动化各类任务卡的硬门、节奏、复用点 |
| [`references/quality-gates.md`](references/quality-gates.md) | 质量门、超时降级、失败恢复、交付前最后一眼 |
| [`references/golden-tests.md`](references/golden-tests.md) + [`golden_tests.json`](references/golden_tests.json) | 三套固定金标准题：鹈鹕骑自行车、故宫、火车站进站 |
| [`references/scoring.md`](references/scoring.md) | 100 分制评分、技术硬门、盲评 / 不挑樱桃规则、scores.csv 字段 |
| [`references/lessons.md`](references/lessons.md) | 已归档的真实踩坑、3D 网页动画验收分析和追加模板 |
| [`templates/`](templates) | 任务卡、验收清单、镜头卡、评测报告模板 |
| [`scripts/check_deliverable.py`](scripts/check_deliverable.py) | 通用交付物一次轻量校验 |
| [`scripts/new_eval_project.py`](scripts/new_eval_project.py) | 30 秒生成模型评测工程 |
| [`scripts/contact_sheet.py`](scripts/contact_sheet.py) | 多个视频 / 图片等间隔抽帧对比拼版 |
| [`scripts/video_audit.py`](scripts/video_audit.py) | 视频技术体检：时长 / fps / 分辨率 / 音轨 / 黑屏率 / 冻结率 |
| [`install.ps1`](install.ps1) | Windows 安装脚本 |
| [`CHANGELOG.md`](CHANGELOG.md) | 版本记录 |

### 脚本速查

```powershell
$skill = "$env:USERPROFILE\.dsh\skills\deepseek-harness-efficiency"

# 交付物一次轻量校验
python "$skill\scripts\check_deliverable.py" "成片.mp4" "报告.pdf" "src"

# 生成模型评测工程（固定三题）
$work = Join-Path $env:TEMP "dsh-efficiency-eval"
python "$skill\scripts\new_eval_project.py" --project "$work\eval_<模型>_<日期>" --model "<模型名>" --tasks all --seeds 1

# 拼版 + 技术体检
python "$skill\scripts\contact_sheet.py" --out "$work\review\compare.jpg" --frames 4 --labels "模型A|模型B" "a.mp4" "b.mp4"
python "$skill\scripts\video_audit.py" "a.mp4" "b.mp4" --json "$work\audit.json"
```

### 依赖

- `check_deliverable.py`：只用 Python 标准库；有 Pillow / opencv-python / imageio-ffmpeg 时可做更完整的解码与音轨检查。Python 文件会做 `ast` 语法检查；JS / TS / HTML / CSS 为文本级检查。
- `contact_sheet.py`、`video_audit.py`：`opencv-python`、`Pillow`、`numpy`；音轨检查可选 `imageio-ffmpeg`。
- `new_eval_project.py`：只用 Python 标准库。

```powershell
python -m pip install pillow numpy opencv-python imageio-ffmpeg
```

## 设计原则（八条铁律）

1. 先写任务卡，再一次问清。
2. 先定验收，再定时间盒；只砍加分项，绝不砍硬门。
3. 先搜再建，复用优先。
4. 最小闭环先行。
5. 批处理 / 并行 / 脚本化。
6. 一次验收，按清单与脚本。
7. 安全落盘，校验后再替换正式文件。
8. 交付即归档，把 1–3 条新教训写入 `references/lessons.md`。

## 仓库结构

```text
deepseek-harness-efficiency/
├─ SKILL.md
├─ references/
├─ scripts/
├─ templates/
├─ assets/                 # README 展示图
├─ install.ps1
├─ README.md
├─ CHANGELOG.md
├─ LICENSE
└─ .gitignore
```

## 版本与许可

- 版本：**v0.3.0**（2026-12-18）
- 许可证：**MIT**，见 [LICENSE](LICENSE)。
- 欢迎 Issue、PR 和真实使用反馈；由你实际使用的工具 / 模型完成生成部分，本 Skill 不绑定具体模型或平台。
- 作者：[@fishlv007-crypto](https://github.com/fishlv007-crypto)
- 非官方社区项目，与 DeepSeek 官方无关；DeepSeek、DeepSeek Harness 等名称为其各自权利人的商标。

> English: DeepSeek Harness Efficiency is an unofficial community skill for acceptance-first delivery: write a task brief, reuse first, build a minimal closed loop, verify once against hard gates, and archive lessons. It also includes a procedural-animation delivery mode and a model-evaluation toolkit. MIT licensed.
