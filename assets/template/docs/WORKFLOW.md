# v4切换、重分镜、版本检查与验收

1. 保留原声、事实、7字幕分析及源片SHA；新建v4身份，不覆盖旧demo。
2. catalog路由独立风格规范、support A/B与showcase A/B，重新生成RenderPlan。主场景时段与presentation-policy逐款逐变体一致；参数不匹配直接拒绝。
3. Root读取计划主位选择全屏Primary或人物+Support，TSX使用帧/计划年龄/布局；不能在辅助小框里计动画主时长。
4. 检查TypeScript、8项场景/防回退测试，再渲染A/B关键帧；检查十款媒介、主次、动作和风格差别。
5. 实际完整A逐款导出；核212帧、7字幕、源片人物可见时像素、全程原声、峰值/响度、无黑屏/解码错误。
6. 从每条当前编码MP4提取真实动作帧，目检主动画持续成立；presentation rendered绑定单片SHA、计划指纹、证据SHA和review。程序不自动判断审美。
7. 最后冻结/打包当前工程与10条MP4，保留各自SHA、技术与视觉报告。未实际渲染的B没有整片PASS。

验收绑定使用presentation-check返回的canonical planning_sha256：校验器会把顶层purpose继承到clip后规范化，不能手工对缺少继承purpose的raw clip直接计算哈希。RenderPlan.fingerprint与展示计划planning_sha256含义不同，分别记录。
