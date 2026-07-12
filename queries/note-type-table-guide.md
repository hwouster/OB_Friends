# Note Type Table 找不到 English9Qs — 解法

## 🎯 问题所在

看您截图的左边导航栏：

| 显示 | 状态 |
|------|------|
| **Obsidian_to_Anki settings** | （标题） |
| **Note type settings** | **粗体** ← 已展开 |
| **Note Type Table** | 轻体 ← **未展开** |
| **Folder settings** | **粗体** ← 已展开 |
| **Folder Table** | 轻体 ← 未展开 |
| **Syntax Settings** | **粗体** ← 已展开 |

您看到的页面是 **Syntax Settings** 的内容（Begin Note / End Note / Begin Inline Note / End Inline Note / Target Deck Line / File Tagging 这些控制 START/END 关键字）。

---

## ✅ 您要做的：展开 Note Type Table

### Step 1：在左边导航点 **Note Type Table**

注意，**Note Type Table** 这一行文字本身是「轻体」（不是粗体），但它**可以点**。点一下会展开新内容。

### Step 2：展开后您会看到

```
Note Type Table    ▼   (已展开)
   ├── Add Row    (右上角 + 按钮)
   ├── 现有的 row（如果有的话）
   └── 空白 row 让您填
```

### Step 3：新增一行给 English9Qs

如果您没看到任何 row（因为之前没设过）：

1. 点 **+ Add Row** 按钮（通常在表格右上角）
2. 跳出新的一行
3. **第一栏下拉选单**：选 **English9Qs**（← 这就是您 Anki 里的 Note Type）
4. 第二栏下拉：选 **Obsidian Link**
5. 第三栏下拉：选 **Context**
6. 第四栏（Custom Regexp）：留空

### Step 4：存档
卷到页面最下面点 **Save** 或设定会自动存档。

---

## 🤔 为什么 Note Type Table 是空的？

可能性：

1. **Obsidian to Anki 还没连接 Anki**
   - 要 Anki 开 + AnkiConnect 装好 + 设定正确
   - 第一次打开设定页时，插件会自动从 Anki 抓取 Note Type 列表
   - 如果 Anki 没开，Note Type Table 会是空的

2. **English9Qs 没成功汇入 Anki**
   - 重新确认：File → Import → 选 `English_9Qs_NoteType.apkg`
   - 在 Anki → Add → Type 下拉选单看有没有「English9Qs」

---

## 🔧 完整排错流程

### 检查 1：English9Qs 真的在 Anki 里？
1. 打开 Anki
2. 点 **Add** 按钮（顶部「+ Add」）
3. 看 **Type** 下拉选单
4. 应该看到：
   - Basic
   - English9Qs  ← 这个有就 OK
   - （其他您装过的）

**如果没看到 English9Qs：**
- File → Import → 选 `E:\Languages\English_9Qs_NoteType.apkg`
- 重启 Anki

### 检查 2：Anki 还在开？
- Note Type Table 需要连到 AnkiConnect 才会抓到 Note Type
- 如果 Anki 关了 → 开 Anki → 选 profile → 回 Obsidian 重新整理设定页

### 检查 3：AnkiConnect 是否正常？
- 浏览器打开 `http://localhost:8765`
- 应该看到 `AnkiConnect v.6`
- 如果空白或错误 → AnkiConnect 设定有问题

---

## 📸 完整流程图解

```
打开 Obsidian_to_Anki 设定页
        ↓
左边导航看到目录
        ↓
【情况 A】 Note Type Table 已经展开但空
   → 点 + Add Row
   → 选 English9Qs / Obsidian Link / Context
        ↓
【情况 B】 Note Type Table 是「轻体」（未展开）
   → 点 Note Type Table 这行
   → 展开后看是否空
   → 空的话点 + Add Row
   → 选 English9Qs / Obsidian Link / Context
        ↓
卷到下面点 Save
        ↓
回首页打开 s01e01.md
        ↓
点 ribbon 上的 Anki 图示
        ↓
右上角通知「All done!」
```

---

## ❓ 如果还是找不到

如果**点了 Note Type Table 还是空**、**+ Add Row 没反应**：

1. **确认 Anki 在开 + 选定 profile**
2. **检查 AnkiConnect port 8765**
   - `curl http://localhost:8765` 应该返回 AnkiConnect 讯息
3. **重启 Anki → 重启 Obsidian**
4. **打开 Obsidian Dev Tools（Ctrl+Shift+I）→ Console**
   - 看有没有红色错误讯息
   - 把错误贴给 Tina
