# Agent 接手 SOP — Friends 英语口语学习系统

> **适用情境**：把这份 vault 同步到新电脑（或 VM / WSL），并让另一台电脑的 Hermes Agent 接手「继续做新集 + 同步 Anki 卡」的全部工作。
>
> **设计原则**：照做就能跑、不靠记忆、不靠原电脑。每一个步骤都附验证指令，能在终端独立确认。

---

## 0. 系统到底长什么样

开始之前先理解整套系统的组件，少踩坑：

| 组件 | 在哪 | 角色 |
|------|------|------|
| **Obsidian** | Windows / macOS / Linux 桌面 App | Markdown 笔记编辑器 + Wiki 浏览 |
| **Obsidian to Anki plugin** | `.obsidian/plugins/obsidian-to-anki-plugin/` | 把 `.md` 里的 `START...END` 区块转成 Anki 笔记 |
| **AnkiConnect 插件** | Anki 内（代码 2055492159） | 把 Anki 暴露成 `localhost:8765` 的 HTTP API |
| **English9Qs Note Type** | Anki 内 | 自定 37 字段的卡片模板 |
| **vault** | `E:\Languages\English\Friends\OB\Friends\` (Windows) 或 `/mnt/e/...` (WSL) | 整个学习库的本体 |
| **GitHub repo** | `git@github.com:hwouster/OB_Friends.git` | vault 的多设备同步层 |

**数据流：**
```
Friends 剧本（fangj/friends GitHub）
   ↓ Tina 抓 + 转 Markdown
raw/transcripts/sSSNN.md（含 SHA256）
   ↓ Tina 分析 + 写卡片
episodes/sSSNN.md（含 START...END Anki 区块）
   ↓ Obsidian to Anki plugin "Scan Vault"
Anki 端 English9Qs 笔记（15 张/集）
   ↓ git sync
GitHub（任何电脑都能拉）
```

---

## 1. 在新电脑上落地（一次性）

### 1.1 决定 vault 放哪

**Windows 推荐：**
```
E:\Languages\English\Friends\OB\Friends
```
（跟原电脑一致，未来迁移省事）

**WSL：**
```
/mnt/e/Languages/English/Friends/OB/Friends
```

**macOS / Linux：**
```
~/Documents/Friends
```

### 1.2 决定 GitHub 认证方式（3 选 1）

| 方案 | 优点 | 缺点 |
|------|------|------|
| **A. 复制 `wsl_apqp_npi` key**（原电脑已有） | 一把 key 多电脑用，简单 | key 复制外流 |
| **B. 新电脑生成新 SSH key + 加到 GitHub** | 最干净、最安全 | 要到 GitHub 网页操作 |
| **C. GitHub PAT** | 完全不用管 SSH | token 要保管好 |

**Tina 推荐：** 方案 A 最快。方案 B 最稳。方案 C 最简单但每次 git push 要打 token。

#### 方案 A 详细步骤

```bash
# 在原电脑上抓 key 内容
cat ~/.ssh/wsl_apqp_npi
# 复制整段（包含 -----BEGIN OPENSSH PRIVATE KEY----- / -----END...-----）

# 在新电脑：
mkdir -p ~/.ssh
chmod 700 ~/.ssh
nano ~/.ssh/hwouster_git    # 贴进去，保存
chmod 600 ~/.ssh/hwouster_git

# 加到 ssh-agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/hwouster_git

# 验证连得上
ssh -i ~/.ssh/hwouster_git -T git@github.com
# 应该看到：Hi hwouster! You've successfully authenticated...
```

#### 方案 B 详细步骤

```bash
# 在新电脑生成新 key
ssh-keygen -t ed25519 -C "your-email@example.com" -f ~/.ssh/hwouster_newkey

# 复制公钥内容
cat ~/.ssh/hwouster_newkey.pub
# 到 https://github.com/settings/keys 加进去（Title 写"新电脑名称"）

# 验证
ssh -i ~/.ssh/hwouster_newkey -T git@github.com
```

#### 方案 C 详细步骤

```bash
# 到 https://github.com/settings/tokens 生成 PAT（勾 repo）
# 在新电脑 clone 时直接用：
git clone https://<TOKEN>@github.com/hwouster/OB_Friends.git
```

### 1.3 Clone vault

```bash
# 用方案 A 或 B 的 key：
git clone git@github.com:hwouster/OB_Friends.git <vault 路径>
cd <vault 路径>

