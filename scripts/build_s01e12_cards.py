#!/usr/bin/env python3
"""Generate episodes/s01e12.md for Friends S01E12 - The One With the Dozen Lasagnas.

Content is held as DATA below; this script only emits the markdown.
Re-run after any format change -- the output is idempotent.

    python3 scripts/build_s01e12_cards.py

Mirrors the structure of build_s01e11_cards.py exactly:
  * first line of every block is exactly "English9Qs"
  * inline Q2 group uses "▸ Q2:" / "↳ A2:" so they are NOT parsed as real fields
  * "Tags:" is the LAST line before END
  * ZERO <!--ID: --> comments (the plugin injects those itself)

Every quote is verbatim from raw/transcripts/s01e12.md — verified by
scripts/verify_quotes.py --all --glob "episodes/s01e12.md".
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
OUT = os.path.join(VAULT, "episodes", "s01e12.md")

NOTE_TYPE = "English9Qs"
TAGS = "Friends::S01E12 Obsidian_to_Anki"

# --------------------------------------------------------------------------
# CARDS  (Pattern C: 3 storylines x 5)
# --------------------------------------------------------------------------
CARDS = [
    # ---- Storyline 1: Rachel & Paolo / the Poconos trip (5) ----
    dict(
        slug="we-are-way-past-the-fling-thing",
        title='Friends S01E12 - "we are way past the fling thing"',
        topic="S01E12 Daily",
        difficulty="B1",
        pronunciation="/wiː ər weɪ pæst ðə flɪŋ θɪŋ/",
        content=(
            "「we are way past the fling thing」= 我們早就已經過了「一時風流」這個階段。\n\n"
            "**「way past + 名詞」= 早就遠遠超過某個階段**，語氣比普通的 past 強很多。"
            "Rachel 說這句時是在向朋友們宣告：我跟 Paolo 是認真的，不是玩玩。\n\n"
            "**「fling」= 短暫的、不認真的戀情／一時風流**，常跟 one-night stand、"
            "a casual thing 一起用。Ross 用同一個字來描述自己：「Wasn't this supposed to be "
            "just a fling, huh?」—— 兩人用同一個詞、講相反的話，是全劇最妙的對照。"
        ),
        example=(
            "Rachel：「I mean, we are way past the fling thing, I mean, I am feeling things that I've only "
            "read about in Danielle Steele books, you know?」Ross：「Wasn't this supposed to be just a fling, "
            "huh? Shouldn't it be... (makes flinging motions with hands) flung by now?」"
        ),
        q1="Rachel 用什麼話說明她和 Paolo 的關係已經超越「玩玩」？",
        a1=(
            "「I mean, we are way past the fling thing, I mean, I am feeling things that I've only read about "
            "in Danielle Steele books.」— [Rachel 在 Monica 和 Rachel's 家裡跟 Phoebe 說時]"
        ),
        a1_syn=(
            "It's way past a fling now.（更短）／We're totally serious.（口語直接版）"
        ),
        a1_ant="It's just a fling. We probably won't even see each other again.（就只是玩玩而已）",
        q2="用「way past + 名詞」表達「早就過了某階段」",
        a2=(
            "'I mean, we are way past the fling thing.'（我���早就已經過了「一時風流」這個階段）"
            "— [Rachel 在家裡跟 Phoebe 說時]"
        ),
        a2_syn="We're way past the casual stage.（口語簡化）／This isn't a fling anymore.（更短）",
        a2_ant="We're still in the fling phase.（還在玩玩階段）",
    ),
    dict(
        slug="paolo-made-a-pass-at-me",
        title='Friends S01E12 - "Paolo made a pass at me"',
        topic="S01E12 Daily",
        difficulty="B1",
        pronunciation="/paːloʊ meɪd ə pæs æt miː/",
        content=(
            "「Paolo made a pass at me」= Paolo 對我有非分之想／他勾搭我。\n\n"
            "**「make a pass at someone」= 對某人出手、勾搭**，用被動語氣「he made a pass at me」"
            "是英語裡描述這類事最常用、也最不露骨的说法。\n\n"
            "**這句是全劇的關鍵台詞** —— Phoebe 說出它的瞬間，觀眾立刻明白 Paolo 做了什麼，"
            "而 Rachel 還不知道。Phoebe 用了 \"made a pass at me\" 而不是更露骨的說法，"
            "正好呼應她按摩師的身分（用專業但含蓄的語言描述）。\n\n"
            "**同義說法**：hit on me（更口語）／come on to me（搭訕）／make a move on me（明確）"
        ),
        example=(
            "Phoebe：「Well, he made a move on me.」Monica：「Well, what happened?」"
            "Phoebe：「Well, he came in for a massage, and everything was fine until.」"
        ),
        q1="Phoebe 用什麼說法告訴大家 Paolo 對她出手了？",
        a1=(
            "「Well, he made a move on me.」— [Phoebe 在 Central Perk 對 Monica 和 Rachel 說時]"
        ),
        a1_syn="He hit on me.（更口語）／He came on to me.（更委婉）",
        a1_ant="We had a nice, professional massage.（我們只是正規按摩而已）",
        q2="用「make a pass at + 人」表達「對某人有非分之想」",
        a2=(
            "'Paolo made a pass at me.'（Paolo 對我有非分之想）"
            "— [Phoebe 在 Monica 和 Rachel's 對 Rachel 坦白時]"
        ),
        a2_syn="He hit on me during the massage.（補充情境）",
        a2_ant="He was very professional with me.（他對我非常專業）",
    ),
    dict(
        slug="the-first-weekend-away-together",
        title='Friends S01E12 - "first weekend away together"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/fɜːst ˈwiːkend əˈweɪ təˈɡeðər/",
        content=(
            "「first weekend away together」= 第一次一起外宿。\n\n"
            "**「get away」= 外出、到別處過夜／度假**，away 在這裡是「離開家」的意思。"
            "「a weekend away」是很地道的說法，中文常翻成「出去過夜」但語感更輕鬆。\n\n"
            "**「together」放在 away 後面**：「a weekend away together」比「together away」自然。"
            "同理 \"a night away\"（過夜）、\"a day away\"（外出一天）都是固定搭配。\n\n"
            "Phoebe 說這句時的高興是刻意的 —— 因為她正打算破壞這趟旅行。"
        ),
        example=(
            "Monica：「So, did I hear Poconos?」Rachel：「Yes, my sister's giving us her place for the weekend.」"
            "Phoebe：「Woo-hoo, first weekend away together!」Monica：「Yeah, that's a big step.」"
        ),
        q1="Rachel 的妹妹提供哪裡給她和 Paolo 度過週末？",
        a1=(
            "「Yes, my sister's giving us her place for the weekend.」— [Rachel 在 Monica 和 Rachel's 廚房回答 Monica 時]"
        ),
        a1_syn="My sister let us borrow her place this weekend.（換說法）",
        a1_ant="We're staying in a hotel.（我們住旅館）",
        q2="用「a weekend away together」表達「一起出去過夜」",
        a2=(
            "'Woo-hoo, first weekend away together!'（哇——第一次一起外宿！）"
            "— [Phoebe 在 Monica 和 Rachel's 廚房裡開心地說時]"
        ),
        a2_syn="Our first trip away together!（換說法）",
        a2_ant="We just stayed in and watched TV.（我們待在家看電視）",
    ),
    dict(
        slug="such-a-pig",
        title='Friends S01E12 - "such a pig"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/sʌtʃ ə pɪɡ/",
        content=(
            "「such a pig」= 真是個豬／真是個爛人。\n\n"
            "**「such a + 名詞」= 真是個…（ 加强负面评价）**，是英语里非常口语、非常情绪化的说法。"
            "Rachel 和 Phoebe 一起骂 Paolo 时用了好几次，还升级成 \"pig man\"（豬人）。\n\n"
            "**注意 such 的位置**：such 只能放在 **a/an + 名詞** 前面，"
            "不能说 \"such pig\"。而且 such 后面接的名词通常是负面评价的（pig / idiot / jerk）。\n\n"
            "**這是本集最有喜劇效果的段落**：Rachel 和 Phoebe 互相道歉又互相指責，"
            "最後一起罵出 \"pig man\"， Phoebe 還開心地說 \"Yes, good!\"。"
        ),
        example=(
            "Rachel：「I don't know...right, he's the pig!」Phoebe：「Such a pig!」"
            "Rachel：「Oh, God, he's such a pig,」Phoebe：「Oh he's like a...」Rachel：「He's like a big disgusting...」"
            "Phoebe：「...like a...」Rachel：「...pig...pig man!」Phoebe：「Yes, good!」"
        ),
        q1="Rachel 和 Phoebe 一起用什麼詞罵 Paolo？",
        a1=(
            "「I don't know...right, he's the pig!」Phoebe：「Such a pig!」"
            "— [Rachel 和 Phoebe 在 Monica 和 Rachel's 客廳互相指責時]"
        ),
        a1_syn="He's such a jerk.（更常見）／What a pig.（換句型）",
        a1_ant="He's a sweetheart.（他是個貼心的人）",
        q2="用「such a + 名詞」表達「真是個…」的強烈貶意",
        a2=(
            "'He's such a pig.'（他真是個豬／爛人）— [Rachel 和 Phoebe 一起罵 Paolo 時]"
        ),
        a2_syn="He's such a creep.（更現代的說法）／What a pig.（換句型）",
        a2_ant="He's such a gentleman.（他真是個紳士）",
    ),
    dict(
        slug="a-more-sophisticated-screening-process",
        title='Friends S01E12 - "a more sophisticated screening process"',
        topic="S01E12 Daily",
        difficulty="C1",
        pronunciation="/ə mɔːr səˈfɪstɪkeɪtɪd ˈskriːnɪŋ ˈprɑːses/",
        content=(
            "「a more sophisticated screening process」= 一套更精密的篩選流程。\n\n"
            "**「screening process」= 篩選流程**，原指機場安檢、公司面試的篩選；"
            "Ross 用它來講「挑對象的標準」，是很典型的把職場用語移用到感情上的幽默。\n\n"
            "**「sophisticated」= 精密的、成熟老練的**，形容 process 是指流程設計得更細緻，"
            "不是指人比較複雜。注意發音：sophisticated 的 ph 讀 /f/。\n\n"
            "**「swearing off guys altogether」= 從此再也不碰男人**，"
            "Rachel 說 \"I am so sick of guys\"。**swear off + 名詞** 是固定片語，"
            "意思是「發誓戒掉某東西」（還有 \"swear off smoking\"）。"
        ),
        example=(
            "Ross：「See, Rach, uh, see, I don't think that swearing off guys altogether is the answer. I really don't. "
            "I think that what you need is to develop a more sophisticated screening process.」"
        ),
        q1="Ross 建議 Rachel 用什麼方式取代「再也不碰男人」？",
        a1=(
            "「I think that what you need is to develop a more sophisticated screening process.」"
            "— [Ross 在 Monica 和 Rachel's 客廳對 Rachel 說時]"
        ),
        a1_syn="You need better standards.（更口語）／You should do more research.（換說法）",
        a1_ant="You should never date again.（你再也不該交往了）",
        q2="用「develop a more sophisticated screening process」表達「建立更嚴謹的篩選標準」",
        a2=(
            "'I think what you need is to develop a more sophisticated screening process.'"
            "（我覺得你需要一套更精密的篩選流程）— [Ross 對 Rachel 勸告時]"
        ),
        a2_syn="You need to raise the bar.（更口語）／Set higher standards for yourself.（換說法）",
        a2_ant="Just go for anyone.（隨便找個人就行）",
    ),
    # ---- Storyline 2: Ross / Carol & Susan / the baby (5) ----
    dict(
        slug="i-dont-want-to-know-absolutely-not",
        title='Friends S01E12 - "I don\'t want to know, absolutely not"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/aɪ dəʊnt wɑːnt tə nəʊ ˈæbsəluːtli nɒt/",
        content=(
            "「I don't want to know, absolutely not.」= 我不要知道，絕對不要。\n\n"
            "**「I don't want to know」= 我不想知道**，是拒絕接收某個消息的固定說法。"
            "Ross 得知 Carol 和 Susan 懷孕的性別後，全程拼命拒絕知道 —— 這是全劇最長的笑點之一。\n\n"
            "**「absolutely not」= 絕對不要／絕對不行**，語氣比 \"no\" 強很多，"
            "常常用來加強拒絕的決心（也常用於邀請的婉拒：「Would you like to join us? — Absolutely not.」）\n\n"
            "**他後來還用對講機補一句** \"Uh, never mind, I don't want to know.\" —— "
            "已經走到門外了還在拒絕，是全劇最喜感的收尾之一。"
        ),
        example=(
            "Ross：「No, no, no, no, no, I don't want to know, absolutely not. I think, you know, I should know "
            "until you look down there, and say, oop, there it is! (pauses) Or isn't...」"
            "Ross：(on intercom)「Uh, never mind, I don't want to know.」"
        ),
        q1="Carol 問 Ross 想不想知道寶寶的性別時，他怎麼回答？",
        a1=(
            "「No, no, no, no, no, I don't want to know, absolutely not.」"
            "— [Ross 在 Carol 和 Susan 的家裡得知檢查結果後]"
        ),
        a1_syn="No way. I don't want to know.（更口語）／Better not tell me.（換說法）",
        a1_ant="Of course I want to know! Tell me everything.（我當然想知道！全部告訴我）",
        q2="用「I don't want to know, absolutely not」強化拒絕",
        a2=(
            "'No, no, no, I don't want to know, absolutely not.'（不，我不要知道，絕對不要）"
            "— [Ross 在 Carol 家裡連續拒絕時]"
        ),
        a2_syn="Absolutely not. I'd rather be surprised.（更自然）",
        a2_ant="Tell me right now! I'm dying to know.（快告訴我！我快好奇死了）",
    ),
    dict(
        slug="he-made-a-move-on-me-pig-man",
        title='Friends S01E12 - "pig man"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/pɪɡ mæn/",
        content=(
            "「pig man」= 豬人。\n\n"
            "**「pig」在這裡是「卑鄙小人、討厭鬼」的用法**，加上 man 組成一個臨時造的綽號 —— "
            "Rachel 和 Phoebe 輪流把形容詞堆上去，最後定格在 \"pig man\"。\n\n"
            "**這種「疊加形容詞最後收斂成一個詞」的節奏是英語喜劇的經典手法**，"
            "先用 \"he's like a...\" 留懸念、互相接話，最後一起喊出結論。\n\n"
            "**注意 pig 的雙關**：同一集裡 Joey 說 placenta 的民間吃法時也用了 edible 這類輕鬆的食譜話題，"
            "所以 \"pig\" 在本集的語域其實一直在豬肉和豬皮之間跳動。"
        ),
        example=(
            "Rachel：「He's like a big disgusting...」Phoebe：「...like a...」Rachel：「...pig...pig man!」"
            "Phoebe：「Yes, good!」"
        ),
        q1="Rachel 和 Phoebe 最後一起替 Paolo 起了什麼綽號？",
        a1=(
            "「...pig...pig man!」Phoebe：「Yes, good!」— [Rachel 和 Phoebe 在 Monica 和 Rachel's 客廳一起罵 Paolo 時]"
        ),
        a1_syn="He's a pig.（去掉 man）／Total jerk.（換說法）",
        a1_ant="He's a good man.（他是個好男人）",
        q2="用「pig man」這類疊加式綽號貶低一個人",
        a2=(
            "'...pig...pig man!'（……豬人！）— [Rachel 和 Phoebe 一起把話接下去時]"
        ),
        a2_syn="He's a total pig.（完整句）／What a pig.（換句型）",
        a2_ant="He's a gentleman.（他真是個紳士）",
    ),
    dict(
        slug="youre-like-the-anti-paolo",
        title='Friends S01E12 - "You\'re like, like the anti-Paolo"',
        topic="S01E12 Daily",
        difficulty="B2",
        pronunciation="/jʊər laɪk ði ˈænti paːloʊ/",
        content=(
            "「You're like, like the anti-Paolo」= 你簡直就是 Paolo 的反面。\n\n"
            "**「anti- + 人名」= 與某人完全相反的存在**，是英語裡很有趣的構詞法。"
            "Joey 叫 Ross 當 Paolo 的反面（Paolo 是花言巧語的渣男，Ross 是笨拙老實的好人）。\n\n"
            "**anti- 這個前綴用於人名時，意思不是「反對他」，而是「跟他相反的那種人」**。"
            "同類用法：anti-Christ、anti-hero。\n\n"
            "**注意同句前面的「swoop in」**：這是本集另一個重點用語 —— "
            "**swoop in = 趁機撲上去、搶先行動**（字面是「燕子俯衝而進」）。"
            "Joey 說 \"now is when you swoop\" 是在教 Ross 把握時機追 Rachel。"
        ),
        example=(
            "Joey：「Yes, now is when you swoop! You gotta make sure that when Paolo walks out of there, the first guy "
            "Rachel sees is you. She's gotta know that you're everything he's not! You're like, like the anti-Paolo!」"
        ),
        q1="Joey 用什麼說法形容 Ross 應該趁機把握 Rachel？",
        a1=(
            "「Yes, now is when you swoop! ...She's gotta know that you're everything he's not! "
            "You're like, like the anti-Paolo!」— [Joey 在 Chandler 和 Joey's 對 Ross 說時]"
        ),
        a1_syn="Now's your chance! Go for it!（更口語）／This is your moment.（換說法）",
        a1_ant="Wait until things settle down.（等事情平息再說）",
        q2="用「anti- + 人名」表達「與某人完全相反的人」",
        a2=(
            "'You're like, like the anti-Paolo!'（你簡直就是 Paolo 的反面）— [Joey 鼓勵 Ross 時]"
        ),
        a2_syn="You're the opposite of him in every way.（更完整）／You're nothing like him.（更短）",
        a2_ant="You're exactly like him.（你跟他一模一樣）",
    ),
    dict(
        slug="you-deserve-so-much-better-than-him",
        title='Friends S01E12 - "you deserve so much better than him"',
        topic="S01E12 Daily",
        difficulty="B1",
        pronunciation="/juː dɪˈzɜːv soʊ mʌtʃ ˈbetər ðæn ɪm/",
        content=(
            "「You deserve so much better than him」= 你值得比他好得多的對象。\n\n"
            "**「deserve + 名詞」= 值得、配得上**，後面接的就是「你該得到的東西」。"
            "這是安慰失戀者最標準的英文句型，Ross 在 Rachel 陽台上對她說的。\n\n"
            "**「a guy who knows what he has when he has you」= 一個懂得珍惜你的人** —— "
            "這句是全劇最動人的告白之一。**「know what he has when he has you」** "
            "字面是「當他擁有你時，他知道自己擁有的是什麼」，也就是「懂得珍惜」。\n\n"
            "**比較級 so much better 用在 good/well 這類形容詞前**：so much better than him（比他好太多）。"
        ),
        example=(
            "Ross：「Come here. (he hugs Rachel) Listen, you deserve so much better than him...you know, I mean, you, "
            "you, you should be with a guy who knows what he has when he has you.」"
        ),
        q1="Ross 用什麼話安慰剛失戀的 Rachel？",
        a1=(
            "「You deserve so much better than him... you should be with a guy who knows what he has when he has you.」"
            "— [Ross 從窗戶爬進陽台抱住 Rachel 時]"
        ),
        a1_syn="You can do so much better.（更口語）／You deserve someone who treats you right.（換說法）",
        a1_ant="He was good for you in his own way.（他有他的好處）",
        q2="用「You deserve so much better than + 人」安慰失戀的人",
        a2=(
            "'You deserve so much better than him.'（你值得比他好得多的對象）"
            "— [Ross 在陽台上安慰 Rachel 時]"
        ),
        a2_syn="You deserve someone way better.（更口語）／You can find someone great.（換說法）",
        a2_ant="He's not good enough for you.（他配不上你）",
    ),
    dict(
        slug="im-having-a-boy",
        title='Friends S01E12 - "I\'m having a boy"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/aɪm ˈhævɪŋ ə bɔɪ/",
        content=(
            "「I'm having a boy」= 我（要）生一個男孩。\n\n"
            "**這句的妙處在於語氣的升級**：Rachel 明明是在拒絕 Ross（\"No, I know, I know, and I'm sure your "
            "little boy is not going to grow up to be one.\"），Ross 卻只聽到 \"boy\" 一個字就崩潰 —— "
            "\"I'm having a boy! Oh, I'm having a boy!\"。全場最後一起喊 \"Yes, you're having a boy!\" "
            "是全劇最歡樂的剪輯。\n\n"
            "**「I'm having a boy」用現在進行式**，英文裡說孕婦懷的是男孩就是用這個。"
            "**「a boy」不加冠詞也不加 any**，因為這裡已經指定性別了。\n\n"
            "**口語中的自我修正**：Ross 結尾說 \"I'm having a son.\" —— boy 和 son 在這裡是同義的，"
            "但 son 比較正式一點。"
        ),
        example=(
            "Ross：「Wha-I'm having, I'm having a boy! (babbling) Huh, am I having a boy?」"
            "Girls：「Yes, you're having a boy!」Ross：「I'm having a boy! Oh, I'm having a boy!」"
        ),
        q1="Rachel 提到寶寶是男生時，Ross 立刻做了什麼反應？",
        a1=(
            "「Wha-I'm having, I'm having a boy! (babbling) Huh, am I having a boy?」"
            "— [Ross 在 Monica 和 Rachel's 客廳聽到 Rachel 提到 baby 後]"
        ),
        a1_syn="A boy! I'm having a boy!（重複強調）／Wait, what? A boy?（先確認）",
        a1_ant="Wait, what did you say?（你說什麼？）",
        q2="用「I'm having a + boy/girl」宣布胎兒性別",
        a2=(
            "'I'm having a boy! Oh, I'm having a boy!'（我要生男孩了！）"
            "— [Ross 在 Monica 和 Rachel's 客廳興奮地說時]"
        ),
        a2_syn="We're having a boy!（更口語）／It's a boy!（更簡短）",
        a2_ant="We're having a girl.（是女生）",
    ),
    # ---- Storyline 3: Chandler & Joey / Phoebe / the table (5) ----
    dict(
        slug="how-about-if-we-split-it",
        title='Friends S01E12 - "How about if we split it?"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/haʊ əˈbaʊt ɪf wiː splɪt ɪt/",
        content=(
            "「How about if we split it?」= 我們各付一半如何？\n\n"
            "**「How about...」是英語裡最萬用的提議句型** —— 用來提出一個想法讓對方回應，"
            "語氣比 \"Do you want to...\" 更自然、壓力更小。\n\n"
            "**「split it」= 分攤（費用）**，split 是口語中最常用的「分攤」動詞"
            "（split the bill / split the cost / split it fifty-fifty）。\n\n"
            "**「if we + 動詞原形」是 How about 後接子句的標準寫法**："
            "How about if we split it? / How about if we get a pizza? —— "
            "注意這裡用**虛擬語氣的 if**，不用祈使句。"
        ),
        example=(
            "Chandler：「Ok, so it's just because it was my table, I have to buy a new one?」"
            "Joey：「That's the rule.」Chandler：「What rule? There's no rule, if anything, you owe me a table!」"
            "Joey：「Ok, ok, How about if we split it?」Chandler：「What do you mean, like, buy it together?」"
        ),
        q1="Joey 提出什麼方案解決新桌子的費用問題？",
        a1=(
            "「Ok, ok, How about if we split it?」— [Joey 在 Chandler 和 Joey's 提議一起買新桌子時]"
        ),
        a1_syn="What if we just split the cost?（更完整）／We could go half and half.（口語）",
        a1_ant="You broke it, so you pay for it.（你弄壞的，所以你付錢）",
        q2="用「How about if we + V」提出一個提議",
        a2=(
            "'Ok, ok, How about if we split it?'（好啦好啦，我們各付一半如何？）"
            "— [Joey 提出一起買新桌子時]"
        ),
        a2_syn="How about we just go halves?（更口語）／What if we took turns paying?（換說法）",
        a2_ant="Forget it, I'm buying it alone.（算了，我一個人買）",
    ),
    dict(
        slug="what-if-one-of-us-wants-to-move-out",
        title='Friends S01E12 - "what if one of us wants to move out"',
        topic="S01E12 Daily",
        difficulty="B2",
        pronunciation="/wɒt ɪf wʌn əv ʌs wɑːnts tə muːv aʊt/",
        content=(
            "「What if one of us wants to move out?」= 萬一其中一個人想搬出去呢？\n\n"
            "**「What if + 陳述語氣」用來提出假設性的擔憂**，是英語裡討論風險的標準句型"
            "（What if it rains? / What if she says no?）。\n\n"
            "**這句是 Chandler 對「合買一張桌子」這件事的真正顧慮** —— 他擔心的不是錢，"
            "而是「一起承擔一件東西」背後代表的是長期的綁定。他講到前室友 Kip 時說 "
            "\"we bought a hibachi together, and then he ran off and got married, and things got pretty ugly.\"，"
            "用一個真實的失敗經歷來支撐自己的顧慮。\n\n"
            "**「it's a pretty big commitment」= 這是個不小的承諾／很大的投入** —— "
            "commitment 在這裡指「把錢和未來綁在一起」。"
        ),
        example=(
            "Chandler：「Well, it's a pretty big commitment, I mean, what if one of us wants to move out?」"
            "Joey：「Why, are you moving out?」Chandler：「I'm not moving out.」"
            "Joey：「You'd tell me if you were moving out right」"
        ),
        q1="Chandler 對「一起買桌子」這件事的主要顧慮是什麼？",
        a1=(
            "「Well, it's a pretty big commitment, I mean, what if one of us wants to move out?」"
            "— [Chandler 在 Chandler 和 Joey's 客廳跟 Joey 商量時]"
        ),
        a1_syn="What if one of us changes our mind later?（換說法）／It's a big deal to me.（更直接）",
        a1_ant="It's just a table. No big deal.（就一張桌子而已，沒什麼大不了的）",
        q2="用「What if + 陳述語氣」提出一個假設性的風險",
        a2=(
            "'What if one of us wants to move out?'（萬一其中一個人想搬出去呢？）"
            "— [Chandler 擔心共同承擔時]"
        ),
        a2_syn="What if one of us changes our mind?（換說法）／What if we fall out?（更簡短）",
        a2_ant="What if we get a bigger place?（要是我們換更大的地方呢？）",
    ),
    dict(
        slug="its-your-moral-obligation",
        title='Friends S01E12 - "it\'s your moral obligation"',
        topic="S01E12 Daily",
        difficulty="B2",
        pronunciation="/ɪts jɔːr məˈræl ɒblɪˈɡeɪʃən/",
        content=(
            "「it's your moral obligation」= 這是你的道德責任。\n\n"
            "**「moral obligation」= 道德義務／道德責任**，obligate 是「有義務做某事」的動詞。"
            "Ross 逼 Phoebe 去跟 Rachel 坦白時用了這個極為正式的說法 —— 明明只是朋友之間的閒聊，"
            "他卻用得像在講法律條款，是本集的笑點之一。\n\n"
            "**「as a friend, as a woman」= 作為朋友，作为一个女人** —— "
            "**as + 身份** 是用來列舉理由的標準結構（As your mother, I'd have to tell you. / As an employee, I'd rather not.）。\n\n"
            "**「I think it's a feminist issue」= 我覺得這是個女性主義議題** —— "
            "Ross 把八卦提升到政治層面，是他的招牌喜劇手法。"
        ),
        example=(
            "Ross：「You have to tell her! You have to tell her! It's your moral obligation, as a friend, as a woman, "
            "I think it's a feminist issue! Guys? Guys? (waiting for guys to chime in)」"
        ),
        q1="Ross 用什麼理由逼 Phoebe 去跟 Rachel 坦白 Paolo 的事？",
        a1=(
            "「You have to tell her! It's your moral obligation, as a friend, as a woman, I think it's a feminist issue!」"
            "— [Ross 在 Central Perk 對 Phoebe 說時]"
        ),
        a1_syn="You have to tell her. It's the right thing to do.（更口語）／You owe it to her.（換說法）",
        a1_ant="It's not really any of your business.（那其實不關你的事）",
        q2="用「It's your moral obligation」把一件私事說成道德責任",
        a2=(
            "'It's your moral obligation, as a friend, as a woman.'（作為朋友、作为一个女人，"
            "這是你的道德責任）— [Ross 在 Central Perk 勸 Phoebe 時]"
        ),
        a2_syn="You have a responsibility to tell her.（更平實）／It's only the right thing to do.（換說法）",
        a2_ant="You're not obliged to tell her anything.（你沒有義務告訴她任何事）",
    ),
    dict(
        slug="the-best-oatmeal-raisin-cookies-in-the-world",
        title='Friends S01E12 - "the best oatmeal raisin cookies in the world"',
        topic="S01E12 Daily",
        difficulty="A2",
        pronunciation="/ðə best ˈoʊtmɪl ˈreɪzɪn ˈkʊkiz ɪn ðə wɜːrld/",
        content=(
            "「the best oatmeal raisin cookies in the world」= 世界上最好吃的燕麥葡萄乾餅乾。\n\n"
            "**「the best + 名詞 + in the world」是「最…的」最高級加強版**，"
            "比單純的 \"the best cookies\" 更有戲劇性。\n\n"
            "**「oatmeal raisin」= 燕麥葡萄乾**，美式英语的基礎Cookies；"
            "這是 Phoebe 自我介紹的三件事之一（朋友最重要、從不說謊、會做世界上最好吃的餅乾）。\n\n"
            "**注意 \"I don't think it's fair to the other cookies\"** —— "
            "**「be fair to + 人」= 對某人公平**，這裡故意用擬人化的幽默"
            "（不常做是因為對其他餅乾不公平），是 Phoebe 式的冷面笑點。"
        ),
        example=(
            "Phoebe：「Ok, um, (clears throat) we haven't known each other for that long a time, and, um, there are "
            "three things that you should know about me. One, my friends are the most important thing in my life, "
            "two, I never lie, and three, I make the best oatmeal raisin cookies in the world.」"
        ),
        q1="Phoebe 自我介紹時說自己的餅乾有多好？",
        a1=(
            "「Three, I make the best oatmeal raisin cookies in the world.」"
            "— [Phoebe 在 Monica 和 Rachel's 客廳向 Rachel 自我介紹時]"
        ),
        a1_syn="My oatmeal raisin cookies are the best.（換句型）／Nobody makes them better.（更強）",
        a1_ant="I'm not much of a baker.（我不怎麼會做烘焙）",
        q2="用「the best + 名詞 + in the world」強調某樣東西最好",
        a2=(
            "'I make the best oatmeal raisin cookies in the world.'（我做的燕麥葡萄乾餅乾是全世界最好吃的）"
            "— [Phoebe 在 Monica 和 Rachel's 自我介紹時]"
        ),
        a2_syn="They're the best cookies in the world.（更短）／Nobody does oatmeal raisin better.（換說法）",
        a2_ant="I burn them every time.（我每次都烤焦）",
    ),
    dict(
        slug="big-red-insects-suggest-fine-dining",
        title='Friends S01E12 - "big red insects suggest fine dining"',
        topic="S01E12 Daily",
        difficulty="C1",
        pronunciation="/bɪɡ rɛd ˈɪnsɛkts səˈɡest faɪn daɪnɪŋ/",
        content=(
            "「big red insects suggest fine dining」= 大紅蟲暗示著高級餐飲。\n\n"
            "**「suggest + 名詞 = 暗示、表明」**，這是正式寫作用的動詞，"
            "口語常用 「That doesn't suggest a great meal.」（那看起來不像是頓好飯）。\n\n"
            "**「fine dining」= 高級餐飲／精緻料理**，是固定搭配，"
            "指的是那些擺盤講究、用餐巾刀切牛排的餐廳。\n\n"
            "**這句是 Chandler 的乾式幽默**：Joey 想選一張有ladybug（瓢蟲）裝飾的桌子，"
            "Chandler 吐槽「so, forget about the birds, but big red insects suggest fine dining!」。"
            "**英文的笑點常用這種一本正經地接 absurd 的結構** —— 認真地誇一張有蟲子的桌子很特別。"
        ),
        example=(
            "Joey：「All right, how about the ladybugs?」Chandler：「Oh, so, forget about the birds, but big red "
            "insects suggest fine dining!」Joey：「Fine, you want to get the birds, get the birds!」"
        ),
        q1="Chandler 怎麼吐槽 Joey 想選的 ladybug 桌子？",
        a1=(
            "「Oh, so, forget about the birds, but big red insects suggest fine dining!」"
            "— [Chandler 在 The Table Store 看桌子時對 Joey 說]"
        ),
        a1_syn="Ladybugs don't scream fine dining.（換說法）／That's not what I'd call elegant.（更直接）",
        a1_ant="The ladybugs are a nice touch.（那些瓢蟲是個不錯的點綴）",
        q2="用「X suggest + 名詞」表達「X 暗示著某種感覺／品質」",
        a2=(
            "'Big red insects suggest fine dining.'（大紅蟲暗示著高級餐飲）"
            "— [Chandler 在 The Table Store 的乾式吐槽]"
        ),
        a2_syn="That really says fine dining to me.（換說法）／Nothing about that looks elegant.（更直接）",
        a2_ant="That looks like a perfectly normal table.（那看起來就是張普通的桌子）",
    ),
]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def esc_field(s: str) -> str:
    """Escape a field value so it can never be mistaken for another field.

    Uses a full-width colon for any embedded ': ' so the plugin's
    field-parsing regex can never split on it.
    """
    return s.replace(": ", "： ").replace(":\n", "：\n")


def build_card(c: dict) -> str:
    L = []
    L.append("START")
    L.append(NOTE_TYPE)                       # exact note-type name, line 2
    L.append(f"title: {c['title']}")
    L.append(f"topic: {c['topic']}")
    L.append(f"difficulty: {c['difficulty']}")
    L.append(f"pronunciation: {c['pronunciation']}")
    L.append(f"content: {esc_field(c['content'])}")
    L.append(f"example: {esc_field(c['example'])}")
    L.append("Context:")
    L.append("Obsidian Link:")
    L.append(f"Q1: {esc_field(c['q1'])}")
    L.append(f"A1: {esc_field(c['a1'])}")
    L.append(f"💡 同义: {esc_field(c['a1_syn'])}")
    L.append(f"⚠️ 反义: {esc_field(c['a1_ant'])}")
    # inline Q2 group -- use ▸ / ↳ so they are NOT parsed as real fields
    L.append(f"▸ Q2: {esc_field(c['q2'])}")
    L.append(f"↳ A2: {esc_field(c['a2'])}")
    L.append(f"💡 同义: {esc_field(c['a2_syn'])}")
    L.append(f"⚠️ 反义: {esc_field(c['a2_ant'])}")
    L.append(f"t1: {c['slug']}")
    L.append(f"Tags: {TAGS}")
    L.append("END")
    return "\n".join(L)


PAGE_TEMPLATE = """---
title: S01E12 - The One With the Dozen Lasagnas
season: 1
episode: 12
created: 2026-12-21
updated: 2026-12-21
type: episode
tags: [episode, s01, friends, finale, lasagna, pregnancy, breakup, foosball, romance]
characters: [chandler, joey, monica, ross, rachel, phoebe, carol, susan, paolo, aunt-syl]
sources: [raw/transcripts/s01e12.md]
difficulty: A2-C1
---

