# English9Qs Note Type 安装指南（修正版）

## 🎯 状况

之前 Tina 用 `.apkg` 汇入失败，原因是：
- **您的 Anki 是新版**（ver=18，新 schema：用 `notetypes` / `fields` / `templates` / `decks` 分开的表）
- **Tina 之前生成的 .apkg 用的是旧 schema**（把 note type 存在 `col.models` JSON 字段里）
- 新版 Anki 不会自动把旧 schema 转新表 → 汇入后「找到 0 则笔记」

## ✅ Tina 的解法

**直接写入您的 Anki 数据库**（绕过 .apkg 汇入的限制）：
- 备份：`collection.anki2.bak_tina`（已自动产生）
- 写入位置：`notetypes` / `fields` / `templates` 三张表
- Note Type ID：`1782049245106`
- Note Type 名称：**`English9Qs`**（无空格）
- 37 字段 + 9 模板

## 🔧 您现在要做的

### Step 1：关闭 Anki（重要！）
- **完全关闭 Anki**（不是关视窗，要 Exit）

### Step 2：重新打开 Anki
- 启动 Anki
- 它会读入数据库，看到新的 English9Qs

### Step 3：验证
1. 点 **Add** 按钮（顶部「+ Add」）
2. **Type** 下拉选单
3. 应该看到 **`English9Qs`** 选项

### Step 4：回 Obsidian 设定
1. 展开 Obsidian to Anki 设定页
2. 展开 **Note Type Table**
3. 第一栏下拉 → 选 **`English9Qs`**
4. File Link Field → `Obsidian Link`
5. Context Field → `Context`

## 🎉 完整字段架构

### Note Type：English9Qs
- 37 字段，9 模板（最多产生 9 张卡片/笔记）
- 卡片正面：显示题目 + 音标 + 例句提示
- 卡片背面：显示答案 + 完整内容 + 主题/难度 tag + 上下文

### 字段顺序
```
1. title (20pt)
2. topic
3. difficulty
4. pronunciation (20pt)
5. content
6. example
7. Context (14pt, 自动填入)
8. Obsidian Link (14pt, 自动填入)
9. Q1 / A1 / t1
10. Q2 / A2 / t2
...
17. Q9 / A9 / t9
18. audio (14pt)
19. source url (14pt)
```

## ⚠️ 万一出问题回滚

如果 Anki 启动后异常：
1. 完全关闭 Anki
2. 把备份档 `collection.anki2.bak_tina` 覆盖回 `collection.anki2`
3. 重新打开 Anki → 恢复到 Tina 改之前

备份档位置：
```
C:\Users\23547\AppData\Roaming\Anki2\使用者 1\collection.anki2.bak_tina
```

## 💡 为什么这个方法可行

- Tina 在您关机时直接改 SQLite 数据库
- Anki 启动时会读这个档案、cache 到记忆体
- 新增的 Note Type 会被 Anki 视为合法（因为结构跟它内部格式一致）
- 不会破坏其他 Note Type / 笔记

## 📊 验证清单

- [ ] Anki 已关闭
- [ ] 重新打开 Anki
- [ ] Add → Type 看到 `English9Qs`
- [ ] 回 Obsidian → Note Type Table 选到 `English9Qs`
- [ ] File Link Field / Context Field 设定完成
- [ ] 测试 scan vault 产生 15 张卡片