# 或方案 C：上面那行已经做了
```

**验证：**
```bash
ls
# 应该看到：SCHEMA.md index.md log.md raw/ episodes/ entities/ concepts/ patterns/ queries/ Template/ .obsidian/ .git/

git log --oneline -5
# 应该看到 Tina 之前的 commits
```

### 1.4 设 git 身份（每台电脑都要做）

```bash
cd <vault 路径>
git config user.name "Sean Ou"
git config user.email "hwouster@users.noreply.github.com"

# 如果用方案 A 或 B：
git config core.sshCommand "ssh -i ~/.ssh/hwouster_git -o IdentitiesOnly=yes"
# （方案 B 把路径换成你自己的 key 名）

# 可选：设 git alias 让 sync 简单点
git config alias.sync "!bash $HOME/.hermes/profiles/languageteacher/scripts/sync-vault.sh"
# （如果还没 sync-vault.sh，照附录 A 自己建）
```

**验证：**
```bash
git config --list | grep -E "user|sshCommand"
git push --dry-run    # 应该没 error
```

---

## 2. Obsidian 端设定（一次性）

### 2.1 安装 Obsidian

到 https://obsidian.md/download 下载对应 OS 版本，安装。

### 2.2 用「Open folder as vault」打开

启动 Obsidian → 左上角 Vault switcher → 「Open another vault」→ 「Open folder as vault」→ 选 `<vault 路径>`。

**验证：**
- 左侧档案树应该看到 `raw/` `episodes/` `concepts/` `patterns/` `entities/` `queries/` `Template/`
- 打开 `SCHEMA.md` 能正常浏览
- 左下角 Settings → Community plugins 应该看到 `obsidian-to-anki-plugin` **但预设是 disabled**

### 2.3 启用 Obsidian to Anki plugin

1. Settings → Community plugins → 确认 Restricted mode **关闭**（右上角开关）
2. 看到 `obsidian-to-anki-plugin` 已 installed（v0.8.0+）
3. 点 Enable
4. 进 Obsidian to Anki 设定页，应该看到「Connected to Anki」讯息

**如果 Anki 没开**，会看到红色「Cannot connect to Anki」。**Anki 必须开着**才能用。

---

## 3. Anki 端设定（一次性）

### 3.1 安装 Anki + AnkiConnect

1. 到 https://apps.ankiweb.net/ 下载 Anki（建议 2.1.50+）
2. 装 **AnkiConnect** 插件：
   - Anki → Tools → Add-ons → Get Add-ons → 输入代码 `2055492159` → OK
   - **编辑 config**（Add-ons → AnkiConnect → Config）：
     ```json
     {
       "apiKey": null,
       "webBindAddress": "127.0.0.1",
       "webBindPort": 8765,
       "webCorsOrigin": "app://obsidian.md"
     }
     ```
   - **重启 Anki** 让 AnkiConnect 生效

**验证：**
```bash
curl http://localhost:8765
# 应该看到：Missing action parameter（不是 connection refused）
```

### 3.2 导入 English9Qs Note Type

**该 Note Type 的 apkg 备份位置：**
- `E:\Languages\English_9Qs_NoteType.apkg`（希恩哥本机）
- **若新电脑没这个档案**，请先用希恩哥的电脑用 USB / 网盘 / 微信传过去，或自己从 vault 的 git 历史里捞（见附录 B）

**导入步骤：**
1. 把 `English_9Qs_NoteType.apkg` 复制到新电脑
2. Anki → File → Import → 选 `.apkg` 档案
3. 注意 Note Type 名称会是 **`English_9Qs`**（带底线）— **改名**：
   - Tools → Manage Note Types → 选 `English_9Qs` → Rename → 改成 **`English9Qs`**（**无底线、无空格**）

**关键**：Note Type 名称必须跟 vault 内 `START English9Qs ... END` 完全一致。命名不一致会让 Obsidian to Anki 拒绝同步。

**验证：**
- Tools → Manage Note Types → 看到 `English9Qs`
- 点 Fields → 应该看到 37 个字段（含 title、content、Context、Obsidian Link、Q1-Q9、A1-A9、t1-t9、source url、topic、difficulty、pronunciation、example、audio 等）

### 3.3 验证完整链路

1. **Anki 必须开着**
2. Obsidian 里打开 `episodes/s01e01.md`
3. 点 ribbon 上的 🃏 Anki Sync 图示（或 Ctrl+P → "Anki: Scan Vault"）
4. 应该看到 console 跑过几个档案，最后出现「All done!」
5. Anki → Browse → 筛选 Note Type = `English9Qs`
6. 应该看到 **至少 15 张** S01E01 的卡片

**如果失败**，看附录 C 排错。

---

## 4. 接手日常工作（每集 SOP）

新电脑 Agent 接手后，每次要做新集（如 S01E04）依序执行：

### 4.1 拉最新 vault

```bash
cd <vault 路径>
git pull --rebase
```

### 4.2 读 SCHEMA.md + index.md + log.md

```bash
cat SCHEMA.md                # 复习规则
tail -100 index.md           # 看全集进度
tail -50 log.md              # 看最近处理过的集
```

### 4.3 抓 raw transcript

```bash
# SSNN 季集号，如 0104 = S01E04、1001 = S10E01
SSNN="0104"
URL="https://raw.githubusercontent.com/fangj/friends/master/season/${SSNN}.html"

