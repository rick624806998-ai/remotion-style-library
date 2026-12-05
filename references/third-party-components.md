# 随包组件与许可位置

- 四类字体：`assets/template/public/fonts/*-OFL.txt`，来源和哈希见 `font-assets.json`。
- Remotion/React/Three.js/Rspack等完整npm依赖：离线完整版的 `assets/template/node_modules/`，原package.json、LICENSE、NOTICE和锁文件保留。
- Remotion配套Chrome Headless Shell：依赖树 `.remotion/chrome-headless-shell/`，原许可证保留。
- Node.js/npm/npx：`runtime/windows-x64/nodejs/`，包含官方Node LICENSE与npm包内许可。
- FFmpeg/ffprobe/ffplay：`runtime/windows-x64/ffmpeg/`，保留原LICENSE、README、doc、presets。
- Python与二进制科学计算库：`runtime/windows-x64/python/`，保留各包license/dist-info。

运行时版本、来源与校验记录见 `runtime/windows-x64/runtime-manifest.json`。
用户原始图片/视频属于用户提供素材，仅用于本次私有可迁移Skill与参考样片；公开分发前由素材权利人决定可分享的范围。
本包未加入账户、登录凭证或API密钥。