FILE TAGS: Friends::S01E12

# S01E12 — The One With the Dozen Lasagnas

> **首播：** 1994-12-15 · **编剧：** Jeffrey Astrof, Mike Sikowitz, Adam Chase & Ira Ungerleider
> **学习重点：** 拒絕與承認的用語 + 分手與安慰的固定句型 + 「承諾」與「共同負擔」的表達
> **难度：** A2-C1

---

## 📖 剧情摘要

本集是 **S01 的 season finale**，也是第一季最後一集。三條線交錯，但主題高度統一 —— **「承諾」與「不承諾」**。

1. **Rachel 與 Paolo 的 Poconos 線**：Rachel 拿到妹妹的房子，準備和 Paolo 去 Poconos 過第一個「weekend away together」。她說「we are way past the fling thing」，Ross 則在旁邊酸溜溜地提醒她那不過是個 fling。**但 Phoebe 在按摩院被 Paolo 對了「made a move」，她一直不敢說。** Phoebe 先找 Rachel 坦白三件事（朋友最重要、從不說謊、會做全世界最好吃的燕麥葡萄乾餅乾），才說出「Paolo made a pass at me」。Rachel 與 Phoebe 互相道歉又互相指責，最後一起罵出「pig man」。
2. **Ross 與 Carol & Susan 的孕事線**：Ross 抱著 Monica 做的十二層千層派去 Carol 家，途中得知 Carol 和 Susan 透過羊膜穿刺（amnio）得知了胎兒性別。**Ross 全程拼命拒絕知道**（「I don't want to know, absolutely not.」），結果在門外用對講機又補一句「never mind, I don't want to know」。同時他對自己即将成為叔叔感到生理性的不適（「I'm physically nauseous」）。
3. **Chandler 與 Joey 的桌子線**：Joey 撞倒 Chandler 的桌子卻不肯賠，理由是「That's the rule」。兩人為了省錢想合買，Chandler 卻提出真正的顧慮：「it's a pretty big commitment, what if one of us wants to move out?」—— 他講到前室友 Kip 買 hibachi 然後跑去結婚的往事。最後他們買的是**桌上足球（foosball）桌**，Monica 立刻殺得他們片甲不留。

