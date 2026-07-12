---
title: Obsidian to Anki 设定检查清单
created: 2026-06-21
updated: 2026-06-21
type: query
tags: [setup, integration, checklist]
---

# Obsidian to Anki 设定检查清单

> Tina 整理：照这个清单一项项打勾即可

## Anki 端

- [ ] Anki 已安装并开启
- [ ] 已选定要使用的 profile
- [ ] 已安装 AnkiConnect 插件（代码 `2055492159`）
- [ ] 已修改 AnkiConnect Config（包含 `app://obsidian.md`）
- [ ] 已重启 Anki 让设定生效
- [ ] 测试 `http://localhost:8765` 有回应
- [ ] 已导入 `English9Qs_NoteType.apkg`（**注意无底线、无空格**）
- [ ] 在 Add → Type 下拉看到 **English9Qs**

## Obsidian 端

- [ ] 已打开 vault（`E:\Languages\English\Friends\OB\Friends`）
- [ ] 已开启 Community plugins
- [ ] 已安装 **Obsidian to Anki**（作者 Pseudonium）
- [ ] 已启用（Enable）Obsidian to Anki
- [ ] 设定页看到「Connected to Anki」讯息

## Obsidian to Anki 设定

### Note Type Table
- [ ] File Link Field → `Obsidian Link`
- [ ] Context Field → `Context`

### Default
- [ ] Tag → `Obsidian_to_Anki`
- [ ] Deck → `Default`（或自订）
- [ ] Add File Link → ✅
- [ ] Add Context → ✅
- [ ] ID comments → ✅
- [ ] Scheduling interval → `30`（自动 scan）

## 第一次 Scan 验证

- [ ] 打开 `episodes/s01e01.md`
- [ ] 点 ribbon 上的 Anki 图示（或 Ctrl+P → Scan vault）
- [ ] 看到「All done!」
- [ ] 打开 Anki → Browse → 看 English9Qs
- [ ] 应该有 **15 张卡片**
- [ ] 卡片包含 title / topic / difficulty / pronunciation / Q&A / t / source url
- [ ] 卡片底部有 Context + Obsidian Link（自动填入）

## 完成后的每日使用

- [ ] 打开 Obsidian 写笔记 / 复习 wiki
- [ ] Tina 帮您产出新集页（含 15 张新卡）
- [ ] 每次修改完笔记后，点 Anki 图示 scan vault 同步
- [ ] 打开 Anki 复习卡片
- [ ] Tina 也会每周帮您做 lint / 跨集整理

## 排错速查

| 问题 | 解决方法 |
|------|---------|
| Scan 后没卡片 | 检查 START/END 区块、Note Type 大小写 |
| 卡片栏位空白 | 检查 File Link/Context Field 设定 |
| 连不上 Anki | Anki 必须开着、检查 8765 port |
| Obsidian to Anki 找不到 | 重启 Anki + 重启 Obsidian |

## Tina 准备好的档案

- `English9Qs_NoteType.apkg` — Note Type 模版（**名称无空格**：`English9Qs`）
- `SCHEMA.md` — Wiki 规则
- `episodes/s01e01.md` — 第一个测试集（用 `English9Qs` Note Type）
- `Template/Episode.md` — 集分析页模板

## ⚠️ 命名一致性

档案名 / Note Type / Obsidian 模板里的 **Note Type 名称都要一致**（`English9Qs`）：
- Anki 里看到的：`English9Qs`
- Obsidian 模板 `START English9Qs ... END`：用 `English9Qs`
- Obsidian to Anki Note Type Table 第一栏：选 `English9Qs`

之前版本用 `English_9Qs` 加底线 + 空格 `English 9Qs` 会导致无法汇入，已修正。
