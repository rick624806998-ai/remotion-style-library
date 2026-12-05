# remotion-style-library

十套具有独立视觉语法的 Remotion 口播视频制作 Skill，包含 TSX 组件、风格规范、A/B 分镜、本地字体、素材、音效、参考成片和计划／验收工具。可以在具备本地文件读写、命令执行和视觉检查能力的 Codex、Claude Code、WorkBuddy 中使用。

**当前发行版：Skill v1.3.0，示例引擎 v4.0.0。** 内置数字人口播参考为 8.48 秒、212 帧、25fps、1080×1920；十条 A 成片有实际渲染及复核记录，B 为独立计划和关键帧，没有 B 完整成片通过记录。它是创作基准，不能把内置台词或时段直接套到新客户视频。

## 下载

从 [v1.3.0 Releases](https://github.com/rick624806998-ai/remotion-style-library/releases/tag/v1.3.0) 下载：

| 文件 | 适用范围 | 大小 |
| --- | --- | --- |
| [通用版](https://github.com/rick624806998-ai/remotion-style-library/releases/download/v1.3.0/remotion-style-library-portable-v1.3.0.zip) | 完整源码、字体、素材、样片；在目标系统安装依赖 | 216,548,545 字节（约 216.5 MB） |
| [Windows x64 离线完整版](https://github.com/rick624806998-ai/remotion-style-library/releases/download/v1.3.0/remotion-style-library-windows-x64-v1.3.0.zip) | 另含 Node/npm、Python、FFmpeg、Remotion 依赖和配套浏览器 | 737,064,269 字节（约 737.1 MB） |

两个下载文件与原发行包字节相同，仅采用便于下载的 ASCII 文件名。SHA-256：

```text
3705fca2d1027086cecc59324c026a14832b18a0406d480ea92f891770a99fe8  remotion-style-library-portable-v1.3.0.zip
d3fd1a138be3b8fd73e307c906aba2f019218d6d4d7f80a3ad0dc45a2390e338  remotion-style-library-windows-x64-v1.3.0.zip
```

仓库保留完整可迁移源码及资产，不提交 `node_modules`、Windows 运行时、浏览器可执行文件或虚拟环境。需要离线运行时使用上述离线完整版；克隆仓库等同于源码方式使用。

## 十种风格与样片

| 风格 ID | 名称 | 主要视觉语法 | A 样片 |
| --- | --- | --- | --- |
| `typography` | 文字动画 | 巨字、逐字揭示、字排重组 | [播放／下载](assets/references/01_文字动画.mp4) |
| `flat-mg` | 扁平 MG | 矢量角色、形变、路径与几何联动 | [播放／下载](assets/references/02_扁平MG.mp4) |
| `hud` | 科技 HUD | 扫描、环靶、路径与抽象波形 | [播放／下载](assets/references/03_科技HUD.mp4) |
| `minimal` | 商务极简 | 留白、细线与克制的遮罩运动 | [播放／下载](assets/references/04_商务极简.mp4) |
| `data-viz` | 数据可视化 | 有来源的数值、轴线、时间游标 | [播放／下载](assets/references/05_数据可视化.mp4) |
| `doodle` | 手绘涂鸦 | 笔触生长、箭头与手绘图形 | [播放／下载](assets/references/06_手绘涂鸦.mp4) |
| `paper` | 拼贴剪纸 | 纸偶、撕边、纸层动作和遮挡 | [播放／下载](assets/references/07_拼贴剪纸.mp4) |
| `pixel` | 复古像素 | Sprite、游戏场景与离散动作 | [播放／下载](assets/references/08_复古像素.mp4) |
| `three-d` | 3D 动画 | Three.js 几何、灯光、材质与空间运动 | [播放／下载](assets/references/09_3D动画.mp4) |
| `mixed-media` | 影像混合 | 影像、胶片、蒙版与分屏编排 | [播放／下载](assets/references/10_影像混合.mp4) |

完整 [Skill 入口](SKILL.md)、[风格索引](references/style-index.md)、[样片索引](assets/references/index.html) 和 [当前基准身份](references/current-baseline.json)。主动画组件位于 [src/styles/primary](assets/template/src/styles/primary/)，人物段辅助组件位于 [src/styles](assets/template/src/styles/)，规范与 A/B 分镜位于 [styles](assets/template/styles/)。同内容换风格时重建目标构图及 RenderPlan，保留原声、字幕分析与事实，不用统一照片卡换色。

## 安装与调用

解压完整 Skill 目录或克隆本仓库，在该目录执行以下命令之一：

```text
python scripts/manage.py install --agent codex
python scripts/manage.py install --agent claude-code
python scripts/manage.py install --agent workbuddy
```

Windows 离线版可将 `python` 换成随包的 `runtime/windows-x64/python/python.exe`；macOS/Linux 使用兼容的 `python3.12`。安装器不会覆盖已有同名 Skill；升级时先保留旧版，再按 [安装与运行说明](references/install-and-runtime.md) 安装。安装后在代理中重新加载或新建会话：

| 代理 | 调用方式 |
| --- | --- |
| Codex | `$remotion-style-library` 后附任务与文件路径 |
| Claude Code | `/remotion-style-library` 后附任务与文件路径 |
| WorkBuddy | “使用 remotion-style-library 技能……” |

### 有客户画中画素材

将下面文本中的路径替换为执行电脑可访问的实际文件路径：

```text
使用 remotion-style-library 制作正式口播成片。
风格：手绘涂鸦（doodle）
原片：<视频路径>
完整字幕：<SRT/VTT/字幕JSON路径>，时码对应原片时间轴
客户画中画：<素材1路径>、<素材2路径>
输出目录：<输出路径>
客户补充要求 additional_requirements：<可选，自由文本；无则留空>

使用已有字幕并核对同步，保留原声和内容事实。
逐份查看素材、理解实际主体，依据完整台词语义安排对应位置；
不要按文件顺序或平均分配时间。
客户素材尽可能全屏主视觉，保持自然比例与核心主体完整。
本任务要求画中画主视觉累计时长至少占最终成片30%；
素材不足时补充与台词及目标风格匹配的解释动画。
添加同步字幕、动画、特效和音效，保证人声清楚。
先检查关键帧与动作预览，再交付MP4、可编辑工程、
字幕—素材对应表、实际画中画时长及占比复核记录。
```

### 没有客户画中画素材

使用同一模板，将“客户画中画”改为“无”，并加入：

```text
根据台词中的对象、动作、流程、对比及场景，使用目标风格的
Remotion TSX/SVG/3D组件制作解释动画画中画；在相关台词出现时展示。
不要仅放大普通字幕或添加无关装饰。
自制/生成素材标注真实来源，不冒充客户实拍、真实产品、现场或数据。
```

已有完整字幕时不默认重复识别整片；先核对时基、起点和漂移。剪掉内容后同步重建字幕、画中画时间与原片→成片映射。`additional_requirements` 为可选自由文本，例如“暖色调、字幕大一点、不要背景音乐、保留动画音效”；执行模型将其拆成具体约束并逐项复核，冲突时明确报告。

### 后端任务约定与现有能力边界

以上 **30% 与 `additional_requirements` 是传给执行模型的任务要求**。v1.3.0 没有 `--task`、`--captions`、`--assets`、`--pip-ratio` 等一键输入参数，也没有所有成片 30% 画中画的程序硬校验。任务 JSON 可作为模型输入契约，不能直接传给现有 `manage.py` 当作已实现的 API。模型仍需理解素材、适配字幕与 TSX、重新分镜并执行渲染及复核。

30% 按每条最终视频的**主要画面时间并集**计算，最低 `ceil(总帧数 × 0.30)` 帧；客户素材与按台词自制的补充视觉可合计，重叠仅计一次。普通字幕、角落装饰、声音与短转场不计。素材尽可能全屏展示，口播可继续作画外音。

Skill 已有的 `template_demo` 门槛独立保留：每条 demo 动画主导区间并集至少 `ceil(总帧数/3)`；静态素材充分展示不自动满足动画门槛。正式口播不自动套用 demo 的三分之一动画门槛。见 [展示规则](references/presentation-policy.md)。

## 制作与验收

在 Skill 外建立新项目，避免改坏随包基准：

```text
python scripts/manage.py init --project <新项目绝对路径> --mode new --purpose final_video
python scripts/manage.py bootstrap --project <项目绝对路径> --install
python scripts/manage.py doctor --project <项目绝对路径>
```

随后按 [新内容适配](references/adapt-new-content.md) 替换真实视频、字幕、素材、内容身份和时长，创作本片分镜及 `presentation-policy.json`；未适配的内置内容不能直接交付。`plan`、`switch`、`render`、`verify`、`presentation-check` 的实际参数以 `python scripts/manage.py --help` 及各子命令帮助为准。

先检查计划，再检查关键帧和真实动作，最后导出并绑定本次 MP4 的 SHA 与复核证据。计划通过不代表实际画面已经合格；自动工具检查结构、计时和身份，不代替审美、语义及动作复核。同一工程的共享缓存渲染串行执行。详细要求见 [验收与版本](references/quality-and-version.md)。

## 系统支持与实测范围

通用版按目标系统重建依赖，Windows 的运行时和 `node_modules` 不能搬到 Linux/macOS。随包锁定 Remotion 4.0.540；环境要求与准备方式见 [平台支持](references/platform-support.md) 和 [安装与运行](references/install-and-runtime.md)。

- **Windows x64**：当前十款 A 完整视频及规则、管线检查有实测记录。
- **Linux/WSL**：存在既有短渲染及规则测试记录；当前 v4 十款完整成片没有 Linux 重验结论。v1.3 的 WSL 单元测试为 30 通过、4 因缺少原生 Node/npm 跳过。
- **macOS、ARM 等组合**：以各自真实报告为准；没有证据的组合保持未实测，不用 Windows 结果代替。

跨模型共享的是规范、代码、字体和验收流程；新内容的创作仍取决于执行模型能力，不承诺不同模型审美一致或跨 GPU 逐像素一致。

## 许可与素材

公开仓库不自动授予 MIT、Apache 或其他开源许可。示例工程当前声明 `UNLICENSED`；字体各有完整 SIL OFL 1.1 文本，第三方依赖保留各自许可。原片、人像、原声、样片及其他素材的公开可访问性不等于无限再使用授权。使用和再分发范围见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
