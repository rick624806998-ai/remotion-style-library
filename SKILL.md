---
name: remotion-style-library
description: 用十套独立Remotion风格规范、TSX组件与A/B分镜制作、切换或迁移口播视频。支持文字动画、扁平MG、科技HUD、商务极简、数据可视化、手绘涂鸦、拼贴剪纸、复古像素、3D动画和影像混合；新口播须重新适配内容，不用于操作其他剪辑软件。
metadata:
  version: "1.3.0"
---

# Remotion十风格制作库

当前参考为数字人口播模板demo v4：完整8.48秒、212帧、1080×1920、25fps。十条A成片已分别完成技术与实际动作复核；B为独立计划与关键帧，没有B完整片通过记录。旧火锅10秒基准已退出本版默认入口，历史版本可从对应旧发布包复现。

本包包含十款独立Primary TSX、人物段辅助组件、二十套A/B分镜、本地字体、原声/风格音效、完整Remotion工程与当前参考视频。路径相对Skill定位；不依赖聊天、原电脑盘符或浏览器状态。Windows x64离线完整版另含Node/npm、完整依赖、Chrome、FFmpeg和Python运行时。迁移范围见[平台支持](references/platform-support.md)。

## 先确定用途与参考

先读[展示规则](references/presentation-policy.md)与[当前基准索引](references/current-baseline.json)。按任务继续读取：

- **看样片或复现当前模板**：读[复现与换风格](references/reproduce-and-switch.md)。当前十条参考位于`assets/references/`，代码/计划/证据位于`assets/template/`。显式baseline模式原样复现本版样片；旧包审批不替新渲染审批。
- **新口播、新素材或正式成片**：读[新内容适配](references/adapt-new-content.md)。默认新建工作副本，替换真实输入、字幕和内容身份，再按本片用途重做分镜。不能把随包数字人当作用户输入。
- **同内容切换风格**：只复用原声、字幕时码、素材分析与事实；通过工作副本`scripts/catalog.mjs`读取目标规范和目标A/B分镜，重新生成RenderPlan。不要沿用上版主场景构图。
- **迁移/安装**：读[安装与运行](references/install-and-runtime.md)。Codex、Claude Code、WorkBuddy共用SKILL.md与脚本；不要求Codex专属工具。

## 两种展示规则

- 客户明确提供的画中画应尽可能作为全屏主视觉。保持自然比例，先看清完整核心主体，再推拉或平移；同图虚化铺底而前景仍是小卡不算完成。原声可继续，人物可暂时隐藏。
- 每条`template_demo`独立满足动画主导区间并集至少`ceil(T/3)`帧。辅助叠层、普通字幕、静态照片和短转场不计，不能用十条总量抵单条。当前样片各84或87帧，约40%；这些是212帧案例，不能直接套到别的片长。
- `final_video`不强制demo配额，按口播语义和客户素材编排主次。当前demo中的全屏动画不是每条正式口播的固定构图。

## 工作副本与执行

令`SKILL_DIR`为本文件目录；命令路径用本机实际绝对路径。

```text
python <SKILL_DIR>/scripts/manage.py init --project <新项目> --mode new --purpose final_video
python <SKILL_DIR>/scripts/manage.py bootstrap --project <项目> --install
python <SKILL_DIR>/scripts/manage.py doctor --project <项目>
```

Windows离线版可直接用`runtime/windows-x64/python/python.exe`。macOS/Linux用兼容的Python3.10–3.12和本机依赖；不能搬用Windows的node_modules。`--mode new`默认生成待填展示计划，未适配时不能规划/渲染；用户明确复现当前样片时用`--mode baseline`。

选择风格后读工作副本`styles/<id>.md`与`<id>.storyboard.json`；入口和别名见`scripts/catalog.mjs`及[风格索引](references/style-index.md)。不用一次加载全部TSX。新Primary组件在`src/styles/primary/`，辅助组件在`src/styles/`；Root必须实际消费计划中的主位区间与布局。

```text
python <SKILL_DIR>/scripts/manage.py presentation-check --project <项目> --phase planning --style all --variant A
python <SKILL_DIR>/scripts/manage.py plan --project <项目> --style all --variant A
python <SKILL_DIR>/scripts/manage.py switch --project <项目> --from paper --style hud --variant B
python <SKILL_DIR>/scripts/manage.py render --project <项目> --style hud --variant A --frames 35,75,100,160,175,200 --scale 0.6
python <SKILL_DIR>/scripts/manage.py render --project <项目> --style hud --variant A
python <SKILL_DIR>/scripts/manage.py verify --project <项目> --style hud --variant A
```

示例帧号只适用于当前212帧样片；新片重新选取边界/动作点。同一工程的渲染串行执行，避免共享Rspack缓存锁；不要并行启动A/B CLI。

## 视觉与验收要求

1. 十种风格分别拥有主场景、媒介、构图、运动和转场，不退化为统一照片卡换色。A/B至少两处真实布局或呈现差异，原声语序不变。
2. 全部动画由帧和RenderPlan驱动，禁止独立CSS动画、随机数和墙上时钟。计划不能只存说明而不被TSX使用。
3. 使用随包StyleSans/StyleHand/StyleSerif/StyleMono。Lora/RobotoMono段落混中文时显式追加StyleSans回退，避免本机系统字库影响；新标题仍须检查字形覆盖与布局。
4. 图表只用可追溯数据。当前图表展示七条真实字幕的显示跨度，不是效率、节省时间或消费者比例。客户图像不推断等级、产地、价格或销量。
5. 先渲关键帧和动作预览，检查主次、媒介语法及跨风格差异，再完成用户已授权的成片输出。人物像素/遮脸检查仅覆盖人物主位段，不能把正常切到全屏素材或动画误报为遮脸。
6. 计划检查与成片复核分开。成片绑定当前MP4、实际动作证据与校验器返回的canonical planning_sha256；不用缺少继承purpose的raw JSON自行算规划哈希。B不能借A审批。
7. 修改目标风格后核其组件及共享依赖；有变化的款重导出/重验，其余款保留自己的视频SHA与原记录。实际渲染时的源码/计划绑定和最终冻结锁均须核对。

详见[验收与版本](references/quality-and-version.md)及[展示证据字段](references/presentation-policy-schema.md)。程序验证结构、计时和证据身份；实际主次、动作和风格仍需看画面，不宣称自动判断审美。

## 交付

报告实际内容、用途、风格/变体、输出文件和本次检查范围。保留旧版独立输出；未执行的系统/完整变体不写通过。固定输入、代码与字体可复现，重新创作仍受模型判断影响，不承诺不同模型审美或跨GPU逐像素相同。
