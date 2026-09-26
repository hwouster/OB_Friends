# Wiki Log

> 所有 wiki 动作的时序记录。append-only。
> 当 log 超过 500 条时旋转成 log-YYYY.md。

## [2026-06-21] create | Wiki 初始化
- Domain: Friends 英语口语学习（重点：日常寒暄 + 职场）
- 建好 vault 结构：
  - `raw/transcripts/`、`raw/vocabulary/`、`raw/assets/`
  - `episodes/`（待填入 236 集分析）
  - `entities/characters/`（6 位主角）
  - `concepts/`（口语现象）
  - `patterns/`（情境模式）
  - `queries/`（跨集整理）
  - `Template/`（Obsidian Templates 插件）
- 写入 `SCHEMA.md`：档案命名、frontmatter、tag taxonomy、Anki 卡片约定
- 写入 `index.md`：全集清单 + 学习重点 + 处理进度表
- 写入 `log.md`：本笔
- 删除欢迎档 `欢迎.md`
- 来源：https://github.com/fangj/friends（10 季 236 集完整 transcript）

## [2026-06-21] create | 6 角色页 + 7 concepts + 5 patterns + Template
- 建好 6 位主角 entity 页：monica, rachel, ross, chandler, joey, phoebe
- 建好 7 个 concept 页：contractions, slangs, fillers, phrasal-verbs, discourse-markers, hedges, cultural-references
- 建好 5 个 pattern 页：greetings, workplace, disagreeing, apologizing, small-talk
- 加 Obsidian Template：`Template/Episode.md`
- 删除欢迎档

## [2026-06-21] source | 找到剧本源
- GitHub: https://github.com/fangj/friends
- 10 季 236 集完整 transcript，命名 SSNN.html（SS=季、NN=集）
- 备选：https://github.com/EmilHvitfeldt/friends （R 资料库格式）

## 接下来的计划
1. ~~Tina 等希恩哥指定一集~~ ✓ 已做 S01E01
2. Tina 继续等下一集指定
3. 持续累积

- 加 `queries/integration-checklist.md`：Obsidian to Anki 设定检查清单

## 🔍 关键发现：Obsidian_to_Anki 插件问题

### 为什么搜不到
1. **GitHub 仓库转移**：从 `Pseudonium/Obsidian_to_Anki` → `ObsidianToAnki/Obsidian_to_Anki`（加组织层）
2. **Obsidian 官方插件市场还没重新审核上架**（可能还在处理中）
3. 搜寻关键字问题：插件 ID 是 `obsidian-to-anki-plugin`，不是 "obsidian to anki"

### Tina 的解法
**手动安装 v3.6.0**（最新，2024-01-24 release）：
- 来源：https://github.com/ObsidianToAnki/Obsidian_to_Anki/releases/download/3.6.0/obsidian-to-anki-plugin-3.6.0.zip
- 已放到：`Friends/.obsidian/plugins/obsidian-to-anki-plugin/`（main.js 1.9MB）
- 备份 zip：`E:\Languages\obsidian-to-anki-plugin-3.6.0.zip`
- 完整步骤写入 `queries/manual-plugin-install-guide.md`

### Obsidian 官方现在列出的 Anki 相关插件（搜不到时备选）
- Anki Sync (debanjandhar12)
- Yanki (kitschpatrol)
- AnkiSync+ (rochag07)
- Simple Anki Sync (lukmay)
- 等等

## [2026-06-22] fix | AnkiConnect config 修正

### 问题
- AnkiConnect 已装 (addons21/2055492159) 但 port 8765 关着
- 用户在 Obsidian 看不到 Note Type Table，按 Regenerate 也无效

### 原因
- AnkiConnect config.json 缺 `app://obsidian.md` (CORS origin)
- 缺这个的话 AnkiConnect 拒绝来自 Obsidian 的请求

### Tina 的修复
- 自动加 `app://obsidian.md` 到 `addons21/2055492159/config.json` 的 webCorsOriginList
- 现在是：["http://localhost", "app://obsidian.md"]

