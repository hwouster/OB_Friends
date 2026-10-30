# Wiki Schema — Friends 英语口语学习库

> 本 Wiki 的所有规则、约定、标签体系都定义在这里。Tina 处理任何档案前会先读这个。

## Domain
《老友记》(Friends) 全部 10 季共 236 集的剧本口白，作为英语口语学习语料。
目标：建立以集为单位的口语现象知识库，每集产出 15 张 Anki 复习卡。
学习重点：**日常寒暄** + **职场情境**（其他场景顺带涵盖）。

## Layer Architecture

```
Friends/
├── SCHEMA.md          # ← 你正在看
├── index.md           # 全集清单与速查
├── log.md             # 处理日志（append-only）
│
├── raw/               # Layer 1：原始剧本（immutable）
│   ├── transcripts/   # 每集剧本 .md（含 SHA256 hash）
│   ├── vocabulary/    # 您学过的单字、笔记
│   └── assets/        # 图片、音频
│
├── episodes/          # Layer 2：每集分析页（核心）
│   ├── s01e01.md
│   └── ...
│
├── entities/          # Layer 2：实体
│   ├── characters/    # 6 位主角 wiki
│   └── places.md
│
├── concepts/          # Layer 2：口语现象
│   ├── contractions.md      # 缩写（gonna, wanna, gotta）
│   ├── slangs.md            # 俚语
│   ├── fillers.md           # 语气词
│   ├── discourse-markers.md # 语用标记（well, so, anyway）
│   ├── phrasal-verbs.md     # 片语动词
│   ├── hedges.md            # 模糊语（kind of, sort of）
│   └── cultural-references.md
│
├── patterns/          # Layer 2：情境对话模式
│   ├── greetings.md          # 日常寒暄
│   ├── workplace.md          # 职场情境
│   ├── disagreeing.md        # 表达不同意
│   ├── apologizing.md        # 道歉
│   ├── small-talk.md         # 闲聊
│   └── ...
│
├── queries/           # Layer 2：跨集整理（累积越多越有价值）
│   ├── top-phrases-by-season.md
│   └── ...
│
└── Template/          # Obsidian Templates 插件的模板
    ├── Episode.md     # 集分析页模板
    └── Card.md        # 单张 Anki 卡片片段模板
```

## Conventions

### 档案命名
- **集页**：`s01e01.md`（小写 s + 两位季数 + e + 两位集数）
- **实体**：`小写连字符`（如 `monica-geller.md`）但**角色档用 first name**（如 `monica.md`、`ross.md`、`chandler.md`）
- **概念/模式**：`小写连字符`（如 `phrasal-verbs.md`、`how-to-greet.md`）
- **不要用中文或空白当档名**

### Frontmatter（必填）
```yaml
---
title: S01E01 - The One Where Monica Gets a Roommate
season: 1
episode: 1
created: 2026-06-21
updated: 2026-06-21
type: episode
tags: [episode, s01, friends, daily-life, romance]
characters: [ross, rachel, monica, chandler, joey, phoebe]
sources: [raw/transcripts/s01e01.md]
difficulty: A2-B1
---
```

**字段说明：**
- `type`：`episode` / `character` / `concept` / `pattern` / `query`
- `tags`：从下面的 Tag Taxonomy 选
- `difficulty`：`A1` / `A2` / `B1` / `B2` / `C1` / `C2`（CEFR 标准）
- `confidence`：（可选）`high` / `medium` / `low`
- `contested`：（可选）`true` 当资讯有矛盾时

### Wikilinks 强制规定
- **每页至少 2 个 outbound wikilinks**（避免孤儿页）
- **每集至少连结**：所有出场的角色 + 涉及的 concepts + 涉及的 patterns + 上一集 + 下一集
- 跨集整理的 `query/` 页面要连结所有来源集

### Update Policy
- 当 raw/ 有更新（SHA256 改变）→ 在 episodes/ 重新分析
- 当 episode 页更新 → 在 log.md 记一笔
- 当 schema 规则改变 → 更新本档，并在 log.md 注明

### ⚠️ 每集交付标准（2026-10-22 确立）

**写完 episode 页和 15 张卡不算完成。** 每处理一集，必须同时更新以下 4 处：

| # | 交付物 | 位置 | 最低内容 |
|---|--------|------|----------|
| 1 | 集分析页 + 15 张卡 | `episodes/sNNeeNN.md` | 按 pattern 分配；**不得写 `<!--ID: ...-->`** |
| 2 | **概念回填** | 全部 7 个 `concepts/*.md` | 该集加入频率表 + 一条真实例句 |
| 3 | **角色回填** | 6 主角页各加一行 | 主线 / 代表台词 / 口语特色；新配角 ≥4 行建独立页 |
| 4 | **模式回填** | 相关 1–3 个 `patterns/*.md` | 按子分类的真实台词 + 新的句型公式 |

**概念/模式页只更新该集真正涉及的**（蛋糕集不必给 phrasal-verbs 填 filler），但**六位主角每集都要有一行**，哪怕只是「背景角色，8 行」—— 那个数字本身就是真实数据。

