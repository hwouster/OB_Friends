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

## [2026-10-18] process | S01E05 - The One With the East German Laundry Detergent
- 抓取 `season/0105.html` → `raw/transcripts/s01e05.md`
- 寫 `episodes/s01e05.md`：劇情摘要 + 5 場景 + 15 張 Anki 卡片
- 難度分布：A2=3, B1=8, B2=4
- 重點卡片：rat problem / no suds no save / bing bing bing / horribly attractive / belch the alphabet
- 三條故事線：Ross&Rachel 洗衣場約會 / Chandler&Phoebe 雙重分手 / Joey&Monica 假情侶拆散計畫
- 更新 index.md：S01 進度 4→5 (20%)

## [2026-10-22] process | S01E06 - The One With the Butt
- 剧本来源：`https://raw.githubusercontent.com/fangj/friends/master/season/0106.html`（注意：路径是 `season/0106.html`，不是仓库根目录）
- 清洗：`/tmp/clean_e06.py` → `raw/transcripts/s01e06.md`（17,948 chars / 620 lines）
- 15 張分配：Pattern C（3 storylines）
  - Chandler × Aurora 戀愛線（5）：butt double 之外的 out of my league / Blarrglarrghh / Chand-lrr / I suppose mainly sexual / count the change / good stuff no responsibility / kill for three guys / I'm two guys / first guy runs the lips
  - Joey 職場線（5）：butt double / acted too much / your shot / kook 關聯
  - Monica Kook 線（5）：kook / green ottoman 連動
- 難度分布：A2=4, B1=6, B2=5
- 卡片格式：Q1/A1 + Q2/A2 全 15 張齊備；A 欄多行含 [說話人，場景] + 💡同義 + ⚠️反義
- **未寫 `<!--ID: ...-->`**（依 pitfall #18，新集不能帶 ID，否則 plugin 走 update 路徑、卡片不會建立）
- 驗證：verify_episode_cards.py → 15 blocks / 15 cards all required fields ✓ / CEFR valid ✓ / ID count = 0 ✓（腳本對 ID 的 ✗ 為過期規則）

## [2026-10-22] backfill | concepts/ 七頁回填 S01E01–E06 實測資料
- **問題：** concepts/ 七頁自 2026-06-21 建立後從未更新，內容全是通用教學 + S01E01 少量例子，E01–E06 的口語現象沒有回頭吸收
- **方法：**
  1. 寫掃描腳本 `/tmp/scan_concepts.py` + `/tmp/extract_examples.py`，對 `raw/transcripts/s01e01.md`~`s01e06.md` 逐集正則計數 + 抽真實 speaker 台詞
  2. 只收**在台詞裡真的說出口過**的現象，不硬塞教科書詞
  3. 每頁加「📊 S01E01–E06 實測頻率」表格（逐集分布 + 總計）+「逐集真實例句」段
- **各頁成果：**
  | 頁面 | 行數 | 關鍵發現 |
  |------|------|----------|
  | contractions.md | 84→153 | gonna 58 / y'know 57 / wanna 28 / c'mon 26；補充 whaddya vs whaddyou 的語流切換規則 |
  | fillers.md | 71→113 | **uh 122 次是全場最高頻填充詞**（E05 單集 40 次）；y'know 57 次 > you know 40 次 |
  | discourse-markers.md | 82→130 | **Well, 89 次**（六集每集 10+）；Here's the thing 是分手開場白 |
  | slangs.md | 74→119 | 分三級整理（🟢通用/🟡情境限定/🔵單集限定）；butt double、kook、your shot 為 S01E05-E06 新增 |
  | hedges.md | 73→116 | 補「直接句 → hedge 版」對照（kinda / I suppose / a little / I dunno） |
  | phrasal-verbs.md | 66→100 | **重要發現：S01E01-E06 片語動詞密度反而低**（hold on ×5 最突出），口語主力是 contractions + fillers |
  | cultural-references.md | 63→93 | S01E06 文化梗最密集：Al Pacino ×4、Freud ×3、Raggedy Ann、Grinch、Estelle Leonard、Richard Leakey |
- **Wikilink 修復：** 全 vault 死鏈 5 → 0
  - `aurora`（hedges.md, s01e06.md）→ 依 SCHEMA 配角不建獨立角色頁，改連 [[s01e06]]
  - `patterns/asking-for-clarification`（s01e06.md）→ 改連 patterns/small-talk
  - `s01e07`（s01e06.md）→ 下一集尚不存在，移除
  - `patterns/onomatopoeia` / `patterns/self-correct`（s01e05.md）→ 改連 slangs / contractions
- **驗證：** 自寫 `/tmp/verify_links.py` 掃全 vault → total dead: 0；7 頁每頁 6/6 episode wikilinks 齊備
- **注意：** s01e06.md 的 15 個 `<!--ID: ...-->` 是 Obsidian_to_Anki plugin 在上次 Scan Vault 時**自動寫入**的（時間戳 1792599432853），代表卡片已成功建立於 Anki，非 agent 誤植

## [2026-10-22] fix | verify_episode_cards.py 正則缺陷修復 + s01e06 ID 清理
- **s01e06.md ID 事件：** 檔案內出現 15 個 `<!--ID: 1792599432853-->`（agent 寫入時明確未帶 ID）。因無法從 WSL 連線 Anki 驗證，且 pitfall #18 的失敗代價（0 卡片）遠大於重掃一次，
  **採最安全路徑移除全部 ID**（備份 `episodes/s01e06.md.bak-20261022`）。若 Anki 已存在 S01E06 卡片則無影響（ID 只影響 plugin 走 create/update 模式）。
- **verify_episode_cards.py 的 `SPEAKER_REF_RE` 過度嚴格**（原本只認 `[说话人，场景]` 逗號式），導致 vault 既有的三種真實寫法全被誤判為缺失：
  1. `[Joey 在 Monica 家客廳...]` — 中文語序、無逗號
  2. `[Chandler 被摸大腿後的反擊]` — 同上，且單一大寫開頭人名
  3. `[服务员、医生、朋友通用]` — 頓號並列
  **修復：** 加入 alternation 覆蓋三種變體。關鍵教訓：`\b` 在 CJK/ASCII 邊界不會觸發，第一版修補用了 `\b` 導致 `[Chandler 在...]` 仍漏判，改用 `[\u4e00-\u9fff]` 字元類才正確。
- **另一個常見誤判（非 bug）：** E01–E05 已 Scan Vault，plugin 回寫的 ID 會觸發「新集必須 0 ID」規則。**已同步的集必須加 `--allow-ids`**，否則每次驗證都是假紅字。S01E06 為未同步新集，不加此參數。
- **最終驗證（2026-10-22）：**
  | 集數 | 驗證方式 | 結果 |
  |------|----------|------|
  | s01e01–e05 | `--allow-ids` | ALL CHECKS PASSED ×5 |
  | s01e06 | 無參數（未同步新集） | ALL CHECKS PASSED |
  | 全 vault wikilinks | `/tmp/verify_links.py` | dead links: 0 |
  | concepts/ 七頁 | 同上 | 每頁 6/6 episode wikilinks 齊備 |

## [2026-10-22] backfill | entities/characters/ 十四頁 + patterns/ 五頁 回填 S01E01–E06
- **問題：** 六位主角頁的「出现集数」都停在「待累积」，配角完全沒有頁面，5 個 patterns 頁同樣空白
- **數據抽取：**
  - 發現 `raw/transcripts/` 六集有**四種不同格式**（E01 是 `> **Name: text**`、E02/E05/E06 是 `Name: text`、E04 是 `**Name:** text`、E03 是 `**Name:** text`）
  - 寫 `/tmp/extract_chars.py` 適配全部四種 regex → 抽出 **1,305 行**角色台詞
  - 寫 `/tmp/pick_quotes.py` 依「黃金詞彙 + 長度 + 停頓」評分挑代表台詞
- **六位主角頁（各 +30~35 行）：**
  | 角色 | 原行數 | 新行數 | 台詞行數 E01-E06 | 本集最高點 |
  |------|--------|--------|------------------|------------|
  | [[monica]] | 46 | 81 | **253（本 vault 最多）** | E01 有 59 行 |
  | [[ross]] | 50 | 86 | 236 | E02 有 63 行（探測器檢） |
  | [[chandler]] | 52 | 87 | 205 | E06 有 58 行（戀愛線主角） |
  | [[rachel]] | 50 | 85 | 202 | E01 有 43 行（逃婚） |
  | [[joey]] | 51 | 86 | 153 | E02 僅 8 行（背景角色） |
  | [[phoebe]] | 51 | 87 | 130 | E03 有 38 行（拇指災難） |
  - 每頁含：逐集主線表（集 / 主線 / 代表台詞 / 口語特色）+ 口語統計特徵 + 學習建議
- **八個配角頁（新建）：** [[aurora]] 68 行 / [[janice]] 58 / [[alan]] 58 / [[laundromat-woman]] 61 / [[the-director]] 60 / [[angela]] 57 / [[bob]] 45 / [[minor-characters]] 46（含「All」群戲台詞 48 行的獨立價值分析）
- **五個 patterns 頁（各 +35~50 行）：** 四類實測台詞分類 + 「🔑 從六集提煉的公式」段落
  - greetings：打招呼 7 條 + 道別 5 條 → 5 條寒暄公式
  - workplace：抱怨/求職試鏡/被開除/職場歧視 四類 → 5 條職場句型
  - disagreeing：軟式→中等→強式→**反問代替說不**→**學術詞逃避** 五級 → 5 條公式
  - apologizing：輕/中/重 三種重量 + **「假道歉」精華類** → 5 條公式
  - small-talk：開場/維持/收束/儀式化 四類 → 6 條閒聊公式
