# 第三方组件与素材说明

本说明用于区分本仓库代码、第三方软件、字体和媒体素材。仓库公开可访问不等于全部内容采用同一开源许可证，也不替代随文件附带的正式许可文本。

## 工程代码与 Skill

[示例工程 package.json](assets/template/package.json) 的当前许可字段为 `UNLICENSED`。本次 GitHub 发布不为工程或 Skill 新增 MIT、Apache 或其他许可授权；需要超出适用法律与明确授权范围的复制、修改、商业使用或再分发时，联系权利人确认。

Skill v1.3.0 与冻结示例引擎 v4.0.0 是独立版本身份。当前冻结锁保留原创建时记录，历史记录不因公开发布而改变。第三方软件的许可不被该 `UNLICENSED` 字段覆盖。

## 字体

下列字体采用随包的 **SIL Open Font License 1.1**。正式版权、保留字体名称及条件以各字体的完整文本为准：

| 字体 | 工程别名 | 完整许可 |
| --- | --- | --- |
| Noto Sans SC | `StyleSans` | [NotoSansSC-OFL.txt](assets/template/public/fonts/NotoSansSC-OFL.txt) |
| ZCOOL KuaiLe | `StyleHand` | [ZCOOLKuaiLe-OFL.txt](assets/template/public/fonts/ZCOOLKuaiLe-OFL.txt) |
| Lora | `StyleSerif` | [Lora-OFL.txt](assets/template/public/fonts/Lora-OFL.txt) |
| Roboto Mono | `StyleMono` | [RobotoMono-OFL.txt](assets/template/public/fonts/RobotoMono-OFL.txt) |

官方字体二进制未作自定义裁剪或修改。来源固定修订、原始文件链接和 SHA-256 记录在 [font-assets.json](references/font-assets.json)。保留字体版权及 OFL 文本；按对应许可处理单独销售、修改名称与再分发。本仓库未附带微软系统字体。

## Remotion、React、Three.js 及其他依赖

依赖及锁定版本见 [package.json](assets/template/package.json) 和 [package-lock.json](assets/template/package-lock.json)。Git 源码仓库不包含安装后的 `node_modules`；在目标系统安装时应保留各软件包的 LICENSE、NOTICE 及相关条款。

Remotion 具有其自身的许可与商业使用条件；本仓库不授予额外 Remotion 权利，也不以工程的公开发布替代其许可。React、Three.js、浏览器、构建工具、Python 包等也继续适用各自的许可。

Windows x64 离线发行包包含第三方 Node/npm、Python 与科学依赖、FFmpeg/ffprobe、Chrome Headless Shell 以及 Remotion 依赖。相关随包版权与许可文件应随对应二进制保留。其 Windows 原生二进制不能视作适用于 macOS/Linux 的发行包。FFmpeg 的实际构建选项及随包许可决定其再分发义务，不能只凭项目名称判断。

既有发行包的组件与许可记录保留于 [third-party-components.md](references/third-party-components.md)，按其原记录范围阅读；本次发布不将旧记录改写为新的法律审查或新平台实测。

## 原片、原声、人像与参考媒体

本仓库含用于复现及比较风格的示例原片、原声、派生图像、十条参考成片和复核帧。它们的版权、肖像、声音及其他权利与软件代码、字体许可分别处理；不因公开下载而授予代言、真实案例、产品认证或无限商业再利用权。

新客户任务使用客户提供并获准使用的输入；自制或生成的解释画面须按真实来源登记，不冒充客户实拍、真实商品、现场证据或未经提供的数据。不要将内置人物、台词及场景误当作新客户素材。

## 保留身份与复核记录

SHA-256、冻结锁及验收文件用于确认交付与参考身份，不构成第三方权利证明或法律授权。重新渲染的输出需记录本次实际检查范围；旧版技术通过不替新成片或新平台验收。

## 本次公开发布范围

2026-12-05，发布者明确选择公开完整 Skill、样片、原片、原声及人像素材。本次发布记录与既有私有迁移包的历史说明分别保留；公开分发不新增第三方许可或对下载者授予无限素材使用权。
