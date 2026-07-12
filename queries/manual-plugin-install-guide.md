---
title: Obsidian_to_Anki 手动安装指南
created: 2026-06-21
updated: 2026-06-21
type: query
tags: [setup, troubleshooting, integration]
---

# Obsidian_to_Anki 手动安装指南

> **状况：** Tina 在 Obsidian Community Plugins 搜不到「Obsidian to Anki」。
> **原因：** GitHub 仓库从 `Pseudonium/Obsidian_to_Anki` 转移到 `ObsidianToAnki/Obsidian_to_Anki`，Obsidian 官方插件市场还没重新列出。
> **解法：** 手动从 GitHub 安装最新版本（3.6.0）。

---

## ✅ Tina 已经帮您准备好了

档案位置：
```
E:\Languages\English\Friends\OB\Friends\.obsidian\plugins\obsidian-to-anki-plugin\
├── main.js         (1.9 MB)
├── manifest.json   (330 bytes)
├── styles.css      (322 bytes)
└── README.md       (6.6 KB)
```

备份 zip：
```
E:\Languages\obsidian-to-anki-plugin-3.6.0.zip
```

## ⚠️ Note Type 名称修正

之前的 `English_9Qs_NoteType.apkg` 无法汇入 Anki（model 名称含空格 + 残留孤立 notes）。
**修正后的版本：**

- 新档案：`E:\Languages\English9Qs_NoteType.apkg`（**无底线、无空格**）
- Note Type 名称：`English9Qs`
- 干净的 collection.anki2（无 placeholder notes / cards）
- Obsidian 模板、episodes 档案都用 `English9Qs`

---

## 🚀 启用步骤

### 步骤 1：重启 Obsidian
1. 完整关闭 Obsidian（**File → Exit**，不只是关视窗）
2. 重新打开 Obsidian
3. 打开您的 Friends vault

### 步骤 2：开启 Community Plugins（如果还没开）
1. **⚙ Settings**（左下角齿轮）
2. 左边 → **Community plugins**
3. 如果看到「Turn on community plugins」→ 点下去

### 步骤 3：找到并启用 Obsidian_to_Anki
1. 还在 Community plugins 页面
2. 在 **Installed plugins** 区应该看到 **Obsidian_to_Anki**
3. 点右边的 **Enable**（蓝色开关）

> 💡 如果没看到，往下卷找「Obsidian_to_Anki」或用搜寻框

### 步骤 4：检查 Anki 是否开着
- Anki 必须保持开启
- AnkiConnect 必须已装好（代码 `2055492159`）
- AnkiConnect Config 必须有 `app://obsidian.md`

### 步骤 5：第一次设定
1. 点左边的 Anki 图示（ribbon icon）
2. 应该会跳出 plugin 设定
3. 检查 Note Type Table 是否出现
4. 设定 File Link Field / Context Field（见下方）

---

## 🎯 Note Type Table 设定（您专属的 English9Qs）

### 找到 English9Qs 这一行
在 Obsidian to Anki 设定页 → 展开 Note Type Table → 找到 `English9Qs`

### 三个栏位

| 栏位 | 要选的值 |
|------|---------|
| **File Link Field** | `Obsidian Link` |
| **Context Field** | `Context` |
| **Custom Regexp** | （留空） |

### Default 设定

| 项目 | 值 |
|------|---|
| Tag | `Obsidian_to_Anki` |
| Deck | `Default` |
| Add File Link | ✅ |
| Add Context | ✅ |
| ID comments | ✅ |
| Scheduling interval (minutes) | `30` |

---

## 🧪 测试安装

### 测试 1：插件有响应
1. 打开 `episodes/s01e01.md`
2. 看左边 ribbon 有没有 Anki 图示
3. 点 Anki 图示（应该跳出「Scanning vault...」通知）
4. 等 1-2 秒应该看到「All done!」

### 测试 2：Anki 有卡片
1. 打开 Anki Desktop
2. 选 Default deck
3. 看有没有新卡片
4. 应该看到 **15 张来自 S01E01 的卡片**

### 测试 3：Obsidian to Anki ribbon icon
1. 左边的 ribbon（工具列）
2. 应该看到一个 Anki 卡片的 icon
3. 这是「Scan vault」的快速键

---

## 🔧 如果还是不能用

### 排查 1：plugin 没出现在 Installed plugins
- 检查档案是否真的在 `.obsidian/plugins/obsidian-to-anki-plugin/` 下
- 完整重启 Obsidian（**不是关视窗**）
- 检查 Obsidian 是否为最新版本（v0.9.20 以上）

### 排查 2：plugin 出现但不能 sync
- Anki 必须开着
- AnkiConnect 必须装好且 Config 正确
- 检查防火墙是否挡 127.0.0.1:8765
- 重启 Anki → 重启 Obsidian

### 排查 3：Scan vault 没反应
- 打开 Dev Tools（Ctrl+Shift+I 或 ⌘+⌥+I）
- 看 Console 是否有错误讯息
- 把错误讯息贴给 Tina

### 排查 4：Cards 出现但栏位空白
- 检查 Note Type Table 中 `English9Qs` 是否设为 File Link Field / Context Field
- 检查 Default 的 Add File Link / Add Context 都已开启
- 在 Anki 看卡片背面是否真的有内容

---

## 📦 如果 Tina 帮您备份的档案损坏了

可以重新从 GitHub 下载：

```bash
# 最新版（v3.6.0）
https://github.com/ObsidianToAnki/Obsidian_to_Anki/releases/download/3.6.0/obsidian-to-anki-plugin-3.6.0.zip

# 解压后放入 .obsidian/plugins/obsidian-to-anki-plugin/
```

---

## 💡 备选方案

如果 Obsidian_to_Anki 真的不能装，Tina 准备了**两个备选方案**：

### 备选 A：Spaced Repetition 插件
- 支援 Obsidian 原生闪卡（不需要 Anki）
- 但功能比 Obsidian_to_Anki 简单

### 备选 B：Yanki 插件
- 新的 Obsidian → Anki 同步插件
- 纯 Markdown 语法
- Tina 还没测过，但有潜力

如果您想用备选方案，告诉 Tina，我们改用 Yanki。

---

## 🆚 与原本文章的差异

本 Wiki 原本参考的文章说 Obsidian to Anki 是搜得到的 — 但 2026 年的现在，因为仓库转移的关系，**Community Plugins 暂时拿掉**了。我们用手动安装解决。

未来如果 Obsidian 官方重新审核上架，您可以：
1. 移除手动安装的资料夹
2. 重新从 Community Plugins 装一次
3. 设定会自动保留