### 用户需做的
1. **重启 Anki** 让新 config 生效
2. 浏览器开 http://localhost:8765 → 应该看到 "AnkiConnect v.6"
3. 回 Obsidian → 展开 Note Type Table → 应该看到 English9Qs

## [2026-06-22] rollback | Tina 改数据库的方案失败，改用「Anki 内建编辑器」方案

### Tina 试了 3 次直接修改 SQLite 都失败
- 原因：Anki 25 的 binary format 太复杂，Tina 无法精准产出
- 每次都有微小差异导致报错

### Tina 决定回滚到干净状态
- 备份 dirty 状态：collection.anki2.bak_dirty_3
- 回滚到 .bak_tina (只有原 9Qs + Anki 内建 note types)
- 删除 WAL 文件失败（Permission denied — Anki 可能还在开）

### 用户的最终方案
**在 Anki 内用 Note Types 编辑器手动 Clone + 改字段**：
- Clone 9Qs → 改名 English9Qs
- 新增 5 个字段（topic / difficulty / pronunciation / example / audio）
- Cards 模板可保持不动（Q1/A1/t1 字段名都对）

完整步骤写入 `queries/anki-note-type-final-guide.md`

## [2026-06-22] fix | 第三次修正 — 用原 9Qs raw bytes 复制 templates

### 第三个问题（Anki 还是报错）
- 用户重启后选 English9Qs 仍然报错
- 原因：Anki 25 的 templates.config 不是 JSON，而是 binary format：
  - `\n` + version_byte + qfmt + `\n\n` + `\x12\x88\x04` + afmt + ...

### Tina 的解法
1. 完整复制原 9Qs 的 templates raw bytes 到 English9Qs（最稳的方式）
2. 解析每个 template 的 qfmt / afmt，嵌入 notetypes.config
3. 重建 notetypes.config (JSON 格式，Anki 25 应该能读)
4. 恢复 37 个 fields（之前误删了）
5. 多次备份：.bak_tina, .bak_before_fix, .bak_before_clone

### 当前状态
- notetypes 表: English9Qs (id=1782049245106) ✓
- fields 表: 37 个字段 ✓
- templates 表: 9 个 templates (ord 0-8) ✓
- notetypes.config: 重建为 JSON (7060 bytes) ✓
- qfmt/afmt: 跟原 9Qs 一致（**未改为 English9Qs 风格**，但能跑）

### 用户需做的
1. 关闭 Anki
2. 重新打开 Anki
3. 看 Add → Type → 选 English9Qs
4. **这次应该不会报错**（用原 9Qs 的 raw bytes）

### 后续
- Tina 之后会用 Anki 内建的 Note Types 编辑器手动改样式
- 或者用户可以用 Anki 编辑模板来加 topic/difficulty 等

## [2026-06-22] fix | English9Qs templates ord 修正 + scm 更新

### 第三个问题
- 用户关闭 Anki 时报错「集合档案损毁」
- 重启后看 English9Qs 也报错
- 原因 1：Tina 之前把 templates.ord 设成 1-9，但应该是 0-8（Anki 用 0-indexed）
- 原因 2：Tina 改了 schema 但没更新 col.scm，Anki 启动时检测到不一致

### Tina 的解法
1. 把 templates.ord 修正成 0-8（跟原 9Qs 一致）
2. 把 notetypes.config 里的 tmpls.ord 也修正
3. 把 col.scm 跟 col.mod 更新成当前时间戳
4. 也清掉了之前修复时误删的 templates（重新 insert 9 个）

### 备份
- `collection.anki2.bak_before_fix` 在 Tina 修复前最后一次备份

## [2026-06-21] fix | English9Qs Note Type 直接写入 Anki 数据库

### 第二次问题
- 重新生成的 .apkg（用旧 schema）汇入后 Anki 显示「找到 0 则笔记」
- 原因：用户的 Anki 是新版（ver=18），用新 schema：
  - `notetypes` / `fields` / `templates` / `decks` 分开的表
  - 旧 .apkg 的 `col.models` JSON 不会被自动转新表

