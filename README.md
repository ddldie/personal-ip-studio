# Personal IP Studio · 个人 IP 设计工作室

把人物照片或已有角色图转成可复用的个人 IP 创作流程：六款角色设计、14 张品牌视觉 PNG、角色母图与 GIF，以及可离线浏览的品牌看图册。

这是一个中文 Agent Skill 和配套 Python 工具项目。Skill 负责指导创作；实际生成图片或 GIF，需要运行环境提供相应的媒体工具。项目不内置模型、账号、API 密钥或个人照片。

## 能做什么

| 入口 | 输入 | 交付 |
| --- | --- | --- |
| 角色设计 | 有权使用的人物照片、必要偏好 | 同一画风的六款完整角色对比图及设计说明 |
| 品牌视觉 | 已确认的角色图、准确 LOGO 文字 | 14 张独立 PNG、色值、提示词和制作记录 |
| 角色动画 | 已确认角色、动作与播放要求 | 母图、实际可播放的 GIF 和实测参数 |
| 本地看图册 | 14 张 PNG、制作记录 JSON | 单张翻页、原图下载、色值与制作说明 |

可以只进入其中一个阶段，已有角色不必重做六案。用户本次指定的画风、数量和范围优先于默认方案。详细制作规格从 [SKILL.md](skills/personal-ip-studio/SKILL.md) 按阶段读取。

## 安装 Skill

1. 下载或克隆这个仓库。
2. 将整个 `skills/personal-ip-studio` 文件夹复制到所用 Agent 支持的 skills 目录，保留内部结构。
3. 让 Agent 读取该文件夹中的 `SKILL.md`。支持 `$skill-name` 的工具可使用 `$personal-ip-studio` 调用。

不同客户端的发现目录与安装方式可能不同，请以该客户端的说明为准。不提供图像或动画工具的环境，可以读取规格和准备提示词，但无法只靠本项目生成媒体。

可直接使用的请求：

```text
使用 $personal-ip-studio，基于我上传的照片设计六款角色。
先确认缺失的设计偏好；六款保持同一套穿搭和画风。
```

```text
使用 $personal-ip-studio，只为这张已经定稿的虚构角色制作品牌视觉。
LOGO 使用准确文字 MINT LAB。不要重新设计角色。
```

```text
使用 $personal-ip-studio，让这张角色图轻轻挥手。
1:1，全身，自然节奏，循环播放，保留角色原有画风。
```

## 试运行看图册

配套脚本只依赖 Python 3.10 或以上的标准库。运行以下命令不调用任何付费服务，也不生成 AI 图片：

```bash
python tools/demo_gallery.py
```

然后打开 `outputs/demo/品牌视觉看图册.html`。示例包含 14 张程序绘制的色块占位 PNG 和虚构制作记录，仅用于验证翻页、原图链接、提示词与配色显示，不代表角色或品牌设计成品。

示例目录必须为空，脚本不会覆盖已有成品。需要再次运行时指定一个新目录：

```bash
python tools/demo_gallery.py --output outputs/another-demo
```

制作真实看图册时，将实际生成且检查过的 14 张 PNG 放在同一目录，参照 [完整示例记录](examples/gallery-manifest.example.json) 填写记录：

```bash
python skills/personal-ip-studio/scripts/build_gallery.py outputs/my-brand outputs/my-brand/manifest.json
```

准确文件名、数据结构和交付检查见 [看图册说明](skills/personal-ip-studio/references/viewer.md) 与 [品牌规格](skills/personal-ip-studio/references/brand.md)。PNG 检查只读取文件头与尺寸，不代替图片完整解码或人工审图。

## 项目结构

```text
skills/personal-ip-studio/  Skill、阶段规格、看图册模板与构建脚本
examples/                  不含真人信息的完整制作记录示例
tools/                     示例、发布检查与 ZIP 打包
tests/                     看图册与发布隐私边界检查
.github/                   自动检查和 Issue / PR 模板
docs/                      发布方法与隐私说明
release-files.json         进入 ZIP 的明确文件清单
```

## 检查与打包

```bash
python tools/check_release.py
python -m unittest discover -s tests -v
python tools/package_release.py
```

打包脚本只收集 `release-files.json` 中明确列出的文件，生成位于仓库外的 `personal-ip-studio-v0.1.0.zip`，不附带 Git 历史、缓存或演示输出。目标 ZIP 已存在时会停止；可用 `--output` 指定新路径。

GitHub Actions 已配置 Linux / Windows、Python 3.10 / 3.14 检查；远端结果以实际运行记录为准。贡献方法见 [CONTRIBUTING.md](CONTRIBUTING.md)，初次发布见 [发布指南](docs/publishing.md)。

## 隐私与许可

项目仅分发通用创作流程、代码、模板和虚构示例。照片、私人角色定稿、客户素材、账号信息、制作输出及本机路径不属于发布内容。公开 Issue 和 PR 也请使用虚构或已脱敏素材，详见 [隐私说明](docs/privacy.md)。

源码和文档使用 [MIT License](LICENSE)。用户输入、第三方图片、字体及模型生成内容的权利与服务条款需分别确认，MIT 许可不会替这些素材授予权利。

## English overview

A Chinese-language Agent Skill for personal character design, 14-image brand identity deliveries, and character GIF workflows. Includes a dependency-free Python gallery builder, synthetic demo data, release checks, and allowlisted ZIP packaging. Actual image and animation generation requires compatible tools in the host environment. No personal photos, credentials, or private project outputs are included.