curl -sL "$URL" -o /tmp/s${SSNN}.html
# 验证：wc -c /tmp/s${SSNN}.html   应该有 30-50KB
```

### 4.4 转 Markdown + 加 SHA256 → `raw/transcripts/s${SSNN}.md`

用 BeautifulSoup（Python）解析，把 `<p>` 段落转成：

- `[Scene: ...]` 或 `(动作)` 类 → `*斜体*`
- `角色名: 对白` 类 → `> **角色: 对白**`
- 其他 → `---` 分隔

档案头加 frontmatter：
```yaml
---
source_url: https://github.com/fangj/friends/blob/master/season/0104.html
ingested: 2026-MM-DD
sha256: <hex digest>
---
```

**计算 SHA256**：
```bash
# body 部分（去掉 frontmatter）的 SHA256
# Python 一行搞定（参考 episodes 的现有 .md 怎么写）
```

### 4.5 写分析页 `episodes/s${SSNN}.md`

依 SCHEMA 规定的 frontmatter + 5 个段落：
1. **剧情摘要**（中文）
2. **场景重点**（挑 5 个口语密集的 scene）
3. **关键口语现象**（contractions / slangs / phrasal verbs / fillers / discourse markers / cultural references）
4. **15 张 Anki 卡片**（每个都是 `START English9Qs ... END` 区块）

**卡片分配建议**（按 SCHEMA）：
- 3 张核心缩写
- 3 张俚语 / 口语词
- 3 张片语动词
- 3 张情境对话模板
- 3 张 Tina 精选

**卡片 A1 栏可写多行**，放「💡 同义」+「⚠️ 反义」（这是 Tina 设计的重点功能）。

**范例**（可从 `episodes/s01e01.md` 复制后修改）：
```markdown
START
English9Qs
title: Friends S01E04 - "gotta"
topic: Daily
difficulty: A2
pronunciation: /ˈɡɑːtə/
content: 
got to 的缩写。比 have to 更口语，美国人日常高频。
example: "There's gotta be something wrong with him!"

Q1: gotta 是哪个片语的缩写？
A1: got to
t1: gotta

Q2: 跟 have to 比，gotta 更？
A2: 口语、更轻松

