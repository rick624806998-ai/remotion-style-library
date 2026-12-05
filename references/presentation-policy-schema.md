# 展示计划与验收记录字段（version 1）

用于Skill规则1.3.0，保留version 1字段结构。语义要求以[presentation-policy.md](presentation-policy.md)为准；脚本帮助是参数的实际入口。计划文件默认为项目`content/presentation-policy.json`。

## 用途与逐片绑定

- 顶层`version: 1`、`purpose: final_video | template_demo | historical_reproduction`。
- 批量用`clips`数组，每项各有`clip_id`、`style_id`、`variant`、`total_frames`、`fps`、`canvas: {width,height}`、`customer_assets`、`segments`、`proof`。每款/每个变体独立计数和绑定证据，不能共享一个已验视频SHA冒充全部十款。
- 计划必须覆盖本片完整时间轴。相同视觉主位的重叠段取并集；不同主位不能同时互相声称是主要画面。
- 原始素材、派生图片和logo按真实用途区分。不能漏掉客户明确提供的画中画，也不能把从口播提取的参考图误作客户另供素材。

## 客户画中画与分镜

`customer_assets`每项记录`id`、`required_exposure: full_screen_primary`、`focal_subject`和`source_refs: [{path,sha256}]`。只有用户明确指定不同布局时记录`exception: {authorized_by: user,instruction_ref,reason}`，引用真实要求，不另起批准流程。

每个`segments`项有`id`、`from`、`duration`（半开区间、整数帧）、`lead: presenter | customer_asset | style_animation`、`layout: full_screen | dominant_stage | supporting`、`asset_ids`和`primary_stage: {x,y,width,height}`。

客户素材主视觉段使用`asset_presentation: whole_image | subject_motion | whole_image_then_subject_motion`。`background_only`不算充分展示，完整主体和前景主导仍需看实际画面。

动画主导段的`animationEvidence`记录`category: primary_animation`、`component`和`motion`。`supporting/caption/transition/static`不计入demo主导时长。脚本以本clip总帧数计算`ceil(T/3)`，不拿其它clip补足。

## 本次成片证据

- clip的`proof.render: {path,sha256}`必须是本次真实视频。
- 图片/片段证据项用`path,sha256,render_sha256`，图片可带`frame`；路径相对项目。外部输出目录的证据应先复制到项目可迁移目录，再登记身份。
- 动画运动证据为`animationEvidence.preview_frames`中至少两个不同帧的实际图片，或`animationEvidence.clip: {path,sha256,render_sha256,from,duration}`。不能用静态截图单独证明运动。
- clip及相关segment的`proof.visual_review`记录`status: passed`、`reviewer`、`notes`、`render_sha256`、`planning_sha256`、`checks`。
- 计划检查结果给出canonical `planning_sha256`，它按validator的有效clip计算，包含从顶层继承的purpose。直接对raw clip手hash可能不同，不能替代该返回值。改变分镜、主要展示段或时长后须重新检查，旧review不能继续引用旧指纹；只修规范化绑定时保留raw→canonical审计映射。
- 动画复核checks包括`primary_animation`、`motion_visible`；客户素材复核包括`full_screen_primary`、`foreground_is_primary`、`natural_proportions`、`focal_subject_complete`；全局复核包括`current_render_verified`。这些必须基于真实目检填写，程序不会自动替你判断画面。

## 两阶段结论

`presentation-check --phase planning`检查结构、时段并集和素材主视觉安排，结果`pass_planning`不代表实际成片达标。

`presentation-check --phase rendered`在计划成立后核对真实文件、视频SHA、运动证据和绑定的视觉记录；结果为`recorded_review_pass`，`automatic_visual_judgement`始终false。缺证据或身份不符时不得写实际验收通过。

本包baseline初始化保留当前数字人v4的template_demo计划及既有证据身份；新机器的实际重渲染仍生成本次验收。`--mode new`初始化的计划为待编写，不得直接套内置台词交付。旧包历史复现单独标legacy-only，不能把其参考分镜当作当前规则达标计划。
