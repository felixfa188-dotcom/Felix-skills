# skill-display-name

给 Codex 个人技能设置中文或自定义显示名，保留原来的调用名和目录。仅使用 Python 3.10+ 标准库。

## 安装

下载 [Felix-skills](https://github.com/felixfa188-dotcom/Felix-skills) 并解压，将其中的 skill-display-name 文件夹复制到个人技能目录，重新打开 Codex。也可以直接告诉 Codex：

    请安装 https://github.com/felixfa188-dotcom/Felix-skills/tree/main/skill-display-name

在 Codex 中输入「使用 $skill-display-name，把 grill-me 的显示名称改成需求深度解析」。批量处理时列出各技能和新名称，可先要求只预览。

## 命令行

在本技能根目录执行。第一条预览，第二条写入。

    python scripts/rename.py grill-me "需求深度解析"
    python scripts/rename.py grill-me "需求深度解析" --apply

默认在本技能真实路径的上一级查找同级技能。可追加 --root 指定个人技能根目录，使用目标文件夹名。目标必须含 SKILL.md。

## 备份和限制

每次修改已有配置都会在目标 agents 目录创建一份唯一的 .bak 备份。恢复前核对后续更改，将对应备份复制回 openai.yaml。首次创建配置时可撤销该新文件。界面刷新取决于客户端。

脚本只适用于可信个人目录和常规缩进的块式 YAML，未实现完整 YAML 解析。复杂配置请手动检查。新建配置需要文件系统支持硬链接。避免同时编辑同一文件。

MIT License