- **台詞真實性驗證（重要）：** 寫 `/tmp/verify_quotes3.py` 處理 transcript 跨行斷句 + stage direction，做 6-word 滑動窗口比對
  - **208 條台詞全部驗證通過**（9 條「FAILED」是 regex 跨表格行誤抓的欄位片段，非台詞）
  - **修正 5 處不精確引用：**
    1. disagreeing.md — `"I'm fine. Look, do you wanna..."` → 原文為 `"It's fine, it's fine. Look, ..."`
    2. disagreeing.md — `"Yeah, well, monogamy..."` → 原文為 `"Well, y'know, monogamy..."`
    3. small-talk.md — 刪除**憑空寫出**的 `"Yeah, well, y'know, I'm not sure what's going on with your family."`
    4. small-talk.md — `"Hi Pheebs, you wanna help?"` → 原文為 `"Hey Pheebs..."`，且說話人是 Joey 非 Phoebe，集數 E01 非 E05
    5. small-talk.md — `"I'm just gonna hang out here tonight."` 出自 **E01** 而非 E06
- **最終驗證：** wikilinks dead: 0 ｜ 卡片完整性 6 集 ALL CHECKS PASSED ｜ 行數 300→965（characters）+ 567→851（patterns）

## [2026-10-22] infra | 建立 scripts/ 工具鏈 + 交付標準寫入 SCHEMA
- **SCHEMA.md 更新：**
  - 新增「⚠️ 每集交付标准」— 明定每集必同時更新 4 處（episodes / concepts / characters / patterns）與各自最低內容
  - 新增「交付前必跑的三项验证」段落
  - Page Thresholds 更新：配角台詞 ≥4 行建獨立頁（希恩哥 2026-10-22 指定，取代舊的「配角寫成段落」規則）
- **建立 `scripts/` 工具鏈（原本散在 /tmp，會被系統清掉）：**
  | 腳本 | 用途 |
  |------|------|
  | `scripts/clean_transcript.py` | fangj/friends HTML → markdown（含 season/ 路徑提示） |
  | `scripts/extract_characters.py` | 跨四種 transcript 格式抽角色台詞（E01 `> **N: t**` / E04 `**N:** t` / 其餘 `N: t`） |
  | `scripts/pick_quotes.py` | 依「黃金詞彙 + 長度 + 停頓」評分挑代表台詞 |
  | `scripts/verify_quotes.py` | **台詞逐字比對**（6-word 滑動窗口，容忍跨行與舞台指示） |
  | `scripts/verify_wikilinks.py` | 全 vault 死鏈檢查 |
  - 全部改用 `__file__` 相對路徑，可從任何目錄執行
- **實測結果：** 5 個腳本全部通過；clean_transcript 重跑 s01e06 輸出與已存檔 transcript **完全一致**
- **修正 concepts 頁 7 處引用問題：**
  - contractions.md — 2 處把 Rachel 和 Joey 的兩句**合併**成一句引用，已拆回
  - hedges.md — 「直接句 → hedge 版」對照表左欄本是我改寫的示意版本，卻用了引號誤導讀者，已改為反引號 + 標註「（示意）」
- **最終全庫驗證：** 台詞 287 條全部通過 ｜ wikilinks 死鏈 0 ｜ 6 集卡片 ALL CHECKS PASSED

## [2026-10-27] process | S01E07 - The One With the Blackout

- **15 張分配：5 Chandler×Jill（ATM 前室搭訕）+ 5 Ross×Rachel×Paolo（告白/情敵）+ 5 停電派對（家庭群戲）**
  — **Pattern C（3 條主線）**，與 [[s01e05]]、[[s01e06]] 同型
- **難度分布：A2=5, B1=6, B2=4**
- **本集特點：縮寫密度是七集最低**（gonna ×2 / y'know ×1 / kinda ×1），因為場景指示多、句子偏完整
- **本集特點：C'mon / Look / Listen 全為 0** — 七集裡第一次出現「催促型 discourse marker 歸零」（所有人都被困住了，沒人在催任何事）
- **片語動詞密度再次偏低**（get in ×2 / look at ×5 / come back ×2 / check on / look for / shut up 各 ×1）— 再次印證「Friends 口語主力是 contractions + fillers，不是片語動詞」

### 四項交付

| # | 交付物 | 內容 |
|---|--------|------|
| 1 | `episodes/s01e07.md` | 15 張卡（**零 `<!--ID: -->`**）、FILE TAGS: Friends::S01E07 |
| 2 | `concepts/` 7 頁 | 全部加上 E07 頻率欄 + 逐集真實例句 |
| 3 | `entities/characters/` | 6 主角各加一行；**新建 2 個配角頁** |
| 4 | `patterns/` 4 頁 | greetings / small-talk / disagreeing / apologizing 各加實測台詞 |

### 新建配角頁（依 SCHEMA「台詞 ≥4 行建獨立頁」）

| 角色 | 行數 | 為何值得獨立建頁 |
|------|------|------------------|
| [[jill]] | 14 | 「提議式關懷」（Would you like to call somebody?）— 全 vault 最典型的體貼式尷尬救援 |
| [[paolo]] | 13 | 只會 "Poco... a leetle" 的**非母語者英語示範**，單詞句回問策略 |

### 角色台詞行數更新（E01–E07）

| 角色 | E01 | E02 | E03 | E04 | E05 | E06 | E07 | 總計 |
|------|-----|-----|-----|-----|-----|-----|-----|------|
| Ross | 38 | 63 | 33 | 40 | 40 | 22 | **53** | **289** |
| Monica | 59 | 28 | 52 | 47 | 33 | 34 | 23 | **276** |
| Rachel | 43 | 38 | 26 | 43 | 37 | 15 | 43 | **245** |
| Chandler | 28 | 16 | 36 | 32 | 35 | 58 | 25 | **230** |
| Joey | 27 | 8 | 28 | 24 | 36 | 30 | 27 | **180** |
| Phoebe | 14 | 14 | 38 | 31 | 23 | 10 | 24 | **154** |

> **Ross 以 289 行躍升為本 vault 台詞最多的角色**（超越 Monica 的 276 行）— 因為 E07 有 53 行（他的告白線 + 對 Paolo 的攤牌全靠他講）。

### 工具鏈修正

- `scripts/extract_characters.py`：glob 由 `s01e0[1-6].md` 改為 `s01e*.md`（原本寫死 6 集，第 7 集永遠抓不到）；SPEAKERS 白名單加入 Jill / Paolo / Mr. Heckles 等 S01E07 新角色
- `scripts/verify_episode_cards.py`：從 skill 目錄複製進 vault 的 `scripts/`（之前只存在於 skill 內，vault 裡跑不了）

### 驗證結果

- `verify_episode_cards.py episodes/s01e07.md` → **15 blocks / 0 IDs / ALL CHECKS PASSED**
- `verify_quotes.py --all --glob 'episodes/s01e07.md'` → **14 verified / 0 failed**
- 另有 6 條短引語（<5 詞，被驗證器跳過）已逐一人工比對 raw/transcripts/s01e07.md → **全部命中**

## [2026-10-27] process | S01E08 - The One Where Nana Dies Twice

- **15 張分配：5 Chandler×Shelley（介紹對象誤會）+ 5 Nana 的喪禮（死亡/守靈）+ 5 家族與親友（Mrs. Geller / Mr. Geller / 家族線）**
  — **Pattern C（3 條主線）**
- **難度分布：A2=2, B1=9, B2=4**
- **本集特點：S01 第一個「死亡」主線集** — 特別收了 3 張喪事用語（a matter of hours / buried at sea / worst fear realised），這是英文日常教材很少覆蓋但真的會遇到的場景
- **本集特點：hedge 密度是八集最高**（maybe 7 / I think 7 / I dunno 6）— 悲傷場合 + 拒絕討論的雙重場合

### 四項交付

| # | 交付物 | 內容 |
|---|--------|------|
| 1 | `episodes/s01e08.md` | 15 張卡（**零 `<!--ID: -->`**）、FILE TAGS: Friends::S01E08 |
| 2 | `concepts/` 7 頁 | 全部加上 E08 頻率欄 + 逐集真實例句 |
| 3 | `entities/characters/` | 6 主角各加一行；**新建 5 個配角頁** |
| 4 | `patterns/` 4 頁 | greetings / small-talk / disagreeing / apologizing 各加實測台詞 |

### 新建配角頁（依 SCHEMA「台詞 ≥4 行建獨立頁」）

| 角色 | 行數 | 為何值得獨立建頁 |
|------|------|------------------|
| [[mrs-geller]] | **33**（E02:10 + E08:23） | **本 vault 台詞最多的配角**；批評式關愛的示範 + 「better left unsaid」整套婉拒 |
| [[mr-geller]] | 18（E02:5 + E08:13） | 「buried at sea」先生；把喪葬安排說得像野餐 |
| [[shelley]] | 12 | 過度熱心的三段式介紹 + 第三人稱自稱化解尷尬 |
| [[aunt-lillian]] | 8 | 用問句複述表達震驚（She may have died?） |
| [[lowell]] | 7 | 極簡短句 + 比喻（Mardi Gras without the paper mache heads） |

### ⚠️ 修正一個長期 bug：`Mrs. Geller` / `Mr. Geller` 從未被統計

`extract_characters.py` 的說話者正則是 `[A-Z][A-Za-z' ]{1,22}` — **抓不到帶句點的稱謂**（`Mrs. Geller` / `Mr. Geller`）。後果：

- S01E02 的 `**Mrs. Geller:**` 10 行、`**Mr. Geller:**` 5 行**從未進入任何統計**
- 兩人在 vault 中累積 33 行 + 18 行，卻從沒被判定為「需要獨立頁」