A1: got to — [Joey，Central Perk 抱怨 Monica 约会对象时]
💡 同义: have to（更正式） / must（更书面、更强烈）
⚠️ 反义: don't have to（没必要）
<!--ID: 1234567890123-->
END
```

### 4.6 更新 `index.md` + `log.md`

**index.md** 加一行（用现有进度表的格式）：
```markdown
| S01E04 | ✓ | The One With George Stephanopoulos | ... | 2026-MM-DD |
```

**log.md** append 一笔：
```markdown
## [2026-MM-DD] ingest | S01E04
- 抓 raw transcript from fangj/friends
- 产出 episodes/s01e04.md 分析页
- 产出 15 张 Anki 卡片
- 更新 concepts/patterns 引用
```

### 4.7 更新相关 concepts / patterns 页

如果该集出现新的俚语、片语动词、情境对话模式，回过头在 `concepts/` `patterns/` 对应页加新例子。

### 4.8 触发 Anki 同步

1. **Anki 必须开着**
2. Obsidian 里点 ribbon 上的 🃏 Anki Sync 图示
3. 看到「All done!」+ Anki Browser 看到新 15 张卡 = 成功

### 4.9 同步 vault 到 GitHub

```bash
cd <vault 路径>
git add -A
git commit -m "Add S01E04: 抓剧本+分析+15 Anki cards"
git push
# 或一行：git sync（如果设了 alias）
```

**验证：**
```bash
git log --oneline -3
# 应该看到刚的 commit
```

---

## 5. 跨设备日常同步流程

### Tina 在 A 电脑做完新集后

```bash
cd <vault 路径>
git sync   # alias，或手动 git add -A && git commit && git push
```

### Tina 在 B 电脑接手前

```bash
cd <vault 路径>
git pull --rebase   # 拉最新
# 然后跑第 4 节 SOP
```

### 冲突解决（少见但会发生）

```bash
# 如果两边都改了同一份 .md：
git pull --rebase
# 出现 conflict，手动编辑解决后再：
git add -A
git rebase --continue
git push
```

**或放弃本地、强制同步远端**：
```bash
git fetch origin
git reset --hard origin/master
```

---

## 6. 重要 Pitfalls（Tina 实战教训）

### ❌ 不要这样做

| 错误做法 | 为什么 |
|---------|--------|
| **直接改 Anki SQLite** (`collection.anki2`) | Tina 多次失败，binary format 难搞。**让 Anki 自己处理** |
| **Note Type 命名加底线 / 空格** | Obsidian to Anki 找不到 Note Type，scan 静默失败 |
| **修改 `raw/transcripts/` 下的剧本** | immutable。改了 SHA256 就对不上 |
| **扫描 `Template/Episode.md`** | 那只是占位模板，会产生 `does not exist in Anki` warning |
| **用 raw tag** | 必须从 SCHEMA 的 Tag Taxonomy 选 |
| **没 wikilink 的孤儿页** | SCHEMA 强制每页 ≥2 个 outbound links |
| **少于 15 张卡** | SCHEMA 强制每集 15 张，不够就补 |

### ✅ 一定要这样做

| 正确做法 | 为什么 |
|---------|--------|
| **Anki 必须开着**才能 Scan Vault | AnkiConnect API 需要 Anki 在跑 |
| **Note Type 名称保持 `English9Qs`**（无底线无空格） | 跟 .md 里的 `START English9Qs ... END` 一致 |
| **每集 ≥15 张卡**，卡片分配 3+3+3+3+3 | SCHEMA 规定 |
| **A1 栏放多行同义 / 反义** | Tina 设计的核心复习功能 |
| **每次做完新集 git sync** | 不然其他电脑看不到 |
| **改 schema / index.md / log.md 都记一笔 log** | 时序可追溯 |

---

## 7. 验证 checklist（新电脑开完箱跑一次）

照这个清单一项项打勾：

### 基础环境
- [ ] Obsidian 安装 + 打开 vault
- [ ] 左侧档案树看到完整目录（raw/episodes/entities/concepts/patterns/queries/Template/）
- [ ] `SCHEMA.md` 能正常打开浏览
- [ ] Anki 安装 + 开启
- [ ] AnkiConnect 装好 + Config 改过 + 重启 Anki

### GitHub 同步
- [ ] `git log --oneline -3` 看到 Tina 之前的 commits
- [ ] `git config --list | grep user` 看到正确身份
- [ ] `git push --dry-run` 没 error

### Obsidian to Anki
- [ ] Community plugins → `obsidian-to-anki-plugin` 已启用
- [ ] 设定页看到「Connected to Anki」（**Anki 必须开着**）
- [ ] 打开 `episodes/s01e01.md` → Ctrl+P → Anki: Scan Vault
- [ ] 看到「All done!」
- [ ] Anki Browser 看到 **English9Qs** 类型 + **15+ 张卡片**

### Note Type 验证
- [ ] Anki → Tools → Manage Note Types → 看到 `English9Qs`（**无底线**）
- [ ] Fields 数 = 37（title/content/Context/Obsidian Link/Q1-Q9/A1-A9/t1-t9/source url/topic/difficulty/pronunciation/example/audio 等）

### 第一次做新集
- [ ] `git pull --rebase` 成功
- [ ] 选下一集（如 S01E04），照 SOP 4.3-4.9 跑完
- [ ] Anki 端 Browser 看到新 15 张卡
- [ ] `git log --oneline -3` 看到新 commit

---

## 8. 紧急联络

### 排错资源（vault 内）

| 档案 | 内容 |
|------|------|
| `queries/integration-checklist.md` | Obsidian to Anki 设定清单 |
| `queries/manual-plugin-install-guide.md` | 手装 AnkiConnect / Obsidian to Anki 指南 |
| `queries/anki-note-type-install-guide.md` | 装 English9Qs Note Type 步骤 |
| `queries/anki-note-type-final-guide.md` | 最终版 Note Type 设计 |
| `queries/notetype-table-troubleshooting.md` | Note Type Table 排错 |
| `queries/multi-device-sync-guide.md` | 旧版同步指南（保留参考） |
| `queries/ankiweb-sync-warning.md` | AnkiWeb 同步陷阱 |

### 常用排错指令

```bash
# AnkiConnect 还活着吗？
curl http://localhost:8765
# Missing action parameter = ok
# Connection refused = Anki 没开 / 插件没生效