### 交付前必跑的三项验证

```bash
# 1. 卡片结构（新集不加 --allow-ids；已同步的集才加）
python3 scripts/verify_episode_cards.py episodes/sNNeeNN.md

# 2. 台词逐字比对 —— 必做。LLM 会改写、合并、甚至凭空编造台词
python3 scripts/verify_quotes.py --glob "concepts/*.md,entities/characters/*.md,patterns/*.md"

# 3. wikilinks 死链检查
python3 scripts/verify_wikilinks.py
```

**⚠️ 必须检查 exit code，不能只看输出尾端**（2026-10-27 教训）：
验证脚本的失败摘要印在开头，成功横幅印在结尾 —— 只看 `tail` 只会看到「通过」那几行。
```bash
python3 scripts/verify_episode_cards.py episodes/s01e08.md; echo "EXIT=$?"
```

**教训（2026-10-22）：** 回填 S01E01-E06 时，217 条引用中有 5 条不精确，其中一句原文根本不存在。肉眼无法分辨，必须用脚本比对。跨行台词要用 6-word 滑动窗口匹配，因为 transcript 会把一句话拆成多行，还会在中间插入舞台指示。

## Tag Taxonomy

**集相关：**
- `episode` — 所有集页
- `s01` ~ `s10` — 季编号

**主题场景（每集可多个）：**
- `daily-life` — 日常生活
- `workplace` — 职场
- `romance` — 感情
- `friendship` — 友情
- `family` — 家庭
- `food` — 食物
- `celebration` — 庆祝
- `conflict` — 冲突
- `health` — 健康
- `travel` — 旅游

**口语现象：**
- `contraction` — 缩写
- `slang` — 俚语
- `filler` — 语气词
- `phrasal-verb` — 片语动词
- `discourse-marker` — 语用标记
- `cultural-reference` — 文化梗

**实用：**
- `high-frequency` — 高频用语
- `useful-phrase` — 推荐学习
- `catchphrase` — 角色口头禅
- `top-pick` — Tina 强烈推荐

## Page Thresholds
- **集页**：每集必建（236 集）
- **角色**：6 位主角必建实体页
- **配角页**：台詞 **≥4 行**者建独立页（2026-10-22 希恩哥指定，取代旧规则）
- **次要配角索引**：台詞 <4 行者统一记入 `entities/characters/minor-characters.md`（含「All」群戏台词分析）
- **概念**：当某口语现象在 **≥3 集** 出现时建独立页
- **模式**：当某情境在 **≥3 集** 出现时建独立页
- **query**：累积到 10+ 集有价值整理时建

## Anki 卡片约定

每集产出 **15 张**卡片，使用 **English9Qs** Note Type（位于 `English_9Qs_NoteType.apkg`）。

**每张卡的 9 个栏位：**
- `title` — 例：Friends S01E01 - "Oh my God"
- `topic` — `Daily` / `Workplace` / `Romance` / `Food` / `Travel` / etc.
- `difficulty` — CEFR 等级
- `pronunciation` — KK 音标（如 `/oʊ maɪ ɡɑd/`）
- `content` — 用法说明、相关单字、可嵌图片
- `example` — 情境例句
- `Q1~Q9` + `A1~Q9` + `t1~t9` — 题目、答案、拼字
- `audio` — mp3 文件名（可空）
- `source url` — 来源（可空）

**15 张卡片的分配建议：**
- 3 张：**核心缩写**（contractions）
- 3 张：**俚语/口语词**（slang）
- 3 张：**片语动词/固定搭配**（phrasal verb）
- 3 张：**情境对话模板**（基于本集主题）
- 3 张：**Tina 精选**（catchphrase、爆笑桥段、文化梗）

## Frontmatter of raw/ Sources

原始剧本档有 frontmatter 含 SHA256：

```yaml
---
source_url: https://github.com/fangj/friends/blob/master/season/0101.html
ingested: 2026-06-21
sha256: <hex digest of the body below>
---
```

## log.md Format

```markdown
# Wiki Log

## [2026-06-21] create | Wiki 初始化
- 建好 vault 结构、SCHEMA、index
- Domain: Friends 英语口语学习
- Layer 1/2 架构 ready

## [2026-06-21] ingest | S01E01
- 抓 raw transcript from fangj/friends
- 产出 episodes/s01e01.md 分析页
- 产出 15 张 Anki 卡片
```

## Pitfalls
- ❌ 不要修改 raw/ 下的剧本 — 那是 immutable
- ❌ 不要建没有 wikilink 的孤儿页
- ❌ 不要用 raw tag（必须是 taxonomy 里的）
- ✅ 每集必产出 15 张卡（不到 15 张也要补满）
- ✅ Wiki 维护一致性：更新集页时记得更新 index.md

## Related
- Tina 设计 Note Type：English9Qs（`English_9Qs_NoteType.apkg`）
- Obsidian to Anki 整合设定见 `queries/integration-guide.md`（建好后写入）