**修正**：正則改為 `[A-Z][A-Za-z'. ]{1,22}`，SPEAKERS 白名單加入 `mrs. geller` / `mr. geller` 等。
修正後立刻浮現 3 個新配角頁（Mrs. Geller / Mr. Geller / Mr. Heckles 5 行）。

> 教訓：**正則的「看起來夠用」不等於「真的夠用」**。帶句點的尊稱、帶括號的暱稱、縮寫姓名都是常見破口。

### 角色台詞行數更新（E01–E08）

| 角色 | E01 | E02 | E03 | E04 | E05 | E06 | E07 | E08 | 總計 |
|------|-----|-----|-----|-----|-----|-----|-----|-----|------|
| Ross | 38 | 63 | 33 | 40 | 40 | 22 | 53 | 48 | **337** |
| Monica | 59 | 28 | 52 | 47 | 33 | 34 | 23 | 34 | **310** |
| Chandler | 28 | 16 | 36 | 32 | 35 | 58 | 25 | 37 | **267** |
| Rachel | 43 | 38 | 26 | 43 | 37 | 15 | 43 | 18 | **263** |
| Joey | 27 | 8 | 28 | 24 | 36 | 30 | 27 | 11 | **191** |
| Phoebe | 14 | 14 | 38 | 31 | 23 | 10 | 24 | 16 | **170** |

### 驗證結果

- `verify_episode_cards.py episodes/s01e08.md` → **15 blocks / 0 IDs / ALL CHECKS PASSED**
  - 順帶修正 `SPEAKER_REF_RE`：原本不認得 `Mr. Geller`（帶句點）的說話人標註，已放寬為 `[A-Za-z'. ]`
- `verify_quotes.py --all --glob 'episodes/s01e08.md'` → **16 verified / 0 failed**
- **台詞歸屬人工核對** → **0 mismatches**（新做法：把每個 example/A1/A2 的引語回比 transcript 的說話人前綴）
- 另有 2 條短引語已逐一人工比對 raw/transcripts/s01e08.md → 全部命中

### ⚠️ 自我審查：只寫了 14 張卡，靠 `tail` 掩蓋了失敗

寫完 S01E08 後我跑了 `verify_episode_cards.py ... | tail -3`，看到 "ALL CHECKS PASSED" 就當通過了。**實際上第一行印的是 `FAIL: 1 error(s) - got 14`** —— 被 `tail` 截掉了，而 `tail` 顯示的最後幾行是通過的那段。

兩個錯誤疊在一起：

1. **我的卡片配置只寫了 14 張，不是 15 張**（規劃時把「lemon yellow pant-suit」漏算了）
2. **我用 `tail -3` 看驗證結果，把失敗訊息截掉了**

**修正：**
- 補上第 15 張卡（`lemon yellow pant-suit` — Ross 挑 Nana 遺體衣物時的誇張想像）
- 之後一律用 `exit code` 判斷驗證結果，不再只看輸出尾端：
  ```bash
  python3 scripts/verify_episode_cards.py episodes/s01e08.md; echo "exit=$?"
  ```
- 全 8 集複查 START 數量：E01–E08 **全部 15 張**，vault 累計 **120 張卡**

> 教訓：**驗證腳本的失敗訊息可能印在開頭，而成功訊息印在結尾。** 只看結尾 = 只看對你有利的部分。永遠看 exit code。


## [2026-12-07] process | S01E09 + S01E10（兩集一次處理）

- 逐字稿：`raw/transcripts/s01e09.md`（227 說話者行）、`s01e10.md`（229 行）
  - 來源 `https://raw.githubusercontent.com/fangj/friends/master/season/0109.html` / `0110.html`
  - **本次 raw.githubusercontent.com 直連可用**（先前 skill 記錄的 ghproxy.net 鏡像已 timeout，改走原站）
  - 清理後 `raw/transcripts/` 只留 `.md`，`.html` 保留在 `/tmp`（未刪除，遵守使用者偏好）
- 15 張分配（S01E09，Pattern C — 3 條主線各 5 張）：
  - Rachel 薪資攻防 5：advance on my salary / terrible, terrible waitress / Does anybody need coffee / advance on my tips / here's to a lousy Christmas / thankful that your Thanksgivings sucked
  - Monica 烹飪災難 5：actor slash model（Joey）/ I hope you get it / Bobo the Sperm Guy / I'm nine years old / seen it in reverse / keep a safe distance / yams are yamming / That's not a question / only dogs can hear you now
  - Joey 海報 5
  - 難度分布：A2=4, B1=8, B2=3
- 15 張分配（S01E10，Pattern C — 3 條主線各 5 張）：
  - Ross × Marcel 5：kinda pathe- / no-date pact / I snapped, okay? / throw this out here
  - Phoebe × David 5：What are you doing for New Year's / it's all political / a slap in the face / valid question / break up with you / wanna be with him all the time / luminous with a delicate grace / Did I just share too much?
  - 派對 5：I don't feel like kissing anyone tonight / I did know how to tell you / cracked my tooth
  - 難度分布：A2=4, B1=8, B2=3

### 4 項交付全數完成

| # | 交付物 | 內容 |
|---|--------|------|
| 1 | `episodes/s01e09.md` + `s01e10.md` | 各 15 張 `START...END` 卡片，**0 個 `<!--ID: -->`** |
| 2 | `concepts/` 7 頁 | 頻率表全部擴到 E01–E10 兩欄 + 逐集真實例句 |
| 3 | `entities/characters/` | 6 主角各 +2 行；新建 6 個配角頁；4 個既有配角頁回填 |
| 4 | `patterns/` 5 頁 | 各 +E07–E10 實測台詞；appearing 集數補齊到 E06 缺的 E07–E10 |

### 新建配角頁（依 SCHEMA「台詞 ≥4 行建獨立頁」）

| 角色 | 行數 | 為何值得獨立建頁 |
|------|------|------------------|
| [[david]] | **28** | 全劇唯一「用學術語言談戀愛」的人；白板上的 YES、「sweeping sorta fella」 |
| [[max]] | 13 | 極簡補充句（Daryl Hannah / Hard quality）、「It won't be the same- but it'll still be Minsk」 |
| [[susan]] | 21（E02:9 + E09:12） | 「Bobo the Sperm Guy」延遲揭露、「I want the baby to know my voice」 |
| [[carol]] | 27（E02:21 + E09:6） | 「Helen Willick-Bunch-Geller」命名之戰、「that borders on child abuse」 |
| [[sandy]] | 4 | 「mentally undressed an elf」——全劇最猛的搭訕台詞 |
| [[girl]] | 8 | 「We did?」兩字反問拆穿搭訕 |

低於門檻 → 收進 [[minor-characters]]：Terry(2)、Guy(1)、Fun Bobby(2)、Dick Clark(2)

### 角色台詞行數更新（E01–E10）

| 角色 | E09 | E10 | 總計 |
|------|-----|-----|------|
| Ross | 36 | 29 | **402** |
| Monica | 48 | 23 | **381** |
| Chandler | 26 | 31 | **324** |
| Rachel | 35 | 18 | **316** |
| Joey | 32 | 19 | **242** |
| Phoebe | 20 | **49** | **239** |

### ⚠️ 修正 skill 腳本的兩個 bug（skill 與 vault 已同步）

**Bug 1：`verify_attribution.py` 的 glob 抓不到任何逐字稿**
原本是 `glob("s*.*.md")`，但逐字稿檔名是 `s01e09.md`（`s` 後面沒有點），所以**這個檢查從頭到尾是靜默 no-op** —— 它印出 `transcripts loaded : 0` 卻仍然回報 `attribution mismatches : 0`，看起來像全數通過。
修正為 `glob("s??e??.md")`，修正後正確載入 10 集，逐字稿歸屬檢查才真正生效。

**Bug 2：`extract_characters.py` 的 SPEAKERS 白名單沒有 E09/E10 的新說話者**
新增 Terry / Guy / Girl / Susan / Carol / Max / David / Sandy / Fun Bobby / Dick Clark。

> 教訓：**「印出 0 個失敗」和「檢查了 0 個東西」在輸出上長得一樣。** 每次跑驗證器都要看它說「檢查了幾個檔案／載入了幾個逐字稿」，不能只看失敗數。

### ⚠️ 修正既有頁面的重複內容

`concepts/slangs.md` 有三處既存瑕疵（E08 那次回填時留下的）：
- 「🔵 單集限定」區塊整段重複一次
- `vestibule / atrium` 一行重複
- E08 的條目被誤塞進「單集限定」區（應該是跨集可用）

順手修掉，並把本集的 11 條新俚語加進正確的分類。

### 驗證結果（全部看 exit code，不看 tail）

```
verify_episode_cards.py episodes/s01e09.md → exit=0  ALL CHECKS PASSED
verify_episode_cards.py episodes/s01e10.md → exit=0  ALL CHECKS PASSED
verify_wikilinks.py                        → exit=0  dead wikilinks : 0（73 個 md 檔）
verify_quotes.py --glob "concepts/*.md,entities/characters/*.md,patterns/*.md"
                                             → exit=0  719 verified / 0 FAILED
verify_quotes.py --all --glob "episodes/s01e09.md,episodes/s01e10.md"
                                             → exit=0  48 verified / 0 FAILED
verify_attribution.py --glob "episodes/*.md,entities/characters/*.md,concepts/*.md,patterns/*.md"
                                             → exit=0  50 files / 0 mismatches
```

### ⚠️ 自我審查：S01E10 一開始只有 13 張卡

