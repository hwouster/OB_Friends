# 寫卡片自檢清單（Writing Anki Cards — Pre-flight Checklist）

> **每次寫完 episode 頁面、交付給希恩哥之前，照這張表走一遍。**
> 這張表的每一條都是被真實踩過的坑（見 log.md 的除錯紀錄）。
> 2026-12-07 的 S01E09/E10 事件：30 張卡因為第 1 條全軍覆沒，plugin 卻印「All done!」。

---

## 🚨 第一條：block 的第一行必須「精確」等於 `English9Qs`

```
START
English9Qs          ← 必須完全等於這個字串，一個字都不能多
title: Friends S01E09 - "..."
```

**為什麼這是第一位：** plugin 的 `getNoteType()` 回傳 `split_text[0]`，然後拿它去
`fields_dict` 查**完全相同**的 key。查不到就 `no_note_type = true` → `NOTE_TYPE_ERROR`
→ 掃描時只印一句 `console.warn` 然後跳過 → **最後照樣印「All done!」，0 張卡建立，
畫面上完全看不出來有錯。**

踩過的坑：
- `|English9Qs`（多一個豎線）→ 30 張卡全被跳過
- 子字串檢查抓不到這個錯 —— `"|English9Qs"` 裡面確實含有 `"English9Qs"`

**檢查方式（用 plugin 自己的邏輯）：**

```bash
cd /mnt/e/Languages/English/Friends/OB/Friends
python3 -c "
import re
t=open('episodes/s01e09.md',encoding='utf-8').read()
types={b.split(chr(10))[0] for b in re.findall(r'START\n(.*?)\nEND',t,re.S)}
print(types)
print('OK' if types=={'English9Qs'} else 'BAD !!')
"
```

---

## ✅ 驗證器要跑，而且要看 exit code

```bash
cd /mnt/e/Languages/English/Friends/OB/Friends

# 新集（沒有 ID）
python3 scripts/verify_episode_cards.py episodes/s01e09.md > /tmp/v1.txt 2>&1; E1=$?

# 已同步過的集（有 plugin 寫的 ID，要加 --allow-ids）
python3 scripts/verify_episode_cards.py episodes/s01e08.md --allow-ids > /tmp/v2.txt 2>&1; E2=$?

python3 scripts/verify_wikilinks.py > /tmp/v3.txt 2>&1; E3=$?
python3 scripts/verify_quotes.py --glob "concepts/*.md,entities/characters/*.md,patterns/*.md" > /tmp/v4.txt 2>&1; E4=$?
python3 scripts/verify_quotes.py --all --glob "episodes/s01e09.md,episodes/s01e10.md" > /tmp/v5.txt 2>&1; E5=$?
python3 scripts/verify_attribution.py --glob "episodes/*.md,entities/characters/*.md,concepts/*.md,patterns/*.md" > /tmp/v6.txt 2>&1; E6=$?

echo "cards=$E1 cards2=$E2 links=$E3 backfill=$E4 episodes=$E5 attribution=$E6"
```

**六個 exit code 必須全部是 0。**

⚠️ **絕對不要用 `| tail -3` 看驗證結果。** 成功訊息印在最後，失敗摘要印在 stderr
插在前面 —— `tail` 只會看到通過的那段。2026-10 的 S01E08 就是這樣被蓋掉的
（只有 14 張卡卻報 ALL CHECKS PASSED）。

---

## 📋 完整檢查表

| # | 檢查 | 怎麼查 | 過不了就… |
|---|------|--------|---------|
| 1 | **block 第一行 = `English9Qs`** | `verify_episode_cards.py` check 3b | 改掉多餘字元 |
| 2 | 15 個 `START...END` block | 同上 check 1 | **補卡**，不要調低 `--expected-cards` |
| 3 | **0 個 `<!--ID: -->`** | 同上 check 2 | 全部刪掉 |
| 4 | 每張卡有全部必要欄位 | 同上 check 3 | 補欄位 |
| 5 | difficulty 在 A1–C2 內 | 同上 check 4 | 改值 |
| 6 | 剛好 1 個 `FILE TAGS:` | 同上 check 5 | 增刪 |
| 7 | 逐字稿比對（引語真的存在） | `verify_quotes.py --all` | 修引語 |
| 8 | 引語的說話人正確 | `verify_attribution.py` | 修出處 |
| 9 | 沒有死連結 | `verify_wikilinks.py` | 補頁面或改連結 |
| 10 | 4 項交付全做完 | 見下方 | 補 |

