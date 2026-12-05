# 平台支持范围与真实验证

本Skill随包提供完整Remotion源码、锁文件、素材、音效、四类开源字体、十风格规范、A/B分镜与参考成片。源码可迁移不等于每个系统、架构和代理客户端都已实测。

Windows x64离线完整版另带Windows原生Node、npm、完整node_modules、Remotion浏览器、FFmpeg/ffprobe和Python科学依赖。它可以在本包所含环境中离线初始化和检查。通用版及Linux/macOS需要在目标系统重建依赖：锁定的`npm ci`、对应浏览器、Python 3.12私有venv及FFmpeg，不能复制Windows的`.exe`或node_modules过去使用。

## 系统与架构必须分别记录

| 组合 | 依赖方式 | 实测结论如何确定 |
| --- | --- | --- |
| Windows x64 | 离线完整版或本机原生重建 | 当前数字人v4十款A完整8.48秒/212帧1080p成片、技术与展示验收通过，A/B计划和关键帧已检查；B没有完整成片验收。当前身份与实际证据见current-baseline.json。旧平台报告另有基础检查，不混作本轮结果 |
| Linux x64 / WSL x64 | 目标Linux内原生重建 | 既有Ubuntu22.04 WSL2、glibc2.35测试：旧引擎9项测试与哈希、中文路径切换、HUD和3D各1秒1080p、解码/黑帧/音频同步及默认软件GL单帧通过；后续1.2纯规则测试21通过，全27项中23通过/4因缺Linux Node/npm跳过。未在Linux重验当前v4十款完整片，不代表所有发行版 |
| Linux arm64 | 目标Linux arm64内原生重建 | 未取得对应架构成功报告前为未实测；不能用x64报告代替 |
| macOS x64 / Intel | macOS 15+ Intel原生重建 | 当前没有本机Mac成功证据，明确标为未实测 |
| macOS arm64 / Apple Silicon | macOS 15+ arm64原生重建 | 当前没有本机Mac成功证据，明确标为未实测；也不能用Intel结果代替 |