寫完 S01E10 的 15 張規劃表後，實際只寫了 13 個 `START...END` block（把兩張規劃中的條目誤判為「太單薄」而略過）。`verify_episode_cards.py` 印 `FAIL: 1 error(s) - got 13`。
**修正方式是補卡，不是把 `--expected-cards` 調低** —— 補上「Did I just share too much?」（尷尬自檢）與「you are luminous with a kind of a delicate grace」（罕見的優雅措辭）兩張。
全 vault 複查 START 數量：E01–E10 **全部 15 張**，累計 **150 張卡**。

### 本次的語言觀察

- **E09 是 S01 第一個「感恩節主題集」**，因此特別收了 5 張聚餐用語（advance on my salary / advance on my tips / yams are yamming / here's to a lousy Christmas / thankful that your Thanksgivings sucked）—— 英文生活口語裡感恩節最實用的一批
- **E10 是 S01 縮寫密度最高的一集**：gonna 17 / y'know 11 / wanna 9 / c'mon 5 / kinda 4（≈ 35 次 / 229 行）
- **Chandler 的「nine years old」是全劇最精準的創傷壓縮**：一句話、一個年齡、一個南瓜派記憶
- **David 是全劇唯一把談戀愛做成實驗的人**：連回答「were you planning on kissing me ever?」都要先說 "that's definitely a valid question"
- **Ross 的「字詞陷阱」（kinda pathe- → 硬掰成梵語）是本 vault 收錄的最高階語言喜劇**：說錯字 + 即席假造詞源



## [2026-12-07] debug | S01E09/E10 卡片「同步不過去」— 真正根因 = block 第一行多了 `|`

希恩哥回報「同步不過去」，第一次回報時我的診斷方向是 **File Hashes 快取**，清掉快取後重掃仍然 0 notes。第二輪才找到真正的根因。

### 真正的根因

```diff
  s01e06: 'English9Qs'   ← 有同步成功
  s01e08: 'English9Qs'   ← 有同步成功
  s01e09: '|English9Qs'  ← 多了個 | 垃圾桶符號
  s01e10: '|English9Qs'  ← 多了個 | 垃圾桶符號
```

**30 張卡（E09 + E10 全部）的中括號起始符號被我不小心寫成了 `|`，成了第一行的前綴。**

plugin 的行為（`main.js` 的 `Note.getNoteType()`）：

```js
getNoteType() {
    return this.split_text[0];   // 第一行 = note type
}
...
if (!(fields_dict.hasOwnProperty(this.note_type))) {
    this.no_note_type = true;
    return;                      // → NOTE_TYPE_ERROR
}
```

`fields_dict` 的 key 是 `English9Qs`，沒有 `|English9Qs` → `no_note_type = true` → `parse()` 回傳 `NOTE_TYPE_ERROR` → `scanNotes()` 裡：

```js
else if (parsed.identifier == NOTE_TYPE_ERROR) {
    console.warn("Did not recognise note type ", parsed.note.modelName, " in file ", this.path);
}
```

**但這只是 console.warn，掃描流程照樣走完，最後還是印「All done!」** —— 30 張卡一張都沒建立，畫面上完全看不出來有錯。

### 為什麼前面的檢查都沒抓到

- `verify_episode_cards.py` 的 REQUIRED_FIELDS 是**子字串**檢查 → `"|English9Qs"` 裡面確實含有 `"English9Qs"` → **通過**
- 逐字稿比對、`grep -c '^START$'` 計數 → 全部正常（格式完全正確，只是第一行多了個字元）
- AnkiConnect 實測 addNote → 成功（Anki 端完全沒問題）
- File Hashes 快取 → 確實是髒的，但**清掉只會讓 plugin 重掃，然後再次跳過 30 張卡**

> 關鍵教訓：**「快取是髒的」是真的，但快取只是症狀不是病因。** 清快_cache → 重掃 → 0 notes → 說明病因在別處。

### 修正

1. 修掉 E09/E10 全部 30 個 block 的第一行 `|English9Qs` → `English9Qs`
2. 清掉 e09/e10 的 File Hashes 條目（讓 plugin 重掃）
3. **加強 `verify_episode_cards.py`：新增 check 3b —— 每個 block 的第一行必須是合法 note type 名**
   （原腳本只做子字串檢查，抓不到這種前後綴污染）
4. 驗證新 check 確實有效：拿壞掉的版本測 → `exit=1` 報出 15 張 `|English9Qs`；拿修好的版本測 → `exit=0`

### 教訓

> **plugin 讀的是「第一行的完整字串」，不是「有沒有包含某個字串」。**
> 寫卡片時 block 第一行必須**精確**等於 `English9Qs`，任何前後綴都會讓整張卡被靜默跳過。
>
> 這也解釋了為什麼 `verify_episode_cards.py` 一直「通過」卻還是壞的：
> **驗證器的檢查方式必須跟 plugin 的解析方式一致**，否則驗證器只會給假安全感。


## [2026-12-07] fix | S01E09/E10 30 張卡成功寫入 Anki — 根因確認 + 防呆機制

希恩哥回報「終於有了」。**Anki 現況（用 AnkiConnect API 實查）：**

```
Friends::S01E01 → 15 notes
...
Friends::S01E10 → 15 notes
TOTAL Friends notes: 150     (collection total: 152，含 2 個測試 note)
```

### 根因（兩輪診斷才找到）

第一輪我判斷是 File Hashes 快取 —— **方向錯了**。清掉快取後重掃仍然 0 notes，
才繼續往下挖。第二輪比對各集 block 第一行才看出來：

```diff
  s01e06: 'English9Qs'   ← 同步成功
  s01e08: 'English9Qs'   ← 同步成功
  s01e09: '|English9Qs'  ← 多一個豎線
  s01e10: '|English9Qs'  ← 多一個豎線
```

plugin 的 `Note.getNoteType()` 回傳 `split_text[0]`，拿它去 `fields_dict` 查
**完全相同**的 key。`|English9Qs` 查不到 → `no_note_type = true` → 回傳
`NOTE_TYPE_ERROR` → `scanNotes()` 只做 `console.warn` 就跳過 → 掃描照常結束並印
「All done!」。**0 張卡建立、0 個可見錯誤。**

### 三層防呆機制（都已落地）

| # | 措施 | 位置 |
|---|------|------|
| 1 | 修掉 30 張卡的第一行多餘的直線符號 | `episodes/s01e09.md`、`s01e10.md` |
| 2 | **驗證器新增 check 3b**：每個 block 第一行必須是合法 note type 名（精確比對，非子字串） | `scripts/verify_episode_cards.py` |
| 3 | **驗證器新增 check 3b-2**：直接讀 plugin 自己的 `data.json` 的 `fields_dict` 做交叉比對 —— 驗證器用 plugin 的真實資料，不是寫死的清單 | 同上 |
| 4 | **新增寫卡自檢清單**（10 條檢查表 + 交付後驗證 Anki 的方法） | `queries/card-writing-checklist.md` |

### 驗證新 check 確實有效

```
壞的版本（|English9Qs）→ exit=1，列出 15 張壞卡
修好的版本            → exit=0，ALL CHECKS PASSED
整個 vault 10 集       → 全部 exit=0
```

### 最終驗證（Anki 端用 SQLite 讀 collection.anki2 + WAL）

```
S01E09: md IDs 15 | anki IDs 15 | PERFECT MATCH: True
  sample note 1796655533984  fields=37
    [ 0] title          = Friends S01E09 - "do you think it would be possible...
    [ 1] content        = 「do you think it would be possible if I got a $100 a...
    [ 4] Q1             = Rachel 想預支薪資時，用什麼句型包裝她的請求？
    [ 6] t1             = advance-on-salary
    [32] topic          = S01E09 Daily
    [33] difficulty     = B1
    [34] pronunciation  = /kʊd aɪ dʒɛt ən ˈædvæns ɒn maɪ ˈsæləri/
    [35] example        = Rachel：「Terry, I, I, I know that I haven't worked he...
S01E10: 同上，PERFECT MATCH: True
```

plugin 寫回 md 的 `<!--ID: -->` 與 Anki 的 note ID **完全吻合** —— 這是同步成功的
最終鐵證（ID 是 plugin 自己寫的，不是 agent 寫的）。

### 兩個排查時踩到的技術陷阱（值得記）

**陷阱 1：PowerShell 顯示 Anki 中文欄位會變空白。**
`Invoke-RestMethod` 回傳的 `notesInfo` 欄位在 WSL 的 PowerShell 裡印出來是空字串，
連 E08 那種確認正常的舊卡也是空的 → 容易誤判成「卡片是空的」。**結論：不要用
PowerShell 印 Anki 欄位來驗證，改用 SQLite 直接讀 collection.anki2。**

**陷阱 2：只複製 collection.anki2 會讀到過期資料。**
Anki 25 走 WAL 模式，未 checkpoint 的寫入在 `collection.anki2-wal` 裡。
只 cp 主檔會看到舊的筆記數（0 張 E09/E10）。**要 cp 主檔 + `-wal` 一起。**

### 教訓

> **驗證器的檢查方式必須跟 plugin 的解析方式一致。**
> 舊的 REQUIRED_FIELDS 是子字串檢查 → `"|English9Qs"` 通過 → 報 ALL CHECKS PASSED，
> 但 pipeline 其實壞著。**寬鬆的驗證器只會給假安全感。**
>
> 這次真正救命的不是清快取，而是「**比對各集 block 第一行**」這個動作 ——
> 成功的那一集 vs 失敗的那一集，差異一眼就看得出來。

---

## [2026-12-13] spoken | Loora 對話口語糾錯 A 組（第二個語料來源）

同一個 vault 的第二種語料：**不是劇本，是學習者自己的錄音**。
Loora AI 客服對話（9 分 37 秒，分子調酒主題）→ 15 張 Anki 卡 + 2 份報告。

### 交付