**特別收錄：** Phoebe 的「oh, boy scouts could have camped under there」與「Uma Thurman」、Ross 的「I'm having a boy!」、Monica 遞給 Paolo 千層派時說的「heat it at 375 until the cheese bubbles」、Rachel 的「I just liked it better before it was better」。

---

## 🎬 主要场景

1. **Monica 和 Rachel's**：Monica 接 Aunt Syl 電話處理十二層千層派；Rachel 宣布 Poconos 之旅；Phoebe 坦白 Paolo 的事
2. **Chandler 和 Joey's**：Joey 撞倒桌子、提議合買、講 Kip 的往事
3. **Carol 和 Susan's**：Ross 抱千層派來、羊膜穿刺結果、拼命拒絕知道性別
4. **Phoebe's Massage Parlor**：Phoebe 的助理通知行程變動，Paolo 上門
5. **Central Perk**：Rachel 從 Monica 口中得知寶寶性別、Phoebe 說出 Paolo 的事
6. **The Table Store**：Joey 和 Chandler 挑桌子（鳥 vs 瓢蟲之爭）
7. **Monica 和 Rachel's 陽台**：Rachel 把 Paolo 的衣服丟下樓，Ross 從窗戶爬進來
8. **Chandler 和 Joey's（Foosball）**：Monica 殺到片甲不留、Rachel 宣布要生男孩