---

## 🧾 第 3 條：0 個 `<!--ID: -->`（新集）

plugin 的 `<!--ID: N-->` 是它**自己**在成功同步後寫回去的連結。
**agent 絕對不能自己寫** —— 寫了之後 plugin 會進入 UPDATE 模式，去更新
Anki 裡不存在的 note ID，AnkiConnect 靜默忽略，掃描報「All done!」，
**使用者拿到 0 張卡**。Console 會有紅字：

```
⚠ Note with id 1793055904515 in file episodes/s01e08.md does not exist in Anki!
```

已經同步過的集（E01–E08）會有 ID，那是 plugin 寫的，正常，要用 `--allow-ids` 驗。

---

## 📦 第 10 條：4 項交付

| # | 交付物 | 位置 | 最低要求 |
|---|--------|------|---------|
| 1 | 集數頁 + 15 張卡 | `episodes/sSSeeNN.md` | 15 個 block、0 個 ID、1 個 FILE TAGS |
| 2 | 概念回填 | `concepts/*.md` | 頻率表 + **真實例句** |
| 3 | 角色回填 | `entities/characters/*.md` | 六主角各一行 + 配角門檻判定 |
| 4 | 情境回填 | `patterns/*.md` | 真實台詞分組 + 新的公式 |

**只更新這一集真正碰到的頁面**，但**六個主角都要有**（就算只是「背景角色，N 行」）。
配角 ≥4 行建獨立頁，低於門檻收進 [[minor-characters]]。

---

## 🔄 交付之後：確認真的同步進 Anki

**不要只信 plugin 印「All done!」** —— 它在完全沒建立任何卡的情況下也會印。
要實際查：

```bash
powershell.exe -NoProfile -Command "
function C(\$a,\$p){ \$b=@{action=\$a;version=6}; if(\$p){\$b['params']=\$p};
  Invoke-RestMethod -Uri 'http://localhost:8765' -Method Post -Body (\$b|ConvertTo-Json -Depth 8 -Compress) -ContentType 'application/json' -TimeoutSec 15 }
\$r = C 'findNotes' @{query='tag:Friends::S01E09'}
Write-Output \"notes found: \$(\$r.result.Count) (expect 15)\"
"
```

**如果顯示 0**，照這個順序查：

1. **block 第一行是不是精確的 `English9Qs`？**（最常見，靜默失敗）
2. Console 有沒有 `Did not recognise note type`？→ 就是第 1 條
3. `data.json` 的 `File Hashes` 有沒有這個檔案？→ 有 = plugin 認為掃過了，
   清掉那一筆（`d["File Hashes"].pop(key)`）再 Scan Vault
4. Anki 在跑嗎？8765 是誰佔的？→ 用 `Get-Process anki*` + `Get-NetTCPConnection`

---

## ⚠️ 兩次真實踩坑的紀錄

**2026-10-22（S01E08）**：只寫了 14 張卡，用 `tail -3` 看驗證結果，
看到「ALL CHECKS PASSED」就當通過 —— 其實第一行是 `FAIL: got 14`。
→ **看 exit code，不看 tail。**

**2026-12-07（S01E09/E10）**：block 第一行寫成 `|English9Qs`，
30 張卡全被 plugin 靜默跳過。而 `verify_episode_cards.py` 當時用子字串檢查，
**報 ALL CHECKS PASSED**，所以第一輪完全沒抓到。
→ **驗證器的檢查方式必須跟 plugin 的解析方式一樣，否則只會給假安全感。**

---

## 相關文件

- `SCHEMA.md` — vault 結構與命名規範
- `log.md` — 每集處理紀錄 + 完整驗證輸出
- `scripts/verify_episode_cards.py` — 卡片結構驗證（check 1–6）
- `scripts/verify_quotes.py` — 引語 vs 逐字稿
- `scripts/verify_attribution.py` — 引語的說話人
- `scripts/verify_wikilinks.py` — 死連結
- skill: `media-based-language-learning` — 完整流程與 pitfall 庫