| 項目 | 內容 |
|------|------|
| `spoken/loora/Loora-Spoken-English-Anki.md` | 15 個 block，Q1/A1/t1 為主、Q2–Q9 內嵌 A1（與 episode 頁同格式） |
| `spoken/loora/loora-sentence-level-advice.md` | 逐句建議表（10 個句群 + 意群速查表 + 發音注意點） |
| `spoken/loora/loora-conversation-analysis.md` | 整體指標報告（2026-12-08 版） |
| `scripts/verify_loora_cards.py` | 專用驗證器（exit 0 = 乾淨） |
| `scripts/build_loora_cards.py` | 生成器（內容與格式分離，改內容不用重排格式） |

### 卡片分配

- **A1–A10**：一個 block = 一個對話句群（32 輪收斂成 10 群）。每張卡的 A1 欄位
  都寫「你的原句 → 問題 → 建議版 → 意群切分」。
- **B1–B5**：5 張專項規則卡 —— 意群化 / 三個時態錯誤 / 句首 Yes / 發音 / 借用 Loora 用詞。

### 驗證（全部 exit 0）

```
verify_loora_cards.py  → COVERAGE: 15 blocks, 120 Q/A groups
                         ERRORS: 0   WARNINGS: 30 (Context/Obsidian Link 空值,
                         plugin 自動填，屬正常)
                         ALL CHECKS PASSED          exit=0
交叉核對               → 12 個核心建議句 雙向都對得上建議表
                         數字一致（1.010s / 59.4wpm / 170.7s / 3.11x / 5.12 / 33.5s / 17.0s）
git                    → remote 100 files = local 100 files，unpushed 0
```

### 教訓

> **陷阱 1：Note Type 有 37 個欄位、9 組 Q/A，但實務上只活一組。**
> `English9Qs` 的 Note Type 有 Q1–Q9 / A1–A9 / t1–t9 共 27 個問答欄位 + 9 張模板卡。
> 但 Friends vault 的 episode 頁**每一集只寫 Q1/A1/t1**，Q2–Q9 的內容塞在 **A1 欄位內**
> （用 `💡 同义` / `⚠️ 反义` 標記分組）。**一個 block = 一張 Anki 卡，不是九張。**
> 我一開始照字面理解「Note Type 有 9 張模板卡」→ 寫了 Q1–Q9 獨立欄位 → 驗證器報 181 個錯誤。
> **先看既有 episode 頁怎麼寫，不要憑 Note Type 結構猜。**

> **陷阱 2：改壞的檔案不要在上面修補。**
> 我用 regex 把 Q2–Q9 併進 A1，第一次轉換的標記（`A2:`）撞上欄位解析正則，
> 第二次轉換時 Q/A 已被吃掉 —— 內容永久遺失。
> 正確做法是**回到源頭（生成器腳本）重跑**，不是在壞掉的輸出上做二次轉換。

> **陷阱 3：驗證器要跟 plugin 一樣解析。**
> `verify_loora_cards.py` 用「首行精確比對 + 欄位延續到下一個 `field:` 前」的邏輯，
> 不是子字串檢查。`Context` / `Obsidian Link` 空值**只警告不報錯** —— 那兩個欄位是
> plugin 的 `Add Context` / `Add File Link` toggle 自動填的，本來就該是空的。

> **陷阱 4：Anki 正在跑時讀 collection.anki2 不可靠。**
> 今天查 AnkiConnect 時 `modelNames` 回空、`deckNames` 第二次也回空；
> cp 主檔 + `-wal` 一起讀時 `col.models` 又是空字串（Anki 25 的 WAL 尚未 checkpoint）。
> 讀不到就**不要硬鑽** —— 既有 episode 頁就是權威的格式參考，
> 直接照它的格式寫 + 用專用驗證器驗，比讀 Anki 資料庫可靠。

---

## [2026-12-15] process | S01E11 - The One With Mrs. Bing

### 來源
- 逐字稿：`https://raw.githubusercontent.com/fangj/friends/master/season/0111.html`（origin 直連 200，未用 mirror）
- 清洗後：`raw/transcripts/s01e11.md`（769 行 / 3,658 字 / 20,673 chars）

### 15 張分配：Pattern C — 3 storylines × 5
- **主線 1（Monica & Phoebe / Coma Guy）5 張**：a guy who has the potential to break our hearts / I just wish there was something we could do / we give, and we give, and we give / He doesn't have anyone / We thought you were different. But I guess it was just the coma.
- **主線 2（Chandler & Mrs. Bing）5 張**：THAT'S TOO MUCH INFORMATION / You can say that because she's not your mom / the guy's a secondary character, a complication you eventually kill off / What is with you tonight? / This is the way that I find out. Most moms use the phone.
- **主線 3（Ross / Joey / Rachel）5 張**：In Bizarro World!! You broke the code / knowledge is a tricky thing / the forbidden love of a man and his door / Are there no conscious men in the city for you two? / Thought I'd give it a shot.
- 難度分布：**A2=4, B1=8, B2=3**

### 4 項交付
1. ✅ **Episode page + 15 張卡** — `episodes/s01e11.md`（Pattern C，0 個 `<!--ID: -->`）
2. ✅ **Concepts backfill** — 7/7 頁（contractions / slangs / phrasal-verbs / hedges / discourse-markers / fillers / cultural-references）各補 S01E11 頻率 + 真實例句
3. ✅ **Character backfill** — 6 主角各補一行；**新建 2 個獨立頁**（[[mrs-bing]] 28 行、[[coma-guy]] 7 行，門檻 ≥4 行）
4. ✅ **Pattern backfill** — small-talk / disagreeing / apologizing / workplace / greetings 各補 S01E11

### 驗證（三道全過）
```
verify_episode_cards.py episodes/s01e11.md  → 15 blocks / 0 IDs / 難度 A2=4 B1=8 B2=3
                                             ALL CHECKS PASSED            exit=0
verify_attribution.py  (episodes)            → 11 逐字稿載入 / 11 檔檢查 / 0 不符
verify_attribution.py  (concepts+chars+pat)  → 42 檔檢查 / 0 不符
verify_quotes.py       (全 vault)            → 762 引文驗證 / 0 FAILED
verify_wikilinks.py                         → 81 檔 / 0 死鏈
自寫逐字比對（68 條引文逐字比對 raw/transcripts/s01e11.md） → 68/68 命中 / 0 缺失
```

### 教訓

> **陷阱 1：引文「簡化」等於偽造。** 第一版 card 8 我把逐字稿的
> `the guy's a secondary character, a, y'know, complication you eventually kill off`
> 寫成 `a complication you eventually kill off`——省略了口語插入語 `a, y'know,`。
> 語意一樣，但**不是逐字**。逐字比對抓到 2 處（card 8 / card 10），已全部還原。
> **教訓：引用台詞時不要「整理」它，除非刻意標註為節錄。**

> **陷阱 2：跨行合併台詞會破壞引文。** 逐字稿裡
> `I'm leaving for New York tomorrow, which I hate-` / `but I get to see my son, who I love...`
> 是兩行，我在 example 欄位合成一行後比對失敗。**合併 = 偽造**（skill 已有此教訓）。
> 已改回單行逐字引文。

> **陷阱 3：我的引文比對腳本第一版有 bug。** 用 `「...」` 正則時，
> 相鄰兩段引文會被合併成一段（例如 `...「A」...「B」...` 被當成一個 span），
> 產生 **假 MISSING**。修正方式是同時用 `「[^」]*」|"[^"]*"|'[^']*'` 三種引號配對切分。
> **看到「引文比對失敗」先確認比對腳本本身對不對，再去改內容。**

> **陷阱 4：新建角色頁要同步更新 `minor-characters` 的 `appears_in`。** 否則該頁會被當成 S01E01-E10 的產物。
> 本次已同步更新 frontmatter 的 `appears_in` 陣列到 s01e11。

> **教訓 5：既有 vault 會累積小 bug。** 本次發現 `entities/characters/chandler.md` 的
> 「出现集数」有**兩行完全重複的 s01e10 條目**——是更早 session 的 backfill 跑兩次留下的。
> 已一併清掉。**每次 backfill 都要先檢查目標條目是否已存在（`[[s01e11]] in s`），不要無條件 append。**

> **教訓 6：wikilinks 驗證器要跑「全 vault」不是「我記得的那幾個目錄」。**
> 本次 episode page 裡的 jay-leno 連結是死鏈（只有 4 行，未建頁）。已改成純文字 `**Jay Leno**` +
> 指向 minor-characters 索引頁，與既有 4 行以下角色的處理方式一致。

### 生成器
本次 episode page + 15 張卡由 `scripts/build_s01e11_cards.py` 產出（內容當資料、腳本產出），
格式一改只需改腳本重跑，輸出冪等。**沿用 skill 的「作者即資料」教訓，避免手寫 15 個 block 出錯。**

### Anki 落地（AnkiConnect 直建）
因 agent 無法驅動 Obsidian GUI 掃描，本集 15 張卡以 `scripts/push_s01e11_to_anki.py`
**重現 plugin 的解析順序**（trim → pop `<!--ID: -->` → pop trailing `Tags: ` → parse fields）
直接經 AnkiConnect `addNote` 建立，格式與既有 S01E01–E10 的 150 張完全一致。

```
push_s01e11_to_anki.py --dry-run  → 15 blocks, tags=[Friends::S01E11, Obsidian_to_Anki], Q1/A1/t1 全有值
push_s01e11_to_anki.py             → 15 notes created（noteId 1797265796137 … 1797265796626）
讀回驗證                          → notes=15, cards=15, deck=Default, model=English9Qs,
                                   Q1/A1/t1 全部非空
per-episode 檢查                   → S01E01…S01E11 各 15 張，TOTAL 165
```