---

## 🔍 關鍵口语現象 (Tina 整理)

### 1. Contractions / 縮寫
- **don't**（18 次）、**it's**（15 次）、**you're**（11 次）、**I'm**（10 次）
- **that's**（7 次）、**we're**（4 次）、**you're gonna**（4 次）、**gonna**（4 次）
- **I'm gonna**（3 次）、**I'd**（2 次）、**'cause**（2 次）、**won't**（2 次）
- **本集縮寫密度是 S01 最高的一集之一**，口語感極強

### 2. Slangs / 俚語
- **pig man** — Rachel 與 Phoebe 合力給 Paolo 湊的綽號
- **fling** — 一時風流、短暂的戀情
- **make a pass at someone** — 對某人有非分之想
- **swoop in** — 趁機撲上去搶先行動（Joey 教 Ross 追 Rachel）
- **anti-Paolo** — 與某人完全相反的那種人
- **out of sorts** — 心情亂、怪怪的（Phoebe 說自己「I'm just out of sorts」）
- **the results of the amnio** — 羊膜穿刺的檢查結果
- **a big commitment** — 很大的投入／承諾
- **swear off guys** — 發誓再也不碰男人
- **wussies** — 膽小鬼（Monica 對 Chandler 和 Joey 說）

### 3. Phrasal Verbs / 片語動詞
- **make out of**（由…造成）、**make up**（構成）
- **run off and get married**（跑掉去結婚）、**heat up**（加熱）
- **throw out**（丟出去）、**pick up**（撿起／學會）、**move out**（搬出去）
- **split it**（各付一半）、**kicked our butts**（贏了我們）、**broke up**（分手）
- **swoop in**（搶先行動）、**showed up**（出現）、**scare the hell out of**（嚇死）