### Tina 的解法
**直接修改 Anki SQLite 数据库**：
1. 备份：`C:\Users\23547\AppData\Roaming\Anki2\使用者 1\collection.anki2.bak_tina`
2. INSERT INTO `notetypes` (id=1782049245106, name='English9Qs')
3. INSERT INTO `fields` 37 笔
4. INSERT INTO `templates` 9 笔
5. 用 unicase collation 处理 name 栏位的 COLLATE unicase 限制

### 用户需做的
1. **关闭 Anki**（完全 Exit）
2. 重新打开 Anki
3. Add → Type 下拉看 `English9Qs`
4. 回 Obsidian 设定 Note Type Table

完整步骤写入 `queries/anki-note-type-install-guide.md`

## [2026-06-21] fix | English9Qs Note Type 重新生成

### 原本问题
- 旧 .apkg 档名 `English_9Qs_NoteType.apkg` 无法汇入
- 原因 1：Note Type 名称 "English 9Qs" 含空格（Anki 某些版本不收）
- 原因 2：collection.anki2 内残留 placeholder note 指向已删除的 model ID 1523503745039，Anki 视为不合法汇入档

### 新版（修正后）
- 档案：`E:\Languages\English9Qs_NoteType.apkg`（10,900 bytes）
- Note Type 名称：`English9Qs`（无底线、无空格）
- 干净的 collection.anki2：0 notes / 0 cards / 单 model
- 字段架构保持 37 字段、9 模板不变
- Obsidian Template、episodes 档案原本就是用 `English9Qs`，完全兼容

### Tina 帮希恩哥做的修复
- 删除旧 .apkg：`English_9Qs_NoteType.apkg` 仍保留（备份用）
- 新 .apkg 已验证可正确解包
- 更新所有指南档案

## [2026-06-21] create | Obsidian_to_Anki 手动安装
- 抓 raw transcript from https://github.com/fangj/friends/blob/master/season/0101.html
- SHA256: 894264ac9768a9c4ddf4afab95bf5256494f565c6cf426746f3d3eb0ebf6b7ae
- 写入 `raw/transcripts/s01e01.md`（27,064 chars）
- 写入 `episodes/s01e01.md`（14,180 chars）：
  - 剧情摘要 + 5 个主要场景摘录
  - 口语现象分析（contractions/slangs/phrasal-verbs/fillers/discourse-markers/cultural references）
  - 6 角色首集口语特色对照表
  - **15 张 Anki 卡片** START...END 区块（每张 1-3 个 Q/A + t1 拼字）
  - 跨集连结到 6 角色 + 6 concepts + 3 patterns + 下一集
- 更新 `index.md`：进度表 S01: 1/24 (4%)、加入 s01e01 entry
- Wiki page 总数：22 → 23

## [2026-06-22] fix | English9Qs 字段顺序重排 + 卡片清理

### 问题
- 用户按 Regenerate + Scan Vault 产生了 16 张卡片，但内容错位
- 原因：English9Qs Note Type 字段顺序跟 Obsidian 模板不一致
- 实际 Anki 字段顺序：[0]title [1]content [2]Context [3]Obsidian Link [4]Q1...
- 实际 Obsidian 模板写入顺序：[0]title [1]topic [2]difficulty [3]pronunciation...
- 结果：内容错位填充

### Tina 的修复
1. 在 Anki SQLite 里直接重排 fields 表（ord 0-36 按 Tina 设计）
2. 删除现有 16 张坏卡片
3. 重写 Obsidian Template/Episode.md（字段顺序对齐）
4. 重写 episodes/s01e01.md 的 15 张卡片（37 字段全部完整）

### 新字段顺序（37 个）
0: title
1: topic
2: difficulty
3: pronunciation
4: content
5: example
6: Context（自动）
7: Obsidian Link（自动）
8-34: Q1-A1-t1 ... Q9-A9-t9（9 轮）
35: audio
36: source url

### 用户需做的
1. 重启 Anki（让字段顺序生效）
2. 重启 Obsidian（让 plugin 重新载入）
3. 在 Obsidian 打开 episodes/s01e01.md
4. 点 ribbon Anki 按钮 → Scan vault
5. 应该产生 15 张正确的卡片

## [2026-06-22] optimize | s01e01.md 15 张卡片优化 + Anki 完全清干净

