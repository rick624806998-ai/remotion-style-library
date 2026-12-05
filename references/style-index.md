# 风格索引

当前是数字人/咖啡v4示例（8.48秒、212帧），Skill1.3.0、引擎4.0.0。十款A完整实测，B仅计划/静帧；媒体SHA与证据见[current-baseline.json](current-baseline.json)。先应用[展示规则](presentation-policy.md)，再读所选规范，不一次加载全部TSX。

| id | 名称 | Primary主导语法 | 模块名 | 当前主段 |
|---|---|---|---|---|
| typography | 文字动画 | 巨字逐字揭示、段落重组、基线位移 | Typography | 60–144 |
| flat-mg | 扁平MG | 矢量角色、形变、路径与几何联动 | FlatMG | 60–144 |
| hud | 科技HUD | 扫描、环靶、路径、抽象语音波形 | HUD | 60–144 |
| minimal | 商务极简 | 留白、细线时钟、文字栏与克制揭示 | Minimal | 125–212 |
| data-viz | 数据可视化 | 有来源的字幕时长、轴线、时间游标和计数 | DataViz | 60–144 |
| doodle | 手绘涂鸦 | 笔触、箭头、手写图形与时钟/杯形变 | Doodle | 125–212 |
| paper | 拼贴剪纸 | 纸偶、撕边、纸层动作与遮挡 | Paper | 60–144 |
| pixel | 复古像素 | sprite、游戏场景与离散逐格动作 | Pixel | 60–144 |
| three-d | 3D动画 | 真实Three.js几何、灯光、实体材质与空间交换 | ThreeD | 125–212 |
| mixed-media | 影像混合 | 原片衍生影像、胶片、蒙版与分屏编排 | MixedMedia | 125–212 |

路径均相对Skill：规范为 `assets/template/styles/<id>.md`，A/B分镜为同目录 `<id>.storyboard.json`；support为 `src/styles/<Module>.tsx`，Primary为 `src/styles/primary/<Module>Primary.tsx`（两者在 `assets/template/` 下）。3D另依赖ClayModels，按冻结锁的真实依赖核对。

Root读取 `useDemo(plan).primary`，按 `plan.showcase` 的from/duration在Primary与原support路由间切换；Primary使用同一局部进度，plan.variant选择A/B独立构图。layout是场景身份，不是任意改字符串便自动生成新布局。主段是全画布目标风格动画，原声与普通字幕持续；不是把support小叠层放大后累计时长。上述半开区间仅是本例，泛化门槛为每片 `ceil(T/3)`。

DataViz的七个数值来自真实Caption跨度：0.92 / 1.18 / 1.02 / 1.06 / 1.26 / 1.14 / 0.86秒，不是省时比例或消费者数据。HUD波形是动画示意，不是识别置信度。

客户另供画中画仍尽可能全屏主视觉；`final_video`不强制demo配额。新片按[新素材适配](adapt-new-content.md)重新绑定，不套数字人台词与当前帧号。旧火锅基准只在旧1.2包中作历史复现。
