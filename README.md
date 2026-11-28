# apparel-sku-eagle-image-curator

版本 **2026.11.28** · 发布日期 2026-11-28 · 入口 [SKILL.md](SKILL.md)

## 用途

按需求表和 Eagle 标签批量选择场景底图，同时目视整理 SKU 原有素材和 `上身` 中的产品图。

## 在 Codex 中调用

将仓库中的 Skill 文件夹放入 Codex 的 skills 目录，确认入口为 `SKILL.md`。在新对话中复制下面的指令并替换占位内容。

```text
使用 $apparel-sku-eagle-image-curator。目标是「SKU 根目录」，需求表是「Excel 路径」。按场景和模特性别从 Eagle 取图，先审核整理计划。
```

## 输入与交付

提供 `.xlsx` 与由完整 SKU 命名的直接子目录。需求列包括 SKU、`场景需求`、`模特性别`、`平铺图`。平铺图可以嵌入、链接到文件或目录。

运行中的 Eagle 与其 MCP 插件、Python、openpyxl、Pillow。复制选中底图，保留同款异色与套装组件，归档不匹配文件，交付预检计划与执行日志。

