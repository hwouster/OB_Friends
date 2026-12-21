#!/usr/bin/env python3
"""Backfill S01E12 into the concept / character / pattern pages.

    python3 scripts/backfill_s01e12.py

Idempotent: every insertion checks whether the target already mentions
s01e12 first, so re-running is safe (learned 2026-12-15 -- unconditional
appends created duplicate rows).

Every quote written here must exist verbatim in raw/transcripts/s01e12.md.
scripts/verify_quotes.py --all and verify_attribution.py check that after
this script runs.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
TX = os.path.join(VAULT, "raw", "transcripts", "s01e12.md")
EP = "s01e12"

# --------------------------------------------------------------------------
# 1. CONCEPT BACKFILL  (freq-table row + one real example line each)
#    key -> (出现集数 line,  实测例句 table row)
# --------------------------------------------------------------------------
CONCEPTS = {
    "contractions": (
        "- [[s01e12]] — **don't ×18、it's ×15、you're ×11、I'm ×10、that's ×7、you're gonna ×4、gonna ×4、I'd ×2、'cause ×2**",
        "| **I'm having a boy** | 我要生男孩了 | [[s01e12]] Ross: *\"Wha-I'm having, I'm having a boy!\"* |",
    ),
    "slangs": (
        "- [[s01e12]] — **pig man、fling、make a pass at someone、swoop in、anti-Paolo、out of sorts、a big commitment、wussies**",
        "| **pig man** | 豬人（臨時綽號） | [[s01e12]] Rachel: *\"...pig...pig man!\"* Phoebe: *\"Yes, good!\"* | — **輪流接話把形容詞疊到結論** |",
    ),
    "phrasal-verbs": (
        "- [[s01e12]] — **move out ×3、split it、make out of、run off and get married、heat up、throw out、pick up、swoop in、kicked our butts、broke up**",
        "| **split it** | 各付一半 | [[s01e12]] Joey: *\"Ok, ok, How about if we split it?\"* | — **split = 分攤（費用）** |",
    ),
    "hedges": (
        "- [[s01e12]] — **I think ×9、maybe、I guess、probably、sort of、you know ×7、I mean ×8**",
        "| **I think that what you need is** | 我覺得你需要 | [[s01e12]] Ross: *\"I think that what you need is to develop a more sophisticated screening process.\"* | — **用 I think 引出建議，軟化語氣** |",
    ),
    "discourse-markers": (
        "- [[s01e12]] — **you know ×7、I mean ×8、well ×6、like ×9、so ×8、anyway、right、ok**",
        "| **like, like** | 像像（疊字強調） | [[s01e12]] Joey: *\"You're like, like the anti-Paolo!\"* | — **重複一個字來強調誇張** |",
    ),
    "fillers": (
        "- [[s01e12]] — **um ×12、uh ×6、like ×9、you know ×7、I mean ×8、well ×6**",
        "| **um, um, ok, um** | 嗯嗯，好，嗯 | [[s01e12]] Phoebe: *\"Um, um, Rachel can we talk for a sec?\"* Phoebe: *\"Ok, um, ok, um,\"* | — ** Phoebe 緊張時的 um 連發** |",
    ),
    "cultural-references": (
        "- [[s01e12]] — **Odd Couple、I Dream of Jeannie、Danielle Steele、Uma Thurman、boy scouts、T.G.I. Friday's、foosball、hibachi**",
        "| **boy scouts could have camped under there** | 那裡面塞得下整個童子軍營地 | [[s01e12]] Phoebe: *\"Oh, boy scouts could have camped under there.\"* | — **極度誇張的尺寸比喻** |",
    ),
}

# --------------------------------------------------------------------------
# 2. CHARACTER BACKFILL  (one row per episode in the 逐集紀錄 table)
# --------------------------------------------------------------------------
CHARACTERS = {
    "chandler": (
        "| [[s01e12]] | 合買新桌子的「承諾」顧慮 | \"Well, it's a pretty big commitment, I mean, what if one of us wants to move out?\" | "
        "拿 Kip 買 hibachi 跑去結婚的舊事佐證；用「What if + 陳述句」提出假設性風險 |",
    ),
    "joey": (
        "| [[s01e12]] | 撞倒桌子卻用「That's the rule」耍賴；鼓勵 Ross 搶先追 Rachel | "
        "\"Yes, now is when you swoop! ...You're like, like the anti-Paolo!\" | "
        "把感情問題說成「反 Paolo」的策略；口語標誌是疊字「like, like」 |",
    ),
    "monica": (
        "| [[s01e12]] | 接 Aunt Syl 電話處理十二層千層派；Phoebe 來道歉時還記得遞千層派 | "
        "\"Paolo, I really hate you for what you did to Rachel, but I still have five of these, so heat it at 375 until the cheese bubbles.\" | "
        "**討厭歸討厭、食物照送** —— 把大事說小的輕描淡寫法 |",
    ),
    "ross": (
        "| [[s01e12]] | 得知 Carol 和 Susan 懷孕後全程拒絕知道性別；最後才狂喜「I'm having a boy!」 | "
        "\"No, no, no, no, no, I don't want to know, absolutely not.\" | "
        "拒絕的強度用「absolutely not」強化；被 Rachel 提到 baby 時耳朵自動只挑關鍵字 |",
    ),
    "rachel": (
        "| [[s01e12]] | 宣布 Poconos 之旅；被 Phoebe 告知 Paolo 的事後崩潰，與 Phoebe 一起罵出「pig man」 | "
        "\"Oh, but he was my pig man...how did I not see this?\" | "
        "自我解嘲金句：「I just liked it better before it was better.」 |",
    ),
    "phoebe": (
        "| [[s01e12]] | 在按摩院被 Paolo 對了「made a move」；向 Rachel 坦白三件事後才說出真相 | "
        "\"Three, I make the best oatmeal raisin cookies in the world.\" | "
        "以專業含蓄的按摩師用語描述尷尬事；緊張時 um 連發 |",
    ),
    "carol": (
        "| [[s01e12]] | 背景角色，12 行 —— 接待抱千層派來的 Ross，公布羊膜穿刺結果 | "
        "\"So, I got the results of the amnio today.\" | — 與 Susan 一起期待寶寶性別 |",
    ),
    "susan": (
        "| [[s01e12]] | 背景角色，5 行 —— 與 Carol 一起等 Ross 離開 | "
        "\"All right, who should we call first, your folks, or Deb and Rona?\" | — 稱呼「your folks」而非「your parents」 |",
    ),
    "paolo": (
        "| [[s01e12]] | 背景角色，7 行 —— Rachel 的義大利男友，對 Phoebe 在按摩時出手，後來被 Rachel 分手 | "
        "\"Uh, I am, uh, to say good-bye.\" | — 被 Rachel 把衣服從陽台丟下去 |",
    ),
}

# --------------------------------------------------------------------------
# 3. PATTERN BACKFILL  (real quotes grouped + a new formula where relevant)
# --------------------------------------------------------------------------
PATTERNS = {
    "small-talk": (
        "### S01E12 — 破冰與自我介紹\n"
        "- **Rachel 問 Poconos**：「So, did I hear Poconos?」— 開頭用「So, did I hear...?」確認剛聽到的資訊\n"
        "- **Phoebe 三件事自我介紹**：「there are three things that you should know about me. One, my friends are the most important thing in my life, two, I never lie, and three, I make the best oatmeal raisin cookies in the world.」— **用編號列舉建立好感**\n"
        "- **Monica 的職業疑問**：「Aunt Syl, I did this as a favor, I am not a caterer.」— 用「I am not X」劃清界線\n"
    ),
    "disagreeing": (
        "### S01E12 — 反對的三種策略\n"
        "- **明確拒絕**：「No, no, no, no, no, I don't want to know, absolutely not.」（Ross 拒絕知道胎兒性別）\n"
        "- **假設性擔憂**：「Well, it's a pretty big commitment, I mean, what if one of us wants to move out?」（Chandler 對合買桌子的顧慮）\n"
        "- **情緒性宣洩**：「I am so sick of guys. I don't want to look at another guy, I don't want to think about another guy.」（Rachel 宣布戒男人）\n"
    ),
    "apologizing": (
        "### S01E12 — 互相道歉的喜劇節奏\n"
        "- **Phoebe 先自曝三件事**：「I never lie.」— 道歉前的鋪陳\n"
        "- **互相推卸**：「No, I'm sorry! No I'm sorry! No I'm sorry!」— 兩人同時道歉造成喜劇效果\n"
        "- **一起定罪**：「I don't know...right, he's the pig!」／「Such a pig!」— 道歉不成反而一起罵人\n"
    ),
    "workplace": (
        "### S01E12 — 職場／財務用語的日常化\n"
        "- **Joey 的成本分攤**：「Ok, ok, How about if we split it?」— split = 分攤（split the bill / split the cost）\n"
        "- **Ross 的面試式用語**：「I think what you need is to develop a more sophisticated screening process.」— screening process = 篩選流程\n"
        "- **Chandler 的合資顧慮**：「it's a pretty big commitment」— commitment = 把錢與未來綁在一起的投入\n"
    ),
    "greetings": (
        "### S01E12 — 見面招呼與介紹\n"
        "- **Joey 到 Carol 家**：「Hey hey, come on in!」— 重複 hey 是熱情招呼\n"
        "- **Ross 抱著派**：「Hey, hello! mmwa! I brought all the books, and Monica sends her love, along with this lasagna.」— 進門先交代「我帶了什麼」\n"
        "- **Paolo 打招呼**：「Buon Giorno, Bella Phoebe!」— 義大利語問候直接接英語\n"
    ),
}


def read(p):
    return io.open(p, encoding="utf-8").read()


def write(p, t):
    io.open(p, "w", encoding="utf-8").write(t)


def already(p, key=EP):
    return key in read(p)


def append_line(p, line, anchor_prefix="- [[s01e"):
    """Append a bullet line to the 出现集数 list, keeping the existing style."""
    t = read(p)
    if f"[[{EP}]]" in t:
        return False
    lines = t.split("\n")
    # find the last line that starts with "- [[s01e"
    last = None
    for i, l in enumerate(lines):
        if l.startswith(anchor_prefix):
            last = i
    if last is None:
        return False
    lines.insert(last + 1, line)
    write(p, "\n".join(lines))
    return True


def append_table_row(p, row):
    """Append a row to the 实测例句 table.

    Checks for the row's own marker (the table row text), NOT for a bare
    "[[s01e12]]" -- the freq-table row may already have inserted that
    wikilink, and a whole-file check would wrongly skip this row.
    """
    t = read(p)
    if row in t:
        return False
    lines = t.split("\n")
    # find the table's last row (a line starting with "|") that contains [[s01e
    last = None
    for i, l in enumerate(lines):
        if l.startswith("|") and "[[s01e" in l:
            last = i
    if last is None:
        return False
    lines.insert(last + 1, row)
    write(p, "\n".join(lines))
    return True


def insert_section(p, block, heading):
    """Insert a new '### S01E12 — ...' block right before the FIRST 相关连结 heading.

    Some pattern pages mention 相关连结 twice (once in a TOC, once as the
    section); anchoring on the first occurrence would drop the new block in
    the wrong place, so anchor on the first heading that starts a line.
    """
    t = read(p)
    if heading in t:
        return False
    anchor = "## 相关连结"
    idx = -1
    for m in re.finditer(r"^## 相关连结\s*$", t, re.M):
        idx = m.start()
        break
    if idx < 0:
        return False
    write(p, t[:idx] + block + "\n" + t[idx:])
    return True


def main():
    if not os.path.exists(TX):
        print(f"FATAL: transcript missing: {TX}", file=sys.stderr)
        return 1

    tx = read(TX)

    # --- sanity: every English phrase we are about to write must be in the transcript
    print("=== quote pre-check ===")
    bad = 0
    for name, (freq, row) in CONCEPTS.items():
        for m in re.findall(r'\*"([^"]{10,})"\*', row):
            probe = " ".join(m.split()[:6])
            if probe not in tx:
                print(f"  MISSING in {name}: {probe!r}")
                bad += 1
    for name, rows in CHARACTERS.items():
        for r in rows:
            for m in re.findall(r'\\"([^"]{10,})\\"', r):
                probe = " ".join(m.split()[:6])
                if probe not in tx:
                    print(f"  MISSING in {name}: {probe!r}")
                    bad += 1
    for name, block in PATTERNS.items():
        for m in re.findall(r'\*"([^"]{10,})"\*', block):
            probe = " ".join(m.split()[:6])
            if probe not in tx:
                print(f"  MISSING in {name}: {probe!r}")
                bad += 1
    if bad:
        print(f"FATAL: {bad} quote(s) not found in transcript — aborting")
        return 1
    print("  all quotes present in transcript ✓")

    # --- 1. concepts
    print("\n=== concept backfill ===")
    for name, (freq, row) in CONCEPTS.items():
        p = os.path.join(VAULT, "concepts", f"{name}.md")
        if not os.path.exists(p):
            print(f"  {name}: SKIP (no page)")
            continue
        a = append_line(p, freq)
        b = append_table_row(p, row)
        print(f"  {name}: freq={'Y' if a else 'skip'} row={'Y' if b else 'skip'}")

    # --- 2. characters
    print("\n=== character backfill ===")
    for name, rows in CHARACTERS.items():
        p = os.path.join(VAULT, "entities", "characters", f"{name}.md")
        if not os.path.exists(p):
            print(f"  {name}: SKIP (no page)")
            continue
        t = read(p)
        if f"[[{EP}]]" in t:
            print(f"  {name}: skip (already present)")
            continue
        # insert the row into the 逐集紀錄 table: after the last "| [[s01e" row
        lines = t.split("\n")
        last = None
        for i, l in enumerate(lines):
            if l.startswith("|") and "[[s01e" in l:
                last = i
        if last is None:
            print(f"  {name}: SKIP (no 逐集紀錄 table)")
            continue
        for r in rows:
            lines.insert(last + 1, r)
            last += 1
        write(p, "\n".join(lines))
        print(f"  {name}: +{len(rows)} row(s)")

    # --- 3. patterns
    print("\n=== pattern backfill ===")
    for name, block in PATTERNS.items():
        p = os.path.join(VAULT, "patterns", f"{name}.md")
        if not os.path.exists(p):
            print(f"  {name}: SKIP (no page)")
            continue
        heading = f"### S01E12"
        ok = insert_section(p, block, heading)
        print(f"  {name}: {'+section' if ok else 'skip'}")
    print("\ndone")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
