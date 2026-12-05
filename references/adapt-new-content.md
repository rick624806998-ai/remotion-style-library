# 新素材适配

先读[展示规则](presentation-policy.md)，确定 `final_video` 或 `template_demo`。客户画中画尽可能全屏主视觉；逐条动画主导三分之一只强制用于模板demo。

当前内置内容是数字人/咖啡口播v4，8.48秒、25fps、212帧。它是可运行示例，不是任意新口播的文案、帧号或构图。当前身份与验收范围见[current-baseline.json](current-baseline.json)。

## 先建立新内容事实

- 读取用户完整音视频，核对片长、帧率、画幅、音轨及SHA256；不得以随包视频替代缺失输入。
- 保存新Caption JSON、原声时码和语义停顿。记录实际转写方法与不确定字；未听审不能声称人工听审。
- 看清每份客户素材，登记来源、主体与适合段落，不推断等级、产地、价格或效果数据。
- 新建contentId、treatmentId及媒体映射，保留原声语序；时长按本次任务确定，不强补成8.48秒或10秒。

## 在新工作副本中适配

用 `manage.py init --project <新项目> --mode new --purpose final_video`；模板展示改为 `template_demo`。新内容标记与待填展示计划会阻止未适配的旧绑定直接进入交付。

按需修改以下绑定，不能只删除contentId保护：

1. 内容文件、字幕、素材、事实和总帧数。当前 `content/hotpot.json` 只是兼容保留的文件名，内容已是数字人；可更名并同步所有导入。
2. `src/shared/content.tsx` 的BEATS、媒体、字幕、音频与Root元数据；真实中文使用随包字体。Lora/Mono混入中文时用 `StyleSerif,StyleSans` / `StyleMono,StyleSans`，不依赖系统回退。
3. 目标风格的support组件与 `src/styles/primary/*Primary.tsx`；按用途决定何时口播主导、何时客户素材或风格动画主导。
4. `styles/<id>.storyboard.json`、规划器与RenderPlan。当前Root通过 `useDemo(plan)` 读取 `plan.showcase` 的边界，再路由Primary或Support；新边界必须真正进入组件，JSON声明不能替代实际布局。
5. 本次 `content/presentation-policy.json`：每个clip/style/variant独立登记客户素材展示与主导区间，覆盖完整时间轴。
6. 音效、图表和验收窗口。没有可追溯数字时用流程/类别，不把台词“省下时间”变成效率百分比。

当前demo的 `[60,144)` / `[125,212)` 只是本次语义安排；新片重新分镜并计算 `ceil(T/3)`，不得复制固定帧号凑数。正式成片没有自动demo配额。

## 实际验收

先通过planning，再按新片语义选关键帧与动作证据。脸部/嘴部检查仅用于 `presenter` 主导段；动画或客户素材主导时不能因人物暂时隐藏而误判失败。字幕、素材完整性和音画同步仍按本片检查。

本次视频SHA、实际动作证据与视觉记录绑定后，才执行rendered检查。规范化 `planning_sha256` 使用validator返回值，含继承的有效purpose；不要自行对raw clip手算替代。详见[验收与版本](quality-and-version.md)。
