# 安装、跨系统与跨代理迁移

整个 `remotion-style-library` 目录一起迁移，不能只复制SKILL.md。当前Skill1.3.0内置数字人v4引擎4.0.0，8.48秒/212帧；十款A完整成片已验收，B仅计划/静帧。身份索引见[current-baseline.json](current-baseline.json)。以下安装路径均从用户主目录计算，不写死盘符；每个代理只保留一份同名Skill。

## 分发包

- **通用版**：完整Remotion工程源码、锁文件、素材、音效、四类开源字体、十种参考视频、规范、A/B分镜及脚本。在Windows/macOS/Linux按当前系统安装原生依赖。
- **Windows x64离线完整版**：另带Node/npm/npx、完整node_modules、Remotion CLI、配套Chrome Headless Shell、FFmpeg/ffprobe与Python及数值依赖。无须另装开发环境。里面的.exe和Windows原生模块不能在macOS/Linux运行。

Linux/macOS并非离线二进制发行包。首次bootstrap需要网络和本机Node、Python、FFmpeg；安装完成后项目使用本地字体与素材，不依赖当前聊天或外部媒体账户。

## 三种代理的安装入口

先解压Skill，再执行对应一行。Windows完整版的 `python` 可替换为 `<Skill目录>/runtime/windows-x64/python/python.exe`；macOS/Linux使用 `python3.12` 或兼容Python。

```text
python <Skill目录>/scripts/manage.py install --agent codex
python <Skill目录>/scripts/manage.py install --agent claude-code
python <Skill目录>/scripts/manage.py install --agent workbuddy
```

| 代理 | 默认用户级位置 | 项目级位置 | 调用方式 |
| --- | --- | --- | --- |
| Codex | 已有CODEX_HOME/skills或~/.codex/skills时沿用，否则~/.agents/skills | .agents/skills | `$remotion-style-library` |
| Claude Code | ~/.claude/skills | .claude/skills | `/remotion-style-library` |
| WorkBuddy | ~/.codebuddy/skills（用户级CodeBuddy配置兼容） | .codebuddy/skills | “使用remotion-style-library技能……” |

项目级安装加 `--destination <项目的skills目录>`。安装器不会覆盖现有同名目录，也不会更改代理账户、设置、权限或启动钩子。

macOS/Linux也可执行 `sh <Skill目录>/install.sh --agent claude-code`（默认python3，可通过PYTHON指定3.12）。Windows有Codex/Claude Code/WorkBuddy各自的.cmd入口。

**WorkBuddy图形界面**：技能 → 添加技能 → 上传技能 → 选通用版ZIP。若大包上传遇到当前客户端大小限制，解压到上述目录并新建会话；保留素材、字体和TSX。导入后确认已启用。

代理未识别新Skill时重新加载或新建会话。Claude Code本地目录安装只代表本地会话可发现，不自动同步到Claude云会话。

## 目标电脑准备环境

通用版推荐Node 24 LTS、Python 3.12（锁定科学包支持3.10–3.12），以及含blackdetect、loudnorm、libx264与AAC的FFmpeg/ffprobe。预览标签由Pillow读取随包字体绘制，无需FFmpeg的drawtext编译选项。macOS选择Apple Silicon或Intel原生Node；Linux选择x86_64或ARM64，不能跨架构复用node_modules。Linux的Chrome还需要对应发行版的浏览器共享库；缺失时doctor/短渲染应失败并报告。

**本包锁定Remotion 4.0.540，最低要求macOS 15+、Linux glibc 2.35+（如Ubuntu 22.04、Debian 12）。Alpine与NixOS不在Remotion支持范围内。** WorkBuddy能在macOS 12或某国产Linux启动，不代表这个渲染器也支持该系统；需同时满足宿主和Remotion要求。老UOS/麒麟若glibc不足，应在满足条件的机器渲染，不能静默降级Remotion破坏版本锁。

```text
python <Skill目录>/scripts/manage.py init --project <Skill外的新项目绝对路径> --mode new --purpose final_video
python <Skill目录>/scripts/manage.py bootstrap --project <项目路径> --install
python <Skill目录>/scripts/manage.py doctor --project <项目路径>
python <Skill目录>/scripts/manage.py check --project <项目路径>
```

新任务先按[适配清单](adapt-new-content.md)替换真实内容，填写本次presentation-policy，再规划和渲染。模板展示用`--purpose template_demo`；复现本包当前数字人示例用`--mode baseline`并保留其template_demo用途。旧火锅历史复现须使用对应旧1.2包，不能据旧基准通过声明符合当前规则。

bootstrap在工作副本执行锁定的npm ci，准备Remotion浏览器，并在需要时建立Python私有venv；不安装全局npm包、不修改系统Python。系统Node、Python、FFmpeg及Linux共享库由目标电脑准备，不静默sudo/apt安装。Ubuntu等发行版Python需有venv和ensurepip；如系统禁用ensurepip，可先用PyPA virtualenv在项目中建立.venv，再执行bootstrap。

Windows完整版初始化可加 `--offline`。执行Python、Node和FFmpeg优先选随包版本。通用版在Windows也支持本机环境。

之后运行[平台验证脚本](platform-support.md)，验证真实字幕、照片、音频与3D渲染。只有该电脑检查通过后才标为该组合已实测。doctor不代替视觉验收。

3D与Studio在Linux默认使用软件`swangle`，不要求物理GPU；Windows/macOS默认`angle`。需排查驱动问题时可给manage render显式加`--gl swangle`等官方后端参数；覆盖项仍使用同一配套浏览器，不改用户浏览器。软件渲染可能较慢，不能用空白3D画面当作成功。

## 运行细节

同一项目的同一bundle cache不要并行渲染A/B或不同style；依次运行，或使用真正隔离的项目/缓存，避免写入锁与错用缓存。只改一款时按该款及共享依赖SHA决定重验范围，见[验收与版本](quality-and-version.md)。

嵌入式Python执行helper时，要保证helper所在目录已进入`sys.path`。优先直接运行脚本绝对路径；若由`-c`、`runpy`或动态import调用，先加入解析后的`<Skill>/scripts`（项目helper则加项目scripts），再导入相邻模块。不要靠当前工作目录偶然找到`presentation_policy`等依赖，也不要修改系统Python路径。

## 跨模型行为

三种代理共用[当前展示规则](presentation-policy.md)、风格规范、TSX、分镜与RenderPlan验证；客户画中画主视觉与逐条demo三分之一门槛不依赖聊天记忆。agents/openai.yaml只是Codex可选显示信息，其他代理不读取它也能工作。不使用代理专属Shell插值、MCP、账户授权或聊天记忆。

代理需具备文件读写、命令执行和视觉检查能力。固定规则和资产不等于所有模型创作质量相同；新素材仍按[适配清单](adapt-new-content.md)制作验收。不会修改代理信任或权限设置绕过宿主限制。

## 已有依据（原迁移文档核对于2026-11-05）

- [Codex Skills](https://learn.chatgpt.com/docs/build-skills)
- [Remotion系统要求](https://www.remotion.dev/docs)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [WorkBuddy：上传本地技能包](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
- [WorkBuddy：项目配置与.codebuddy/skills](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project)
- [WorkBuddy：用户级配置兼容](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Setting)
- [CodeBuddy技能目录](https://www.codebuddy.cn/docs/cli/skills)
- [WorkBuddy macOS](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Installation-Mac-Guide)、[统信UOS](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Installation-UOS-Guide)、[银河麒麟](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Installation-Kylin-Guide)。宿主支持范围以官方说明为准，不能推断所有Linux发行版均有WorkBuddy客户端。