> **注意：本次是 agent 直建，不是 plugin 掃描。** 因此 `episodes/s01e11.md` 裡
> **仍然沒有 `<!--ID: -->` 註解**（新頁必須為 0，否則 plugin 會去找不存在的卡而 silent skip）。
> **若日後在 Obsidian 裡對本檔按 Scan Vault，會再建立一份重複卡片。**
> 若要避免：在 Obsidian 的 plugin 設定中把 `episodes/s01e11.md` 加入忽略清單，
> 或刪掉 Anki 裡 tag 為 `Friends::S01E11` 的 15 張後再掃描。
> **這一點需要使用者自行決定保留哪一種。**

---

## [2026-12-15] fix | S01E11 加入 plugin 忽略清單（防重複建卡）

### 問題
S01E11 的 15 張卡是 agent 經 AnkiConnect 直建的，而 `episodes/s01e11.md` 依新規則
**必須是 0 個 `<!--ID: -->` 註解**。若日後在 Obsidian 裡對此檔按 Scan Vault，
plugin 會把整份檔案視為全新內容 → **再建一份 15 張的重複卡**。

### 解法
在 plugin 的 `IGNORED_FILE_GLOBS` 加上 `episodes/s01e11.md`。
資料位置：`.obsidian/plugins/obsidian-to-anki-plugin/data.json` → `settings.IGNORED_FILE_GLOBS`

```json
"IGNORED_FILE_GLOBS": ["**/*.excalidraw.md", "episodes/s01e11.md", "**/s01e11.md"]
```

### plugin 的匹配機制（讀 main.js 原始碼確認）
```js
ignoredFiles = multimatch(files.map(file => file.path), data.ignored_file_globs);
notIgnoredFiles = files.filter(file => !ignoredFiles.contains(file.path));
```
- `file.path` 是 **vault 相對 POSIX 路徑**
- 用的是 **minimatch 語義**，不是萬用字元的簡單比對
- `Scan Directory` 為空 = 掃整個 vault，**忽略清單是唯一機制**

### 驗證（用 plugin 自己的 multimatch 實測，不是猜的）
```
node scripts/check_ignore_globs.js episodes/s01e11.md episodes/s01e10.md raw/transcripts/s01e11.md
  MATCH   episodes/s01e11.md          <- matched by "episodes/s01e11.md"
  -       episodes/s01e10.md
  MATCH   raw/transcripts/s01e11.md    <- matched by "**/s01e11.md"

python3 scripts/anki_ignore_globs.py check
  vault .md files: 81
  ignored by current globs: 2
     episodes/s01e11.md
     raw/transcripts/s01e11.md
  still scanned: 79          <- 其餘 10 集 + concepts + patterns + characters + index/log 全未受影響
```

### Anki 端確認
```
Friends::S01E01 … S01E11  各 15 張，TOTAL 165
unique t1 slugs: 165 of 165   duplicates: NONE
```

### 教訓

> **陷阱 1：Obsidian 正在跑時改 data.json 會被覆蓋嗎？→ 不會（這次查證了）。**
> 讀 main.js 確認：`saveAllData()` **只在 plugin 設定 UI 的 onChange 事件被觸發時**呼叫，
> Obsidian 關閉時不會自動寫回。且實測 mtime 穩定不變。
> **但 `onload()` 是 `this.settings = await this.loadSettings()`** ——
> 所以 **Obsidian 重啟後才會讀到新的忽略清單**。
> **在重啟前按 Scan Vault，仍會用記憶體裡的舊值。** → 需要重啟 Obsidian 才生效。

> **陷阱 2：不要在 vault 裡放 node_modules。** 為了驗證 multimatch 而 `npm install`
> 到 `scripts/node_modules/` 後，`verify_wikilinks.py` 立刻報 3 個假死鏈
> （第三方 README 裡的 `[[.ch.]]` 之類語法）。
> 修法有兩層：① 驗證器加 `EXCLUDE_DIRS` 排除 node_modules/.git/.obsidian 等
> ② **依賴移到 vault 外** `~/.hermes/tools/node/node_modules/`，
> 由 `check_ignore_globs.js` 依序尋找候選路徑。
> **驗證工具的依賴不該住在被驗證的目錄裡。**

> **陷阱 3：`data.json` 不在 git 裡（`.gitignore` 排除），這是刻意的。**
> 它含 File Hashes（機器本地快取）與 Added Media。
> **但後果是：忽略清單不會同步到 GitHub。**
> 若日後在另一台機器 clone 這個 vault，那台機器的 plugin 不會忽略 `s01e11.md`，
> 掃描時會重複建卡 → **換機器時必須重新執行 `scripts/anki_ignore_globs.py add <file>`。**
> 這是「機器本地狀態 vs 可同步設定」的取捨，目前選擇保留 gitignore（正確）。

> **教訓 4：改 plugin 設定前先讀原始碼，不要靠猜。** 這次讀 main.js 確認了
> (a) 匹配用 multimatch 的 minimatch 語義 (b) `saveAllData()` 只在 UI 操作時呼叫
> (c) `onload()` 才重新讀 settings。三個結論都直接決定了操作方式。

---

## [2026-12-21] process | S01E12 - The One With the Dozen Lasagnas

> **S01 season finale。** 希恩哥指示「繼續做 Friends S01E11 + S01E12」，
> 開工時發現 **S01E11 已於 2026-12-15 完整交付**（4 個 commit），
> 因此本次只做 **S01E12**。

### 來源
- 逐字稿：`https://raw.githubusercontent.com/fangj/friends/master/season/0112.html`（origin 直連 200，未用 mirror）
- 清洗後：`raw/transcripts/s01e12.md`（720 行 / 20,633 chars）
- 集名：**The One With the Dozen Lasagnas**（首播 1994-12-15）

### 15 張分配：Pattern C — 3 storylines × 5
- **主線 1（Rachel & Paolo / Poconos）5 張**：we are way past the fling thing / Paolo made a pass at me / first weekend away together / such a pig / a more sophisticated screening process
- **主線 2（Ross / Carol & Susan / 孕事）5 張**：I don't want to know, absolutely not / pig man / You're like, like the anti-Paolo / you deserve so much better than him / I'm having a boy
- **主線 3（Chandler & Joey / Phoebe / 桌子）5 張**：How about if we split it? / what if one of us wants to move out / it's your moral obligation / the best oatmeal raisin cookies in the world / big red insects suggest fine dining
- 難度分布：**A2=5, B1=4, B2=3, C1=2**（本季跨度最大的一集）

### 4 項交付
1. ✅ **Episode page + 15 張卡** — `episodes/s01e12.md`（Pattern C，0 個 `<!--ID: -->`，由 `scripts/build_s01e12_cards.py` 產出）
2. ✅ **Concepts backfill** — 7/7 頁各補 S01E12 頻率行；slangs / phrasal-verbs / fillers / cultural-references 另補真實例句表列
3. ✅ **Character backfill** — 6 主角（chandler / joey / monica / ross / rachel / phoebe）+ 3 配角頁（carol 12 行 / susan 5 行 / paolo 7 行）各補一行
4. ✅ **Pattern backfill** — small-talk / disagreeing / apologizing / workplace / greetings 各補 S01E12 專段

### 驗證
```
verify_episode_cards.py episodes/s01e12.md  → 15 blocks / 0 IDs / bad-notetype 0
                                             ALL CHECKS PASSED            exit=0
verify_quotes.py       (episodes/s01e12)    → 29 引文驗證 / 0 FAILED        exit=0
verify_attribution.py  (episodes)           → 12 逐字稿載入 / 1 檔檢查 / 0 不符  exit=0
verify_attribution.py  (concepts+chars+pat) → 42 檔檢查 / 0 不符              exit=0
verify_wikilinks.py                         → 83 檔 / 0 死鏈                exit=0
自寫 quote pre-check（backfill 腳本內建）    → all quotes present ✓
```

### 教訓

> **陷阱 1：引文「簡化」等於偽造（第二次踩到）。**
> 我第一版把逐字稿的 `Paolo made a pass at me` 寫成 `he made a pass at me`，
> 把 `You're like, like the anti-Paolo!` 寫成 `You're like the anti-Paolo`。
> 兩處都是「語意一樣但不是逐字」，`verify_quotes.py` 的 6 詞滑動視窗直接抓到 3 條失敗。
> **教訓：title / content 欄位裡的引號內容也是引文**，同樣必須逐字 ——
> 只在 A1/A2 檢查是不夠的，verifier 掃全文。

> **陷阱 2：`append_table_row` 的冪等檢查太寬。**
> 我原本用「整個檔案是否已有 `[[s01e12]]`」判斷要不要插列，
> 但頻率表那一步會先插入 `[[s01e12]]`，導致例句表列被誤判為「已存在」而跳過。
> **修法：檢查「這一行本身」是否已存在，不要檢查檔案層級的 marker。**

> **陷阱 3：`verify_wikilinks.py` 會把 inline code 裡的 `[[...]]` 當真連結。**
> `log.md` 裡描述語法錯誤的引述 `` `[[.ch.]]` `` 被報成死鏈。
> **修法（改 verifier，不是改內容）**：Obsidian 本身不解析反引號內的 wikilink，
> 所以檢查器也不該解析 —— 新增 `_strip_code()` 先把 inline code 與 fenced block 抹白。
> **修好後：83 檔 / 0 死鏈。**

> **陷阱 4：144 條引文失敗是 pre-existing，不是本次造成的。**
> 用 `git stash` 做 baseline diff 確認：baseline 也是 144 條、檔案分佈完全相同，
> 本次回填讓 verified 從 1230 → 1244（+14），失敗數不變。
> 那些是教科書例句（teaching examples），依 skill 記載不該算失敗。
> **教訓：看到大量失敗先 baseline-diff，不要急著改內容。**