Remotion当前要求**macOS 15+**。普通Linux发行版要求**glibc 2.35+**，例如Ubuntu 22.04+或Debian 12+，并需Chrome所需共享库；Alpine和NixOS不受支持。Amazon Linux 2023 ARM64的glibc 2.34是官方单独例外，不能推及其x64或其它旧glibc发行版。[官方系统要求](https://www.remotion.dev/docs#system-requirements)、[Linux依赖](https://www.remotion.dev/docs/miscellaneous/linux-dependencies)。

本包自检暂按普通Linux的glibc2.35下限执行，未适配Amazon例外。Linux默认使用swangle软件渲染，避免没有GPU时3D无法创建WebGL；原angle失败、swangle重试成功以及修复后不传GL成功的证据一起保留。macOS若驱动有问题可显式选择`--gl swangle`，仍需实机验证。

当前v4证据入口为[current-baseline.json](current-baseline.json)。[validation/](validation/)与[validation-summary.json](validation-summary.json)保留旧版运行时/平台测试原记录；机器绝对路径仅为历史审计，不用于目标机加载。旧1秒短片成功不等于当前十款v4已在Linux重渲染；本轮完整十款验收来自Windows，不宣称Mac或ARM新实测。

推荐Node 24与Python 3.12。本包科学依赖锁定了numpy 1.26.4等版本，不把Python 3.13/3.14视为已经可安装的等价环境。目标架构、Python版本、macOS版本、Linux libc与WSL标识都会写入平台报告。宿主客户端支持的最低系统版本也不能替代Remotion要求。

## 本地运行平台验证

使用新目录；脚本拒绝覆盖已有用户项目，也拒绝在Skill内部初始化。默认创建操作系统临时工作副本并保留报告和日志，不删除用户数据。

```text
python <Skill目录>/scripts/platform_smoke.py
python <Skill目录>/scripts/platform_smoke.py --project <Skill外的新项目> --report <报告路径.json>
```

以上不传`--install`，不会主动安装或下载依赖。Windows完整版会使用随包依赖。其它平台首次运行可能准确地停在缺少依赖的bootstrap阶段；这应记录为失败/未执行，而不是通过。

明确允许目标系统依赖下载并执行真实渲染时：

```text
python3.12 <Skill目录>/scripts/platform_smoke.py --project <Skill外的新项目> --report <报告路径.json> --install --render --expect-platform linux-x64
```

macOS把最后参数改为`macos-x64`或`macos-arm64`，Linux ARM64为`linux-arm64`。Windows完整版可用随包`runtime/windows-x64/python/python.exe`替换`python`，离线验证无需加`--install`。系统Node、FFmpeg和Linux共享库仍需准备好；本地脚本不会静默sudo、apt或brew安装。

脚本依次调用`manage.py init → bootstrap → doctor → check → switch`。`--install`仅显式传给bootstrap。检查doctor JSON确实`all_pass=true`，以及切换保留本包当前内容哈希并重建目标分镜；以该次实际报告记录的目标风格与步骤为准。

`--render`额外调用`manage.py render`并记录实际检查点JPEG哈希。需验证当前全画布Primary时，另选择该款showcase区间内的帧；口播段单帧不能证明Primary成功。平台smoke只是字体/浏览器/管线快速测试，不等于十款完整视频、全程字幕和音轨验收。[Remotion浏览器准备机制](https://www.remotion.dev/docs/renderer/ensure-browser)。

报告中只有已执行且成功的阶段才为`pass`；失败后的步骤为`not_run`，未请求渲染为`skipped`。无渲染的总体`pass`只意味着基础检查通过，报告会明确`validationLevel=basic-without-render`，不会伪造Mac或ARM结果。

## 手动CI模板

`tests/portable-smoke.yml`是待用户选择启用的GitHub Actions模板，不会装进新Remotion项目，也不触发发布。要使用它，把文件复制到**源码仓库根**的`.github/workflows/portable-smoke.yml`，提交完整Skill，再手动触发workflow。Skill单独作为仓库时`skill_path=.`；在大仓库中填其实际相对目录，例如`skill-packages/remotion-style-library`。

矩阵使用`windows-2022`、`ubuntu-24.04`、`ubuntu-24.04-arm`、`macos-15-intel`、`macos-15`。后两者分别对应Intel和Apple Silicon；脚本还会用实际`platform.machine()`断言结果，避免runner标签误判架构。[GitHub官方runner列表](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)。

首次CI原生重建需手动勾选`install_dependencies`；默认不授权安装。勾选后CI会在临时runner准备本机依赖，并传`--install`。矩阵中的失败会保留报告与日志，不用其它系统成功结果覆盖它。模板存在不代表这些CI任务已经运行，更不代表Mac已通过。

CI仅上传本次报告、doctor结果和可选关键帧作为测试证据，不发版、不推送网站、不更改代理账户。

提交到Git的应是**通用版源码与完整资产**：保留字体及许可证、素材、规范、分镜和基准参考；不要提交随包Windows运行时、浏览器大二进制、node_modules或venv。Chrome可执行文件可能超过GitHub单文件限制。顶层`.gitignore`为此排除了`runtime/`、`assets/template/node_modules/`、`.venv/`、`__pycache__/`与日志。CI必须按目标OS重新安装；离线完整版应作为ZIP分发。`manage.py bundle --edition windows-full`自行遍历完整目录，**不读取.gitignore**，因此这些Git忽略项仍可进入离线ZIP。

## 代理宿主是另一层

本平台脚本验证文件、依赖、计划和渲染，不验证Codex、Claude Code、WorkBuddy的Skill发现、信任、权限和UI。宿主安装/目录说明见[安装与运行](install-and-runtime.md)。WorkBuddy的Linux官方指南针对统信UOS与银河麒麟的具体版本/架构，不能表述成所有Linux发行版均支持；macOS客户端支持也不能降低Remotion的macOS 15要求。

对任意新系统，只有取得该系统、该架构实际运行的JSON证据后才更新实测表。Windows和WSL以外的平台保留未验证状态，直到它们自己执行成功。

## 本次1.3入口实测

[current-validation.json](current-validation.json)记录Windows34项单元全通过、当前工程8项测试/89项冻结依赖通过，以及手绘→HUD B独立计划和75/132两张真实主动画帧。Linux WSL运行34项，30通过、4因缺少原生Node/npm跳过；已明确拒绝继承PATH中的Windows npm。此结果不等于当前十款在Linux或macOS完成原生渲染。
