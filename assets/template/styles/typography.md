# 模板demo v4 · 文字动画

版本4.0.0；用途template_demo；绑定digital-human-coffee-template-demo-v4-8480ms。
当前规则1.2优先；旧v3仅下方叠层的面积/可见时长不算动画主导。
主动画由src/styles/primary/TypographyPrimary.tsx独立实现。
本款showcase为[60,144)，共84帧，高于212帧每片至少71帧。
Root实际消费RenderPlan.showcase；组件useDemo读取scene.from/duration派生age/progress。
DemoCanvas为不透明1080×1920主画布，动画段人物完全被覆盖，口播声音连续。
主段不渲染视频、人像小窗、照片卡片或普通底部字幕。
Root统一7条真实字幕，y1630..1770区域留给字幕；主要图形文字到1580以内。
来源视频8.48秒/25fps/212帧与原声语序保持不变。
不新增客户PIP；portrait/detail只为源片提取参考，本款主段不使用。
高层主画面是大字号双行/纵列字排，不是普通底部字幕放大。
60..85数字人/帮你，85..125把话/说完，125..144省下/时间；不提前出现咖啡。
A主词横排并逐段换位，B主词纵列、次词移到右侧；线阵方向和揭字方向也重排。
字符错峰位移/旋转、强调整块遮罩、跨段重组与贯穿进度线协同。
四个旧support场景A/B保持原值，仅在主动画段之外由Root继续使用。
对应storyboard.json保留A/B并新增独立showcase.A/B，不能只写JSON不消费。
所有动画来自frame、age、ease与确定性三角函数；不使用CSS独立动画、随机数或墙上时钟。
字体仅StyleSans/StyleMono等已加载的随包字体，不回退系统字体。
A/B必须分别预览，不能把A成片审批借给B；本次A完整输出，B仅规划/关键帧。
关键帧按本主段选择，另看入场、段落变换和收尾动作序列。
动画时长按逐片区间并集计数，不能按画幅面积、十片合集或小叠层可见时间计数。
计划通过不等于视觉通过；必须看实际运动、层级、文字和字幕安全区。
最终以本次MP4 SHA与当前planning SHA绑定rendered证据，不能复用v1/v2/v3冻结记录。