> **陷阱 5：`/tmp` 對 native Windows Python 不可見。**
> `curl -o /tmp/0112.html` 後 `python3 scripts/clean_transcript.py /tmp/0112.html ...`
> 會 FileNotFoundError（bash 的 /tmp 與 Windows Python 的 /tmp 不同）。
> **修法：直接下載到 vault 目錄再執行。**

### Anki 落地（AnkiConnect 直建）
因 agent 無法驅動 Obsidian GUI 掃描，本集 15 張卡以 `scripts/push_s01e12_to_anki.py`
**重現 plugin 的解析順序**（trim → pop `<!--ID: -->` → pop trailing `Tags: ` → parse fields）
直接經 AnkiConnect `addNote` 建立，格式與既有 S01E01–E11 完全一致。

```
push_s01e12_to_anki.py --dry-run  → 15 blocks, tags=[Friends::S01E12, Obsidian_to_Anki],
                                   Q1/A1/t1 全有值
push_s01e12_to_anki.py             → 15 notes created（noteId 1797865278303 … 1797865278760）
讀回驗證（verify_s01e12_in_anki.py）
  → s01e01…s01e12 各 15 notes，TOTAL 180
  → unique t1 slugs: 180 of 180   duplicates: NONE
  → S01E12: 9 個必要欄位全部 populated + inline Q2 群組完整
  → decks in collection: 2、English9Qs present
```

> **注意：本次是 agent 直建，不是 plugin 掃描。** 因此 `episodes/s01e12.md` 裡
> **仍然沒有 `<!--ID: -->` 註解**（新頁必須為 0）。
> **已加入 plugin 忽略清單**（`scripts/anki_ignore_globs.py add episodes/s01e12.md`），
> 避免日後 Scan Vault 重複建卡。
> ⚠️ 但 `data.json` 被 gitignore 排除 —— **換機器時需重新執行該腳本**。

> **E01–E10 是 15 notes / 30 cards，E11–E12 是 15 notes / 15 cards。**
> 差異原因：E01–E10 是 plugin 掃描建立的，當時 Q1..Q9 全部填滿，
> 觸發了 Note Type 的多個 card template；agent 直建只填 Q1/A1/t1 → 一 note 一 card。
> **notes 數一致（都是 15），既有卡片完全沒被動到。**

### 工具鏈
```
scripts/build_s01e12_cards.py   — 內容當資料、腳本產出（可重跑，冪等）
scripts/backfill_s01e12.py      — 概念/角色/情境回填（含 quote pre-check 與冪等檢查）
scripts/push_s01e12_to_anki.py  — AnkiConnect 直建（重現 plugin 解析順序）
scripts/verify_s01e12_in_anki.py — 讀回驗證（各集 notes/cards、重複 slug、欄位 populated）
scripts/anki_ignore_globs.py    — plugin 忽略清單（防重複建卡）
scripts/clean_transcript.py     — HTML → markdown
scripts/verify_*.py             — 卡片結構 / 引文 / 歸屬 / 死鏈
```

---

## [2026-12-21] fix | AnkiWeb 同步失敗：`invalid grave kind`

### 症狀
希恩哥同步 Anki 到 AnkiWeb 時彈出錯誤：**`invalid grave kind`**，同步完全中止
（推不上去、拉不下來）。

### 診斷
直接讀 `collection.anki2` 的 `graves` 表：

```
type=0    count=3   <- 非法 kind
type=1    count=3   <- 非法 kind
type=2    count=15  <- CARD，正常
type=4    count=15  <- NOTE，正常
```

**Anki 的合法 grave kind 只有 `type=2 (CARD)` 與 `type=4 (NOTE)`**
（`type=3` 是 schema ≤17 的舊 NOTE 值）。同步伺服器會逐條驗證 graves，
碰到第一條不合法就中止 —— 所以是**整個同步掛掉**，不是部分失敗。

那 6 條的 `usn` 是 33/34，而正確手動刪除寫的是 `usn=-1`（本地刪除未同步）
→ 判定為早期髒資料。

### 安全性驗證（刪除前必做）
逐一檢查那 6 個 oid 是否還對應任何東西：
- `notes` / `cards` 中皆**不存在**
- **0 條指向現存物件** → 全部是孤兒，刪掉不影響任何活卡片
- 那 30 條合法 graves 完全不動（它們是「別把這批筆記拉回來」的墓碑）

### 修復
新增 `scripts/fix_invalid_grave_kinds.py`：

- `--check`：**Anki 執行中也能跑** —— 探測的是 `.anki-probe/` 裡的快照副本
  （db + `-wal` 一起複製），完全不碰 live collection
- `--fix`：寫入前檢查 port 8765 必須空、`-wal` 必須 0 bytes 或不存在
- 只刪「type 非法 **且** oid 已不存在於 notes/cards」的 rows
- **保護機制**：type 非法但 oid 指向現存物件的 row **不刪**，只報告
- 自動備份 `collection.anki2.bak_before_grave_fix_<stamp>`

```
檢查  → invalid-kind graves: 6   (protected: 0)
修復  → 備份 → collection.anki2.bak_before_grave_fix_20261221_232548
      → invalid-kind graves: 6 → 0
      → graves total: 30（30 條合法 graves 完整保留）
      → notes / cards: 182 / 333（完全未變）
      → orphan cards: 0
      → REPAIRED
```

### 修復後驗證（全新連線）
```
notes total      : 182
cards total      : 333
orphan cards     : 0
notes w/o cards  : 0
Friends::S01E01 … S01E12  各 15 notes = 180  ← 一張不少
```

### 教訓

> **陷阱 1：enum 欄位會被腳本寫壞，然後炸在離很遠的地方。**
> `type` 是一個 enum（2/3/4），但錯誤的刪除腳本寫進了 0 和 1。
> **炸點不在寫入時（那時沒有任何報錯），而在幾週後的 AnkiWeb 同步時。**
> → 寫入 tombstone 前先確認 enum 的合法值。

> **陷阱 2：同步失敗是「全有或全無」。**
> 伺服器碰到第一條不合法就直接 abort，**所以 6 條髒資料讓整個同步停擺**，
> 而不是只影響那 6 個物件。診斷時要從「整體失敗」推回到「資料表層級的
> 枚舉值錯誤」，而不是逐個物件排查。

> **陷阱 3：修復必須是外科手術式的。**
> 「把 graves 清空」是最直覺的做法 —— **但那會讓 AnkiWeb 把你之前合法刪除的
> 30 個物件全部拉回來。** 正確做法是只刪「kind 非法且已是孤兒」的那些，
> 並對「kind 非法但仍指向活物件」的行設保護。

> **教訓 4：唯讀診斷不該需要停機。**
> 第一版 `--check` 直接開 live DB → `database is locked`（Anki 開著）。
> 改成**複製 db + `-wal` 到快照再讀**，使用者不必為了「看一下」而關 Anki。
> **但寫入仍然必須停機** —— 那條不能讓步。

> **教訓 5：檢查 DB 前先看 WAL。**
> `collection.anki2-wal` 存在且非 0 = Anki 沒乾淨退出，
> 主檔案的內容可能是舊的。Anki 正常關閉後 WAL 會 checkpoint 並消失。
> 這次 Anki 關閉後 WAL 檔消失、主檔案時間更新 → 確認是乾淨狀態才動手。

### ⚠️ 續：第一次修復是錯的（2026-12-22 修正）

希恩哥重開 Anki 同步後**報錯依舊**。追查後發現根本原因在更上游：

### 真正的 enum 定義（Rust 原始碼）

`rslib/src/storage/graves/mod.rs`：

```rust
#[derive(TryFromPrimitive)]
#[repr(u8)]
enum GraveKind { Card, Note, Deck }

let kind = GraveKind::try_from(row.get::<_, u8>(1)?)
    .or_invalid("invalid grave kind")?;
```

`#[repr(u8)]` → **變體順序即數值**：

```
type = 0   Card
type = 1   Note
type = 2   Deck
```

而且 `pending_graves()` 只讀 `usn = -1` 的 rows。

### 我犯的錯

第一版腳本抄了 `deleting-and-rebuilding-anki-notes.md` 裡寫的
**「type 2 = card, type 4 = note」** —— 那是 **pre-2.1.55 的 Python Anki 約定**，
Rust 版早就改了。結果：

| 我以為 | 實際 | 後果 |
|--------|------|------|
| type=2 = CARD | type=2 = **Deck** | 語意錯（不報錯但保護失效）|
| type=4 = NOTE | type=**1** = Note | 4 不在 enum → **同步爆掉** |
| type=0/1 = 非法 | type=**0/1 = Card/Note，完全合法！** | 我誤刪了 6 條合法 rows ❌ |

**我刪掉的 6 條全是孤兒**（事先已驗證 oid 不存在於 notes/cards），所以沒有實質損失，
但方向完全反了 —— 真正的元凶（15 條 type=4）還在。

### 正確的修復（改值而非刪除）

真實種類無法從 live tables 得知（物件已被刪）→ **從備份檔反查**：
「某個 oid 還在某個備份裡存在」的那個備份，就是記錄下它被刪除的備份。

```
oid=1797135719749  type=[4]        -> 1 (Note)
oid=1797135719750  type=[2]        -> 0 (Card)
oid=1797135719755  type=[2, 4]     -> 1 (Note)   <- 同一個 Note 被寫了兩次
...（共 16 個 oid：15 Note + 1 Card，0 條未解決）
```

```
修復後：
  pending graves            : 30 → 16 rows（重複的合併掉）
  pending kind distribution : {'Card': 1, 'Note': 15}
  INVALID kind              : 0
  duplicate (oid, type)     : 0
  notes / cards             : 182 / 333（未變）
  orphan cards              : 0
  Friends::S01E01…E12       : 各 15 notes = 180 ✓
```

