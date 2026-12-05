# 数字人口播十种风格模板样片 v4

完整8.48秒/212帧数字人原声与7条字幕，1080×1920/25fps。供用户挑选模板，每条独立保证至少71帧真正动画主位：文字、扁平MG、HUD、数据、剪纸、像素为60..144共84帧(39.62%)；极简、手绘、3D、影像混合为125..212共87帧(41.04%)。其余时段原片人物为主，旧组件只作辅助展示。

src/styles/primary各自拥有全屏构图、媒介和运动，Root实际消费RenderPlan.showcase，不是照片卡换色。文字重组、矢量变形、扫描界面、极简时间排版、可追溯字幕时长图表、笔迹绘制、剪纸遮挡、量化像素运动、真实灯光网格3D、活动影像蒙太奇分别呈现。

portrait/detail来自原口播提取，没有客户另供PIP，故本批customer_assets为空；以后用户另供素材仍按Skill1.2尽可能全屏前景展示。数字图表只使用本片时间/字幕测量，不宣称数字人省时百分比。

## 使用

使用remotion-style-library1.2的manage.py入口，先bootstrap检查本机运行时与依赖。开发node_modules为本机junction，不进工程ZIP；迁移平台用npm ci重建原生依赖。

```text
python <Skill>/scripts/manage.py presentation-check --project <项目> --phase planning --style all --variant A
python <Skill>/scripts/manage.py plan --project <项目> --style all --variant A
python <Skill>/scripts/manage.py switch --project <项目> --from typography --style hud --variant B
python <Skill>/scripts/manage.py render --project <项目> --style all --variant A --out <输出>
python <Skill>/scripts/manage.py verify --project <项目> --style all --variant A --out <输出>
python <Skill>/scripts/manage.py presentation-check --project <项目> --phase rendered --style all --variant A --render-dir <输出>
```

规划通过不是成片通过。A每款单独绑定本次MP4/实际动作帧/规划指纹与记录化视觉复核；B仅新计划与关键帧，不能借A整片审批。旧v1/v2/v3视频与批准不作为本版证据。

中文字符明确使用随包StyleSans/StyleHand；Lora衬线或RobotoMono段落混排中文时显式加入StyleSans回退，避免依赖操作系统字库。本次完整MP4实测平台为Windows；迁移系统按Skill bootstrap重建本机依赖。
