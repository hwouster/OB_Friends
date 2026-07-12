# Note Type Table 看不到 Note Types — 排错指南

> 状况：在 Obsidian_to_Anki 设定页里 Note Type Table 看不到 English9Qs，但 Anki 端确认有。

---

## ✅ 已验证的现状

- ✅ Anki 在跑
- ✅ AnkiConnect 已装 + config 正确（含 `app://obsidian.md`）
- ✅ modelNames API 回应包含 "English9Qs"
- ❌ Obsidian to Anki plugin 看不到 English9Qs

---

## 🎯 Tina 做的修复

1. **删除 plugin 的 data.json**（下次启动 Obsidian 会重新初始化）
   - 备份：`data.json.bak_before_reset`
   - 位置：`.obsidian/plugins/obsidian-to-anki-plugin/data.json`

---

## 🚀 您现在要做的

### 1. 完全关闭 Obsidian
- 右上角 X 不是关 Obsidian
- 真正关闭：**File → Quit Obsidian** 或 **Ctrl+Q**

### 2. 重启 Obsidian
- 启动 Obsidian → 打开 Friends vault

### 3. 打开 plugin 设定
1. **⚙ Settings** → **Community plugins**
2. 找到 **Obsidian_to_Anki**
3. 点 **Options**

### 4. 打开 DevTools（关键！看错误）
- Windows: **Ctrl+Shift+I**
- Mac: **Cmd+Opt+I**
- 切到 **Console** 分页

### 5. 检查 Note Type Table
- 展开 Note Type Table
- **应该看到**：`9Qs` 和 `English9Qs` 等所有 Anki 的 Note Types
- 如果还是空的，按 **Regenerate** 按钮
- 看完 Console 里的错误讯息

### 6. 设 File Link Field / Context Field
- 在新加的 `English9Qs` row 里：
  - File Link Field → `Obsidian Link`
  - Context Field → `Context`

---

## 🔍 如果还是有问题

### 看 Console 错误
打开 DevTools (Ctrl+Shift+I) → Console

**最常见的错误**：
- `CORS error` → CORS 还是被拒
- `Failed to fetch` → 连不上 AnkiConnect
- `modelNames is not defined` → plugin 初始化失败

把错误讯息贴给 Tina 帮您看！

### 万能解法：彻底重置 plugin
如果还是不行：
1. 完全关闭 Obsidian
2. 删除整个 `.obsidian/plugins/obsidian-to-anki-plugin/` 资料夹
3. Tina 重新帮您手动装一次

---

## 📂 备份位置

- Plugin data 备份：`.obsidian/plugins/obsidian-to-anki-plugin/data.json.bak_before_reset`
