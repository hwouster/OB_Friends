# 多设备 GitHub Vault 同步指南

> **📌 这份是早期版本。完整版请看 [[agent-onboarding-sop]]**
> 包含 vault clone + Obsidian + Anki + Note Type + 每集 SOP + 排错
>
> 本份仅保留作为 SSH / git config 速查。

让任何电脑上的 Hermes Agent 都能透过 GitHub 同步 Friends vault
适用：languageteacher profile 的 Tina / 任何其他 Hermes Agent

---

## 🎯 完整流程

### 在新电脑上的 Hermes Agent 做这些事

#### 1. 把这个 vault clone 到新电脑

```bash
# 决定 vault 放在哪
VAULT="/mnt/d/Users/YourUser/Documents/Friends"   # 改成实际路径

mkdir -p "$(dirname "$VAULT")"
git clone git@github.com:hwouster/OB_Friends.git "$VAULT"
cd "$VAULT"
```

#### 2. 设定 SSH key 让新电脑能 push 到 GitHub

##### 选项 A：用现有 SSH key（推荐）
如果有之前 Tina 找到的 `wsl_apqp_npi` key，把它的内容复制到新电脑：

```bash
# macOS / Linux:
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# 复制 wsl_apqp_npi 内容到 ~/.ssh/hwouster_git
# 然后 chmod 600
chmod 600 ~/.ssh/hwouster_git

# 加到 ssh-agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/hwouster_git

# 设定 git 走这把 key
git config core.sshCommand "ssh -i ~/.ssh/hwouster_git -o IdentitiesOnly=yes"
```

##### 选项 B：用 GitHub PAT（更简单，新电脑常用）
```bash
# 1. 到 https://github.com/settings/tokens 生成 PAT (勾 repo)
# 2. 把 PAT 当密码用，URL 用 https
git remote set-url origin https://<TOKEN>@github.com/hwouster/OB_Friends.git
git config user.name "Sean Ou"
git config user.email "hwouster@users.noreply.github.com"
```

#### 3. 在 Obsidian 里打开 vault

```bash
# 用 Obsidian "Open folder as vault"
# File → Open → 选这个 vault 资料夹
```

Obsidian 会自动：
- 读 `.obsidian/` 里的 plugins 配置
- 启用 `Obsidian_to_Anki` plugin
- 加载所有笔记

#### 4. 装 AnkiConnect（如果还没装）

参考 `queries/manual-plugin-install-guide.md`。

#### 5. 验证 Anki 端

打开 Anki → Tools → Manage Note Types → 应该有 `English9Qs`（37 字段）

如果没看到，需要：
1. 在该电脑 Clone 9Qs → 改名为 English9Qs
2. 加 5 个字段：topic / difficulty / pronunciation / example / audio

---

## 📱 日常同步流程

### Tina 帮您做完新集之后

```bash
cd /mnt/e/Languages/English/Friends/OB/Friends   # 或新电脑路径
git sync    # 自动 add + commit + push
```

### Tina 在另一台电脑继续工作

```bash
cd /path/to/vault
git pull                              # 拉最新版本
# Tina 在 Obsidian 继续做新集
# ... 做完新集后 ...
git sync                              # 自动 push 回去
```

---

## 🤖 给其他 Hermes Agent 的指示模板

如果 Tina 想让另一个电脑的 Hermes Agent 接手这个工作，告诉它：

