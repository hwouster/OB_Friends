# English9Qs Note Type 建立 — 最终方案

> Tina 直接改 SQLite 数据库这条路风险太高（Anki 25 的 binary format 复杂，Tina 试了 3 次还是报错）。
> 用 **Anki 自己的 Note Types 编辑器**来新增，是最稳的方案。

---

## 🎯 方案：在 Anki 内手动新增 Note Type

### Step 1：打开 Anki
- 启动 Anki Desktop
- 选您的 profile

### Step 2：开 Note Types 管理
1. 顶部 Tools 选单 → **Manage Note Types**
2. 跳出「Note Types」视窗
3. 左下角点 **Add**
4. 跳出「Add Note Type」对话框

### Step 3：选「Clone」现有 Note Type
1. 选 **「Clone: 9Qs」** ← 用现有的 9Qs 当基础！
2. New name 输入：**`English9Qs`**
3. 点 **OK**
4. 这会复制 9Qs 的所有字段 + 模板

### Step 4：改字段
现在有 9Qs 的复本叫 English9Qs，但只有 32 个 fields。我们改成 37 个：

1. 选 `English9Qs`
2. 点 **Fields...**
3. 一一新增以下字段（按这个顺序）：

| ord | name |
|-----|------|
| 0 | title |
| 1 | topic |
| 2 | difficulty |
| 3 | pronunciation |
| 4 | content |
| 5 | example |
| 6 | Context |
| 7 | Obsidian Link |
| 8 | Q1 |
| 9 | A1 |
| 10 | t1 |
| 11 | Q2 |
| 12 | A2 |
| 13 | t2 |
| 14 | Q3 |
| 15 | A3 |
| 16 | t3 |
| 17 | Q4 |
| 18 | A4 |
| 19 | t4 |
| 20 | Q5 |
| 21 | A5 |
| 22 | t5 |
| 23 | Q6 |
| 24 | A6 |
| 25 | t6 |
| 26 | Q7 |
| 27 | A7 |
| 28 | t7 |
| 29 | Q8 |
| 30 | A8 |
| 31 | t8 |
| 32 | Q9 |
| 33 | A9 |
| 34 | t9 |
| 35 | audio |
| 36 | source url |

> ⚠️ **重要**：因为我们是 Clone 9Qs 来的，所以原本有 32 个 fields：
> title, content, Context, Obsidian Link, Q1, A1, t1, ..., Q9, A9, t9, source url
>
> 我们要插入：`topic` (ord=1), `difficulty` (ord=2), `pronunciation` (ord=3), `example` (ord=5), `audio` (ord=35)
>
> **新增后顺序**：title / topic / difficulty / pronunciation / content / example / Context / Obsidian Link / Q1 / A1 / t1 ... source url / audio
>
> 但因为 Obsidian to Anki 用 **字段名** 而不是 ord 编号，所以即使顺序不同也没关系（只要字段名对就行）。

### Step 5：改 Cards（模板）
**可以保持 9 Cards 不动**（因为 Q1/A1/t1 字段名都对，模板会正确显示）

如果你想改样式：
1. 点 **Cards...**
2. 选 Front Template / Back Template
3. 改成 Tina 设计的 English9Qs 风格（CSS 在下面）

### Tina 的 English9Qs 风格 CSS（可选）：
```css
.card {
 font-family: 'Helvetica Neue', Arial, sans-serif;
 font-size: 20px;
 text-align: center;
 color: #2c3e50;
 background-color: #fafafa;
 line-height: 1.5;
}
.Q {
 padding: 12px;
 background-color: #2c7a4d;
 border-radius: 8px;
 color: #ffffff;
 font-weight: bold;
 margin-bottom: 8px;
}
.A {
 text-align: left;
 font-size: 0.95em;
 padding: 0.8em;
 background-color: #fff8e7;
 color: #2c3e50;
 border-left: 4px solid #f1c40f;
 margin: 6px 0;
}
.hint {
 background-color: #e7f3ff;
 padding: 8px 12px;
 border-radius: 6px;
 text-align: left;
 font-size: 0.9em;
 margin: 6px 0;
}
.back {
 margin-top: 0.3em;
 border: 2px solid #2c7a4d;
 border-radius: 8px;
 padding: 8px;
 background-color: white;
}
.title {
 margin-top: 0.5em;
 padding: 0.5em;
 font-weight: bold;
 font-size: 1.1em;
 color: #2c7a4d;
}
.topic-tag {
 display: inline-block;
 background-color: #3498db;
 color: white;
 padding: 2px 10px;
 border-radius: 12px;
 font-size: 0.75em;
 margin-right: 6px;
}
.diff-tag {
 display: inline-block;
 background-color: #e74c3c;
 color: white;
 padding: 2px 8px;
 border-radius: 4px;
 font-size: 0.75em;
}
.remark {
 font-size: 0.8em;
 text-align: left;
 margin: 1em;
 padding: 0.8em;
 border-top: 1px solid #ddd;
 color: #666;
}
```

### Step 6：存档
- 在 Note Types 视窗点 **Save**（每个修改都要 save）
- 关闭 Note Types 视窗

---

## ✅ 完成后验证

1. **Add** 按钮 → Type 下拉 → 应该看到 **`English9Qs`**
2. 选 English9Qs → 卡片样式正常
3. **回 Obsidian** → Note Type Table → 选 English9Qs

---

## 🆘 如果还有问题

1. 关 Anki
2. 看 log file：`C:\Users\23547\AppData\Roaming\Anki2\logs\`
3. 把最后几行贴给 Tina