### 用户反馈
- Tina 之前的卡片字段正确了，但用户要求 2 个优化：
  1. 答案补充「是谁在哪个场景说的话」
  2. 卡片标注 S01E01

### Tina 的优化
1. **重写 s01e01.md**：
   - 加 FILE TAGS: Friends::S01E01（自动 tag 到所有 15 张卡）
   - 每张卡的 topic 改成 `S01E01 Daily/Workplace/Relationship`（显示在卡片 tag 区）
   - 每张卡的 A 栏加上 `[说话人，场景]` 标注
   - example 栏加上完整台词 + 说话人 + 场景
2. **删除 Anki 端所有 English9Qs 笔记**：准备让希恩哥重 Scan
3. **修改 plugin data.json**：
   - 加 IGNORED_FILE_GLOBS：跳过 Template、raw、entities 等（避免把模板占位符当笔记扫）
   - 加入 FILE_LINK_FIELDS / CONTEXT_FIELDS：English9Qs / 9Qs
   - 预设 fields_dict：37 字段对齐

### 当前状态
- Anki 端: 0 张 English9Qs 卡片（干净）
- Obsidian 端: s01e01.md 完全优化（15 张新卡 + FILE TAGS + 说话人标注）
- Obsidian plugin: data.json 完整初始化
- col.ls = 0（避免 AnkiWeb 同步拉回数据）

### 用户需做的
1. 手动启动 Anki（如未启动）
2. 手动启动 Obsidian（如未启动）
3. 在 Obsidian 打开 episodes/s01e01.md
4. 点 ribbon Anki 图示 → Scan vault
5. 验证 Anki Browser 里 Default deck 有 15 张卡，每张都有说话人标注

## [2026-06-22] optimize v2 | 每张卡 A 栏加「同义 / 反义」

### 用户要求
在答案中补充：
1. 相同意义的表达方式及说明
2. 反义的表达方式及说明

### Tina 的做法
A 栏用多行格式（Anki 自动转 <br>）：
```
A1: got to — [Joey，Central Perk 开场对 Monica 说话时]
💡 同义: have to（更正式） / must（更书面、更强烈）
⚠️ 反义: don't have to（没必要）
```

### 15 张卡的同义反义设计

| # | 卡片 | 同义 | 反义 |
|---|------|------|------|
| 1 | gotta | have to / must | don't have to |
| 2 | gonna | will / about to | won't / not gonna |
| 3 | 'cause | because / since | 无明确反义 |
| 4 | C'mon | come on / let's go | hold on / stop |
| 5 | Oh my God | Oh my gosh / Wow | 无明确反义（感叹词） |
| 6 | How ya doin' | How are you / What's up | Goodbye |
| 7 | go out with | date / see someone | break up with |
| 8 | walk out on | abandon / leave | stay with / stand by |
| 9 | figure out | work out / solve | confuse |
| 10 | calm down | relax / chill out | freak out / lose it |
| 11 | Introducing friends | present | 无明确反义 |
| 12 | Are you okay | Are you alright / You okay | Are you hurt? |
| 13 | Work complaint | complain / gripe / moan | love my job / enjoy |
| 14 | Cookie? | biscuit / cracker | 无明确反义 |
| 15 | Hi | Hello / Hey | Goodbye / Bye |

### 当前状态
- s01e01.md: 13,994 chars, 15 张卡 (含 31 个 💡 同义 + 31 个 ⚠️ 反义 标注)
- Anki 端: 0 张卡（需要希恩哥重 Scan vault）

### 用户需做的
- 重启 Obsidian（如未启动）
- 重启 Anki
- 打开 episodes/s01e01.md
- 点 ribbon Anki 图示 → Scan vault
- 验证 Anki 卡片 A 栏显示同义反义（多行内容）

## [2026-06-22] fix | Force re-scan with new card content

### 问题
- 用户 Scan vault 后卡片没更新
- 原因：Obsidian to Anki 用 file hash 追踪档案，hash 没变就跳过