### 4. 拒絕與不願知 ★（本集最實用）
- **I don't want to know, absolutely not.** — Ross 拒絕知道胎兒性別
- **Never mind, I don't want to know.** — 他到門外用對講機又說一次
- **I don't want to look at another guy.** — Rachel 宣布戒掉男人
- **What if one of us wants to move out?** — Chandler 假設性的擔憂
- **Well, I'm not moving out.** — 立刻澄清

### 5. 分手與安慰
- **You deserve so much better than him.** — 最典型的安慰句型
- **a guy who knows what he has when he has you** — 懂得珍惜的人
- **She just broke up with the guy, it's time for you to swoop in!** — Joey 推人一把
- **I just liked it better before it was better.** — Rachel 的自我解嘲金句
- **You're gonna be fine.** — 安慰的基本款

### 6. 家庭與懷孕用語
- **a dozen lasagnas** — 十二層千層派（dozen = 12）
- **the sex of the baby** — 委婉說法（正式場合用 gender，但日常用 sex）
- **I'm having a boy.** — 用現在進行式宣布胎兒性別
- **being an aunt / an uncle** — 姨媽／叔叔的身分

---

## 📝 學習筆記

**本集最值得學的是「拒絕」的各種層次**：Ross 的「I don't want to know, absolutely not」是**明確拒絕**；Chandler 的「What if one of us wants to move out?」是**假設性擔憂**；Rachel 的「I am so sick of guys」是**情緒性宣洩**。三種語氣、三種策略。