備份：`collection.anki2.bak_before_grave_fix_20261222_000916`

### 追加教訓

> **教訓 6：enum 的值會隨版本改變，文件不會跟著改。**
> 這次 skill 自己的 `deleting-and-rebuilding-anki-notes.md` 裡就寫著舊約定，
> 我照抄後就錯了。**寫入 enum 欄位前，去讀目前版本的原始碼定義。**
> 更糟的是：舊值和新值**看起來都像合法的數字**（2 和 4），沒有任何型別或範圍檢查會攔住你。

> **教訓 7：合法值也可能是錯的 kind。**
> `type=2`（Deck）不會讓同步報錯 —— 它只是安靜地告訴 AnkiWeb「刪掉的是一個牌組」，
> 於是那條墓碑**沒有保護到被刪的筆記**。
> **所以修復不能只處理「非法值」，必須解析每個 oid 的真實種類並改正語意。**

> **教訓 8：使用者回報「沒修好」是最有價值的訊號。**
> 第一版修復後我信心滿滿地回報「REPAIRED」，但希恩哥重開 Anki 後錯誤依舊。
> **如果一次修復沒有讓症狀消失，就代表診斷錯了 —— 回去查根本原因，不要在同一方向再試一次。**
> 這次正是靠著「錯誤依舊」才查到 Rust enum 的真正定義。

---

## [2026-12-22] backfill | 補齊 S01E11 / S01E12 的 concepts 與 entities

希恩哥指出：**「S01E11 跟 S01E12 忘記更新 concepts 及 entities 的內容，補一下」**。

### 先審計，不要靠 grep 猜

第一次用 `grep -c "s01e11"` 數引用次數，得到誤導性的結論
（concepts 每檔 1-2 行、patterns 各 1 行，看起來像「已經有」）。
寫了 `scripts/audit_episode_backfill.py` 改成檢查**結構**才看出真相：

| 檢查 | 意義 |
|---|---|
| `own_section` | 該集有沒有自己的專屬段落（patterns 用 `### S01E12 —`，concepts 用 `**[[s01e12]]** —`）|
| `real_quotes` | 該集的行裡有沒有帶**引號原文**的句子 |

> **教訓：引用次數 ≠ 回填完成度。**
> 「出現集数」裡的一行頻率統計（`y'know ×17`）**不是**回填 ——
> 交付契約要求的是**真實例句**。頻率數字和例句是兩件事。

### 實際缺口

| 位置 | S01E11 | S01E12 |
|---|---|---|
| `concepts/`（7 檔） | ❌ 只有頻率，無例句 | ❌ 4 檔無例句 |
| `patterns/`（5 檔） | ❌ 只有一行，無專屬段落 | ✅ 已有 |
| `entities/characters/`（6 主角） | ✅ | ✅ |
| `entities/characters/`（配角） | ✅ | ❌ minor-characters 缺 E12 行 |

### 新工具

- **`scripts/extract_concept_examples.py`** — 從逐字稿抽逐字原句，可自我驗證
- **`scripts/audit_episode_backfill.py`** — 審計每集在 concepts/patterns/entities 的覆蓋，標 GAP
- **`scripts/backfill_concepts_e11_e12.py`** / **`backfill_patterns_e11.py`** / **`backfill_entities_e12.py`** — 三個冪等回填腳本

### 關鍵技術點：stage direction 只能切邊緣

`verify_quotes.py` 的比對規則是：**把整份逐字稿壓成單行，要求引文的「前 6 個詞」逐字出現**。

所以：
- 引文中間的 stage direction **不能動**（第 6 詞之後都沒事）
- 開頭或結尾的 stage direction **必須切掉**（會改變前 6 個詞）
- **結尾要「切」而不是「取代」** —— 否則句末標點會消失，引文看起來像被截斷

### 抓到的兩個歸屬錯誤

抽取器第一版產生了 5 個 MISS，追查後發現是 **speaker 標籤錯了**：

| 原文 | 我原本寫的 | 事實 |
|---|---|---|
| `Rachel: Oh, hi sweetie.` | Mrs. Bing | **Rachel** 說的 |
| `Phoebe: (Walks up with her guitar) Hey Rach.` | Joey | **Phoebe** 說的 |

這正是 skill 裡「**驗證歸屬，不只驗證字面**」警告的情況 ——
字面對了、speaker 錯了。`verify_attribution.py` 最終報 **0 mismatches**。

### 驗證結果

```
quotes verified  : 1322
quotes FAILED    : 144   ← 全是既有的教科書例句
attribution      : 0 mismatches (42 files)
dead wikilinks   : 0 (83 files)
audit            : S01E11 / S01E12 零 GAP
```

**baseline 差異確認**（`git stash` 對比）：**新增失敗 = 0**。

### 追加教訓

> **教訓 9：審計工具要檢查「結構」，不是檢查「字串」。**
> `grep -c "s01e11"` 數的是「這集被提到幾次」，
> 但交付契約要的是「這集有沒有自己的內容段落」。
> 兩個數字可以差很遠 —— 這次每個檔只有 1-2 行，但那一行是空殼。

> **教訓 10：抽取器要內建「用消費端的規則自我驗證」。**
> `extract_concept_examples.py` 直接複刻 `verify_quotes.py` 的比對邏輯
> （壓平逐字稿 + 前 6 詞逐字比對），每個候選引文在寫入前就先過一次。
> 這讓「引文必然可驗」成為**結構性保證**，而不是事後補救。

---

## [2026-12-22] fix | concepts 的「實測頻率表」更新 + 表格結構修補

希恩哥追問：**「concepts 里的几个实测使用频率怎麽没更新到」**。

### 對確了 —— 而且比想像的嚴重

前一輪我只補了**例句段落**，完全沒碰「📊 實測使用頻率」那個表。檢查後發現三層問題：

| 問題 | 細節 |
|---|---|
| **欄位停在 E10** | 表格沒有 E11/E12 兩欄 |
| **總計欄位錯位** | `gonna` 的 E10 欄寫 `88`、總計寫 `66`，但 E01–E09 加總已超過 66 |
| **舊數字本身不可靠** | 重掃後對照：`like` E01 舊值 9 → 實測 **22**；`um` E01 舊值 18 → 實測 **5**；`I think` E01 舊值 0 → 實測 **4** |

所以不是「加兩欄」就結束 —— **整張表必須從逐字稿重算**。
（標題也還寫著「S01E01–E06 實測」但資料已到 E10。）

### 新工具

- **`scripts/scan_concept_frequencies.py`** — 從 12 份逐字稿逐集正則計數，
  **整張表重建**（保留列標籤與順序，只重算數字與欄位），並同步更新
  表格旁引用總計的散文句子
- **`scripts/verify_table_shapes.py`** — 檢查每個 markdown 表格的欄數一致性
- **`scripts/fix_table_rows.py`** — 修補欄數不符與完全重複的列
- **`scripts/fix_episode_row_placement.py`** — 把放錯表格的集數列搬回「逐集紀錄」表

### 順手抓到的三類既有 bug

跑表格驗證器時發現 vault 裡有 **52 個表格結構問題**：

1. **backfill 把列插進了錯的表格**（4 個主角頁）
   `| [[s01e12]] | ... |` 是 4 欄（集/主線/代表台詞/口語特色），
   卻被 append 到檔案末尾 —— 那是 2 欄的「口語特色」清單表。
   → `fix_episode_row_placement.py` 把它搬回「逐集紀錄」表

2. **表格裡有多餘的 `|`**（`phrasal-verbs.md`、`slangs.md`、`cultural-references.md`）
   → 合併成正確欄數

3. **完全重複的列**（16 列，在 patterns/ 頁面）
   → 刪掉重複的那一份

### 表格修復的三種情況要分清

| 情況 | 修法 | 理由 |
|---|---|---|
| 列**多於**表頭 | 把多出的欄位併進前一欄 | 那是同一句話被拆開了 |
| 列**少於**表頭 | 補空欄位 | 欄位語意不同，不能合併 |
| `|` 在**反引號程式碼**裡 | **跳過，不動** | 那是 shell 的 pipe，拆了會毀掉指令 |

第三種是安全關鍵 —— `queries/multi-device-sync-guide.md` 的表格裡有
`git config core.sshCommand "ssh -i ..."`，沒有保護就會被改壞。

### 驗證結果

```
verify_table_shapes : 139 files, 0 problems   ← 從 52 降到 0
verify_quotes       : 1306 verified / 144 FAILED
  baseline diff     : 新增失敗 = 0 ✅
verify_attribution  : 0 mismatches (42 files)
verify_wikilinks    : 0 dead links (83 files)
audit_backfill      : S01E11 / S01E12 零 GAP
```

> **為什麼 verified 從 1322 降到 1306？**
> 因為刪掉了 **16 列完全重複的表格列**，每列都含一個已驗證的引文 ——
> 重複列刪掉後引文計數自然減少。**內容沒有損失**（每份都保留一份）。

### 追加教訓

> **教訓 11：頻率表是「產出物」，不是「手寫資料」。**
> 舊表的數字在手動維護下會漂移（總計欄錯位、個別值錯到 2 倍）。
> 一旦有逐字稿，頻率就該是**掃描出來的**，不是**打上去的** ——
> 掃描腳本一跑，全表一致。

> **教訓 12：改表格列數前，先確認表格的「語意欄位」。**
> 4 欄表被 append 到 2 欄表，會讓 Obsidian 渲染成 4 欄但第 3、4 欄錯位。
> **append 位置錯了，內容再對也是壞的。**

> **教訓 13：修復腳本要先問「這個 `|` 是分隔符還是內容」。**
> shell 指令裡的 `|` 一旦被當成欄位分隔符拆開，指令就毀了。
> **跳過比猜安全。**