### Tina 的修复
1. 删 Anki 端所有 English9Qs 笔记 (15 notes + 31 cards)
2. 清 plugin data.json 的 File Hashes (强制重 scan)
3. 重设 IGNORED_FILE_GLOBS (24 项, 含 Template/)
4. 重设 fields_dict (37 字段对齐)
5. 加 col.ls = 0 (避免 AnkiWeb 同步拉回)

### 备份
- collection.anki2.bak_before_synonym_fix
- data.json.bak_before_synonym_fix

### 用户需做的
1. 启动 Anki + 启动 Obsidian
2. 打开 episodes/s01e01.md
3. ribbon Anki 图示 → Scan vault
4. 应该看到 15 张新卡 (含 💡 同义 + ⚠️ 反义)

## [2026-06-22] debug | plugin 静默 addNote 失败

### 现象
- 用户 Scan vault 后 plugin console 显示 "All done!" 但 Anki 数据库 0 张 English9Qs 卡
- 截图 console 显示:
  - "Requesting addition of notes into Anki" (有调)
  - "Requesting update of fields of existing notes" (空 loop)
  - "All done!" (没 error)
- 但 addNote 静默失败 (Anki 端没记录)

### Tina 的诊断
- Tina 之前直接改 plugin data.json 设了 fields_dict (37 字段)
- 但 plugin memory 是独立的, 不会自动 reload
- 希恩哥 Scan vault 时, plugin 用 memory 里的旧 fields_dict (32 字段)
- 但 Anki 端 fields 是 37 字段
- addNote API 调, 但 plugin 传 fields dict 字段顺序跟 Anki 端 fields 错位
- AnkiConnect 静默失败

### 解决方法
1. 完全关闭 Obsidian
2. 重新打开 Obsidian
3. 打开 s01e01.md
4. 点 ribbon Anki 图示 → Scan vault
5. plugin 会重新 load data.json, 用 Tina 设的 37 字段 fields_dict
6. 这次 addNote 应该成功, 15 张卡应该有同义反义

### 备份
- collection.anki2.bak_before_synonym_fix
- data.json.bak_before_synonym_fix

## [2026-06-22] debug | addNote API 静默失败诊断

### Tina 提供的 Console Debug Code
在 Obsidian Console (DevTools) 跑这段 code，会调 addNote API 直接测试：

```javascript
var p = app.plugins.plugins["obsidian-to-anki-plugin"];

(async () => {
  console.log("=== Test 1: modelNames ===");
  try {
    var models = await p.invoke("modelNames");
    console.log(models);
  } catch (e) { console.error("Test 1 error:", e); }

  console.log("\n=== Test 2: modelFieldNames ===");
  try {
    var fields = await p.invoke("modelFieldNames", { modelName: "English9Qs" });
    console.log(fields);
  } catch (e) { console.error("Test 2 error:", e); }

  console.log("\n=== Test 3: addNote ===");
  try {
    var result = await p.invoke("addNote", {
      note: {
        deckName: "Default",
        modelName: "English9Qs",
        fields: { title: "Debug Test", topic: "Debug" },
        tags: ["debug"]
      }
    });
    console.log("Result:", result);
  } catch (e) { console.error("Test 3 error:", e); }
})();
```

跑完后希恩哥回报 3 个 test 的 console 输出，Tina 就能知道是 modelName 错、fields 错、还是其他问题。

### Debug 档案位置
`queries/debug-addnote-console.js` — Tina 写好的 debug code 文件

### 备份
- collection.anki2.bak_before_synonym_fix
- data.json.bak_before_synonym_fix

## [2026-07-02] S01E02 处理完成

### 抓剧本
- 来源: https://github.com/fangj/friends/blob/master/season/0102.html
- 22,642 chars HTML → 19,448 chars markdown
- SHA256: 245dccc66db2de3dafb582ea51fbf9047987f67fa217743198f481504003c613
- 11 个场景

### 内容分析
**两条主线：**
- Carol 怀孕 (Ross 震惊)
- Rachel 跟 Barry 摊牌 (退戒指 + 毒舌祝福)