**另外，英語裡把大事說小的能力非常可愛**：Rachel 聽到 Phoebe 說 Paolo 的事時，Phoebe 用「Paolo made a pass at me」（明明被非禮了，說得像在描述天氣）；Monica 遞千層派給 Paolo 時說「I really hate you for what you did to Rachel, but I still have five of these」（討厭歸討厭，食物還是照送）。這種「輕描淡寫」的口語策略在真實生活裡非常好用。

---

## 🃏 Anki 卡片 (15)

<!--CARDS-->

---

## 🔗 相關頁面

- [[s01e11]] — 上一集
- [[paolo]] — Paolo（Rachel 的前男友）
- [[carol]] — Carol（Ross 的前女友）
- [[susan]] — Susan
- [[chandler]] · [[joey]] · [[monica]] · [[ross]] · [[rachel]] · [[phoebe]]

---

## 📌 來源

- 逐字稿：`raw/transcripts/s01e12.md`（720 行 / 20,633 chars）
- 原始來源：https://raw.githubusercontent.com/fangj/friends/master/season/0112.html
"""


def main() -> int:
    assert len(CARDS) == 15, f"expected 15 cards, got {len(CARDS)}"

    slugs = [c["slug"] for c in CARDS]
    assert len(set(slugs)) == 15, "duplicate slug"

    blocks = "\n\n".join(build_card(c) for c in CARDS)

    page = PAGE_TEMPLATE.replace("<!--CARDS-->", blocks)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(page)

    # self-check: block count + no ID comments + exact notetype line
    text = open(OUT, encoding="utf-8").read()
    n = len(re.findall(r"^START$", text, re.M))
    ids = len(re.findall(r"<!--ID:", text))
    firsts = re.findall(r"^START\n(.+)$", text, re.M)
    bad = [f for f in firsts if f.strip() != NOTE_TYPE]
    print(f"wrote {OUT}")
    print(f"  cards: {n}   id-comments: {ids}   bad-notetype-lines: {len(bad)}")
    if ids:
        print("  ERROR: new pages must have ZERO <!--ID: --> comments")
        return 1
    if bad:
        print("  ERROR: first line of a block is not the exact note type")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
