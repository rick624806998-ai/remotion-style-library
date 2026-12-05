# 复现与同内容换风格

## 复现当前基准

本包默认基准是数字人/咖啡v4：8.48秒、212帧，十款A成片，二十套A/B计划。A已完成当前Windows编码与验收；B仅计划/静帧。版本和媒体身份见[current-baseline.json](current-baseline.json)，实际权威为模板内容、冻结锁和展示计划。

1. `manage.py init --project <新目录> --mode baseline` 创建本包当前基准工作副本，不修改Skill资产。其purpose保持 `template_demo`。
2. doctor检查运行时、字体与浏览器；缺依赖时按[安装与运行](install-and-runtime.md)bootstrap。
3. 运行 `manage.py check` 核对代码、测试与冻结哈希，再生成所需style/variant计划。
4. 渲染并验收本次输出。固定输入与代码可复现结构，不保证不同GPU逐像素一致；既有参考通过不能替代新文件的实测。

如用户明确要旧1.1火锅基准，使用保留该引擎的旧1.2发布包并标 `historical_reproduction` / legacy-only。新包没有旧引擎的active入口，不把当前数字人改名冒充历史复现。

## 同内容换风格

保留事实、原声、字幕与来源分析；重新按[展示规则](presentation-policy.md)确定本次用途和主位，再读取**目标**规范/分镜。不要继承上一风格的高层构图或只换颜色。

当前工程每款有support组件与独立Primary组件。storyboard的A/B普通场景供support使用，`showcase.A/B` 进入 `RenderPlan.showcase`；Root与Primary的 `useDemo` 实际使用from/duration决定路由与局部进度，plan.variant选择独立A/B构图，layout保留场景身份。切换目标后必须重建该目标计划，而不是只改composition名。

```text
python <SKILL>/scripts/manage.py switch --project <PROJECT> --from paper --style hud --variant B
python <SKILL>/scripts/manage.py render --project <PROJECT> --style hud --variant B --frames 35,75,100,160,175,200 --scale 0.6
python <SKILL>/scripts/manage.py render --project <PROJECT> --style hud --variant B
python <SKILL>/scripts/manage.py verify --project <PROJECT> --style hud --variant B
```

这些帧号只适合当前212帧示例。新内容另按[适配清单](adapt-new-content.md)重选。A/B至少两处真实重排，原声语序不变；新增第三种结构则更新目标分镜、版本与本次证据。

同一项目、同一bundle cache的A/B或多个渲染任务串行执行，避免缓存写入冲突；跨项目隔离缓存后才能并行。新项目npm入口同样检查展示计划，不能通过绕开manage或删除guard把未适配内容当成完成。