```
请同步这个 Friends vault：

1. Clone: git@github.com:hwouster/OB_Friends.git
   - 路径建议：/path/to/vault
   
2. 设定 git config:
   - user.name: Sean Ou
   - user.email: hwouster@users.noreply.github.com
   - core.sshCommand: ssh -i ~/.ssh/ww_apqp_npi -o IdentitiesOnly=yes
     (用 wsl_apqp_npi key 或新电脑自己的 PAT)
   
3. 在 Obsidian 里打开 vault 资料夹
   
4. Vault 结构:
   - SCHEMA.md: 规则
   - index.md: 进度
   - log.md: 时序日志
   - raw/transcripts/: 剧本原文 (含 SHA256)
   - episodes/: 集分析 (含 15 张 START...END 卡片)
   - entities/characters/: 6 角色
   - concepts/: 7 口语现象
   - patterns/: 5 情境模式
   - Template/Episode.md: 卡片模板
   - queries/: 各种 debug 跟安装指南
   
5. 加新集流程 (建议)：
   a. curl -s "https://raw.githubusercontent.com/fangj/friends/master/season/<SSNN>.html" -o /tmp/s<SSNN>.html
   b. 转 markdown + 加 SHA256 → raw/transcripts/s<SSNN>.md
   c. 分析剧情 + 15 张 Anki 卡 → episodes/s<SSNN>.md
   d. 更新 log.md + index.md
   e. git sync

6. 同步: git sync 或 bash /path/to/sync-vault.sh
```

---

## 🆘 故障排除

### SSH 连不上
```bash
ssh -i ~/.ssh/wsl_apqp_npi -T git@github.com
# 应该看到: Hi hwouster! You've successfully authenticated
```

### Vault 在 Windows + WSL 之间的权限问题
```bash
# WSL 用 Windows 端的 git 时, 权限会乱
# 解决: 用 WSL 内的 git:
cd /mnt/e/Languages/English/Friends/OB/Friends
git status
```

### 冲突 (两个人同时改)
```bash
git pull --rebase      # 把我的变更 rebase 到最新版本
git sync
```

### 想要丢弃所有本地变更重 pull
```bash
git fetch origin
git reset --hard origin/master
```

---

## 📊 Tina 的 alias 设定 (vault local config)

在 vault 的 `.git/config` 已经设好：

```ini
[core]
    sshCommand = ssh -i /home/seanou2026/.ssh/wsl_apqp_npi -o IdentitiesOnly=yes
[alias]
    sync = !bash /home/seanou2026/.hermes/profiles/languageteacher/scripts/sync-vault.sh
```

新电脑 clone 之后这些 alias 不会自动有，需要**手动设**：

```bash
cd /path/to/vault
git config core.sshCommand "ssh -i ~/.ssh/YOUR_KEY -o IdentitiesOnly=yes"
git config alias.sync "!bash /path/to/sync-vault.sh"
```

或更简单：用 `git push` 跟 `git pull` 直接，不用 alias。

---

## 🔑 关键档案清单（clone 后必须保留的）

```
E:\Languages\English\Friends\OB\Friends\
├── .git/                   ← git 历史
├── .gitignore              ← Tina 写的排除规则
├── .obsidian/              ← Obsidian 配置 + plugin
│   ├── app.json
│   ├── community-plugins.json
│   ├── plugins/
│   │   └── obsidian-to-anki-plugin/  ← Tina 装的 plugin
│   └── workspace.json
├── SCHEMA.md
├── index.md
├── log.md
├── Template/Episode.md
├── raw/transcripts/        ← 剧本 (含 SHA256)
├── episodes/               ← 集分析 (含 15 张卡)
├── entities/characters/
├── concepts/
├── patterns/
└── queries/                ← debug guides
```

Clone 后 vault 应该有这些档案。如果 .obsidian/plugins/obsidian-to-anki-plugin/ 缺失，要再装一次。

---

## ✅ Tina 的总结

| 步骤 | 操作 | 命令 |
|------|------|------|
| Clone vault | `git clone git@github.com:hwouster/OB_Friends.git <path>` |
| 设定 SSH | `git config core.sshCommand "ssh -i ~/.ssh/wsl_apqp_npi -o IdentitiesOnly=yes"` |
| 设 git identity | `git config user.name "Sean Ou"` + `git config user.email "hwouster@users.noreply.github.com"` |
| 装 alias (可选) | `git config alias.sync "!bash <sync-script-path>"` |
| 日常同步 | `git sync` 或 `git add -A && git commit -m "msg" && git push` |
| 拉取变更 | `git pull --rebase` |

---

**有了这个流程，希恩哥在任何电脑都能用任何 Hermes Agent 接手 vault！** 🦞✨