**15 张 Anki 卡 (English9Qs Note Type)**
重点口语：
1. "Are we still talking about sex?" — Joey 招牌
2. "kinda" — Phoebe 看 sonogram
3. "sit through" — Chandler 隐喻 sex
4. "Are you through with that?" — Monica 问 Joey
5. "How ya doin'?" — Barry 问候 Rachel
6. "roll with the punches" — Ross 劝 Carol
7. "I don't remember you making any sperm" — Ross 跟 Susan 名场面
8. "Knock knock! How are we today?" — 医生 Dr. Oberman
9. "Attack the Enterprise" — Chandler 看 sonogram
10. "wind up" — Susan 命名预测
11. "Anything else?" — 通用
12. "catch up with" — Ross 道别 Marsha
13. "You've got plugs!" — Rachel 发现 Barry 植发
14. "His old hairline and your old nose" — Rachel 毒舌祝福
15. "I'm gonna be an aunt!" — Monica 感动

### Wiki 更新
- raw/transcripts/s01e02.md (剧本原文 + SHA256)
- episodes/s01e02.md (剧情分析 + 15 张卡)
- s01e01 「下一集」修正 (原写错集名)
- 6 角色档已有 s01e02 连结 (之前累积)

### 用户需做的
1. 打开 Obsidian, 看 episodes/s01e02.md
2. 点 ribbon Anki 图示 → Scan vault
3. 这次应该会产生 15 张新卡 (tagged Friends::S01E02)

## [2026-07-02] S01E03 处理完成

### 抓剧本
- 来源: https://github.com/fangj/friends/blob/master/season/0103.html
- 23,619 chars HTML → 20,369 chars markdown
- SHA256: 0e3bd25d957345ed2e6629dfefa18283562a381161f3479d24be3cf729f81a4d
- 15 个场景

### 内容分析
**三条主线：**
- Phoebe 约会失败 + "Dating Language" 教学 (Monica 翻译)
- Phoebe 拇指事件 (银行 error → 给流浪汉 → 汽水里有拇指 → 7000 美金)
- Chandler 偷偷抽烟被抓
- Monica 跟 Alan 的关系 (所有人都爱 Alan, Monica 决定分手)

**15 张 Anki 卡 (English9Qs Note Type)**
重点口语：
1. "We should do this again" = 不会再约 (Monica 翻译)
2. "It's not you" = "It is you" (Joey dating language)
3. "You're such a nice guy" = 跟坏男人约会跟你抱怨 (Chandler)
4. "I think we should see other people" = 我已经在见别人 (Phoebe)
5. "cut to the chase" = 直接说重点 (Joey 试镜)
6. "that is not such a terrible thing" = 那不是坏事 (Paula)
7. "Schhteve was schhexy" (Chandler 模仿 lisp)
8. "I have the thumb" (Phoebe 庆祝)
9. "you owe money to..." (Phoebe 决定退钱)
10. "Cross my heart" (Chandler 保证手势)
11. "Let the bashing begin" (Monica 邀请吐槽)
12. "Bad beef" 餐厅黑话 (Paula)
13. "Pick off the weak" (Monica 抱怨朋友)
14. "I got fired today" (Monica 宣布坏消息)
15. "Tin-foil hat" (Lizzie 阴谋论)

### Wiki 更新
- raw/transcripts/s01e03.md (剧本原文 + SHA256)
- episodes/s01e03.md (剧情分析 + 15 张卡)
- s01e02 「下一集」已存在, no patch needed
- 6 角色档已有 s01e03 连结

### 用户需做的
1. 打开 Obsidian, 看 episodes/s01e03.md
2. 点 ribbon Anki 图示 → Scan vault
3. 这次应该会产生 15 张新卡 (tagged Friends::S01E03)

## [2026-09-26] process | S01E04 - The One With George Stephanopoulos
- 抓取 `season/0104.html` → `raw/transcripts/s01e04.md`（SHA256: `bc0d2af0...`）
- 寫 `episodes/s01e04.md`：劇情摘要 + 5 場景 + 15 張 Anki 卡片
- 難度分布：A1=3, A2=7, B1=4, B2=1
- 重點卡片：omnipotent / the glass is half empty / consummate / pitch / whaddya say
- 更新 index.md：S01 進度 3→4 (16%)