# Vault 内档案数统计
cd <vault 路径>
find . -name "*.md" -not -path "./.git/*" -not -path "./.obsidian/*" | wc -l

# Git 状态干净吗？
git status
# 应该没 uncommitted 变更（除非你正在做新集）

# 哪几集已经做完？
ls episodes/
```

---

## 附录 A：sync-vault.sh 脚本

放在 `~/.hermes/profiles/languageteacher/scripts/sync-vault.sh`：

```bash
#!/bin/bash
# Tina 的 vault 一键同步脚本
# 用法：cd 到 vault 根目录 → git sync

VAULT="${1:-$(pwd)}"
cd "$VAULT" || exit 1

# 自动 commit message
MSG="vault sync: $(date '+%Y-%m-%d %H:%M:%S')"

git add -A
if git diff --cached --quiet; then
  echo "[sync] 没有变更，跳过"
  exit 0
fi

git commit -m "$MSG"
git push origin master
echo "[sync] 完成 → $MSG"
```

**设定 alias：**
```bash
git config alias.sync "!bash $HOME/.hermes/profiles/languageteacher/scripts/sync-vault.sh"
```

**不用 alias 也行：** 直接在 vault 内手动跑 `git add -A && git commit -m "msg" && git push`。

---

## 附录 B：从 Git 历史捞 English9Qs Note Type

万一新电脑没有 `English9Qs_NoteType.apkg`，可以从 vault 的 git 历史里反推：

```bash
# Tina 设计 Note Type 的 commit
cd <vault 路径>
git log --all --oneline | grep -i "note type"
# 找到对应 commit，看里面有什么档案

# 或直接从 Anki export（在希恩哥电脑）：
# Anki → File → Export → 选择 Note Type: English9Qs → 格式: Anki Package (.apkg)
# 把 .apkg 复制到新电脑再 import
```

**最快办法**：让希恩哥从微信传 `English_9Qs_NoteType.apkg` 给你。

---

## 附录 C：常见失败情境

### Scan Vault 出现「Note ... does not exist in Anki!」

**原因**：Obsidian to Anki 扫到 `Template/Episode.md` 的 placeholder。
**无害**：那个 placeholder 没有真的 ID，所以不会 addNote。只是噪音。

**真正问题**：如果你看到 note ID 是 `<!--ID: 12345-->` 的格式，说明某个 `.md` 里的 ID 失效。手动从该 .md 删除 ID 标签，重新 Scan。

### Anki 卡片栏位空白

**检查：**
- Obsidian to Anki → Note Type Table → File Link Field = `Obsidian Link` ✓
- Context Field = `Context` ✓
- Default → Add File Link ✅, Add Context ✅

### Git push 失败「Permission denied (publickey)」

**SSH key 没装好。** 重跑 1.2 节的方案 A/B/C。
**验证：** `ssh -i ~/.ssh/<your-key> -T git@github.com`

### git pull 出现 conflict

```bash
git pull --rebase
# 手动编辑冲突档案
git add -A
git rebase --continue
git push
```

### Obsidian 看不到 .obsidian/plugins/

**Obsidian 没被识别为 vault。** 关闭 vault，重新「Open folder as vault」选 vault 根目录（不是父目录）。

---

## ✅ 总结：接手后的 5 个动作

1. **Clone + SSH** → `git clone` + 装 key + 设 git config
2. **打开 Obsidian** → Community plugins → enable Obsidian to Anki
3. **设 Anki** → 装 AnkiConnect + import `English9Qs` Note Type
4. **验证链路** → Scan Vault 一次 → Anki Browser 看到 15+ 卡
5. **拉新集 SOP** → 跑第 4 节，处理下一集

完成后这套系统就完整接手了。新电脑 Agent 可以独立做新集 + 同步 Anki + 推 GitHub。🎉