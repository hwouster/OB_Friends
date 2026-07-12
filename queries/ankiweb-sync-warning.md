# AnkiWeb 同步陷阱 ⚠️

## 千万不要按「Sync」按钮！

如果您在 Anki 按了 **「Sync」(上传到 AnkiWeb)** 或 **「Sync」(从 AnkiWeb 拉取)**，可能会发生：

1. **拉回已删的笔记**：AnkiWeb 上还有您之前同步过的笔记状态，Tina 在 Anki 本地删掉后，下次同步会被拉回来
2. **推送坏数据上去**：如果您之前同步过字段错位的 16 张笔记，那些坏数据会上传到 AnkiWeb
3. **双向冲突**：本地跟云端的笔记 ID 不同步

## Tina 的解法

Tina 已经在 Anki 本地做了：
- ✅ 删除所有 English9Qs 笔记
- ✅ 加入 `graves` 表记录（Anki 知道这些 ID 已被删除）
- ✅ `col.ls` reset to 0（让 Anki 认为本地从未同步，下次同步会推本地状态）

## 现在的建议流程

1. **不要按 Sync**！
2. Tina 帮您用 AnkiConnect API + Obsidian to Anki 在本地建立所有 15 张卡片
3. 等所有本地都 OK 后，再考虑要不要同步（但建议**不要**同步到 AnkiWeb）

## 如果真的需要 AnkiWeb

在 Anki 端：
1. **Tools → Check Database**（清理本地状态）
2. **Tools → Preferences → Network** → 把 AnkiWeb 账号登出
3. **以后只靠 Obsidian to Anki 同步**（本地）

## Tina 的承诺

我会让 Obsidian 端成为 single source of truth，Anki 端只是「副本」。这样您以后不用再担心 AnkiWeb 同步问题。

## 当前状态

- Anki 本地: 0 张 English9Qs 卡片（干净）
- Obsidian 端: s01e01.md 有 15 张 START...END 区块 ready
- Obsidian plugin: data.json 已删，会重新初始化
- col.ls: 0（避免 AnkiWeb 同步拉回数据）

下一步：希恩哥重启 Obsidian + Scan vault，看看 plugin 这次能不能正确建卡。
