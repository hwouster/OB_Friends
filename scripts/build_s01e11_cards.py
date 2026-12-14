#!/usr/bin/env python3
"""Generate episodes/s01e11.md for Friends S01E11 - The One With Mrs. Bing.

Content is held as DATA below; this script only emits the markdown.
Re-run after any format change -- the output is idempotent.

    python3 scripts/build_s01e11_cards.py
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
OUT = os.path.join(VAULT, "episodes", "s01e11.md")

NOTE_TYPE = "English9Qs"

# --------------------------------------------------------------------------
# CARDS  (Pattern C: 3 storylines x 5)
# --------------------------------------------------------------------------
CARDS = [
    # ---- Storyline 1: Monica & Phoebe / Coma Guy (5) ----
    dict(
        slug="a-guy-who-has-the-potential-to-break-our-hearts",
        title='Friends S01E11 - "a guy who has the potential to break our hearts"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/ə ɡaɪ huː huːz ðə pəˈtenʃəl tə breɪk ˈaʊər hɪərts/",
        content=(
            "「behind us is a guy who has the potential to break our hearts and plunge us into a pit of depression」"
            "= 我們背後有個男人，他有可能讓我們心碎、把我们推进绝望的深渊。\n\n"
            "Monica 拉住 Phoebe 不让她回头看路过的帅哥。**「have the potential to + 动词」是「有可能做到某事」最正式的写法**，"
            "后面接的通常是负面结果（break our hearts / ruin our lives）。\n\n"
            "**「plunge X into Y」= 把 X 猛然投入 Y**，Y 通常是深渊、困境这类负面名词。这是很典型的书面升级词组，口语里说 "
            "「throw us into a pit of depression」也完全成立。"
        ),
        example=(
            "Monica：「Phoebe. Don't look now, but behind us is a guy who has the potential to break our hearts "
            "and plunge us into a pit of depression.」Phoebe：「Where? (Turns to face him) Ooh, come to Momma.」"
        ),
        q1="Monica 用什么理由阻止 Phoebe 回头看那个男人？",
        a1=(
            "「Don't look now, but behind us is a guy who has the potential to break our hearts and plunge us into a "
            "pit of depression.」— [Monica 在街上拉住 Phoebe 時]"
        ),
        a1_syn=(
            "Behind us is a guy who could break our hearts.（更短）／He might be the one to ruin our lives.（換說法）"
        ),
        a1_ant="He's just some guy we walked past.（他只是路過的一個人）",
        q2="用「have the potential to + V」表達「有可能會…」",
        a2=(
            "'Behind us is a guy who has the potential to break our hearts and plunge us into a pit of depression.'"
            "（我們背後有個男人，他有可能讓我們心碎、把我们推进绝望的深渊）— [Monica 在街上拉住 Phoebe 時]"
        ),
        a2_syn=(
            "He could really break our hearts.（口語簡化）／That guy might be trouble.（更短）"
        ),
        a2_ant="He's a nice guy, nothing to worry about.（他是個好人，不用擔心）",
    ),
    dict(
        slug="i-just-wish-there-was-something-we-could-do",
        title='Friends S01E11 - "I just wish there was something we could do"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/aɪ dʒʌst wɪʃ ðə wɜːz ˈsʌmθɪŋ wiː kʊd duː/",
        content=(
            "「I just wish there was something we could do」= 我只希望有什麼事是我們能做的。\n\n"
            "**「I just wish (there was) + 名詞片語」是「但願有…」的完整寫法**，後面接子句（that / if / we could…）。"
            " Phoebe 對昏迷的陌生人喊「GET UP, YOU GIRL SCOUT!」時說這句——帶著自嘲的無奈。\n\n"
            "**注意 just 的位置**：I just wish 裡的 just 表示「只是／不過」，是降低語氣、讓願望顯得更隨意；"
            "不要跟 just now（剛才）搞混。"
        ),
        example=(
            "Phoebe：「I just wish there was something we could do. (Bends down and talks to him) Hello. Hello, Coma Guy. "
            "GET UP, YOU GIRL SCOUT! UP! UP! UP!」Monica：「Phoebe, what are you doing?」Phoebe：「Maybe nobody's tried this.」"
        ),
        q1="Phoebe 在医院对着昏迷的 Coma Guy 说什么？",
        a1=(
            "「I just wish there was something we could do.」...「GET UP, YOU GIRL SCOUT! UP! UP! UP!」"
            "— [Phoebe 在病房弯下身在 Coma Guy 耳边說時]"
        ),
        a1_syn=(
            "I just wish we could do something.（語序更自然）／I wish there was something we could try.（換說法）"
        ),
        a1_ant="There's nothing we can do for him.（我們幫不了他）",
        q2="用「I just wish there was + something we could do」表達無奈的想做點什麼",
        a2=(
            "'I just wish there was something we could do.'（我只希望有什麼事是我們能做的）"
            "— [Phoebe 在病房對昏迷的 Coma Guy 說時]"
        ),
        a2_syn=(
            "I just wish we could do something to help.（更口語）／I wish there was some way to help him.（換說法）"
        ),
        a2_ant="It doesn't matter what we do.（我們做什麼都沒用）",
    ),
    dict(
        slug="we-give-and-we-give-and-we-give",
        title='Friends S01E11 - "we give, and we give, and we give"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/wiː ɡɪv ənd wiː ɡɪv ənd wiː ɡɪv/",
        content=(
            "「Y'know, we give, and we give, and we give. And then- we just get nothing back!」"
            "= 你知道的，我們一直付出、一直付出、一直付出，结果——我們什麼都拿不回來！\n\n"
            "**這是「重複 + 遞進」的抱怨句型**：give 連說三次，節奏感上代表「一次又一次、付出到麻木」。\n\n"
            "**「get nothing back」= 得不到任何回報**，是「付出沒有回應」最自然的說法；名詞也可以換成 "
            "「we get nothing in return」（同義，但 in return 更正式一點）。"
        ),
        example=(
            "Monica：「This is so typical. Y'know, we give, and we give, and we give. And then- we just get nothing back! "
            "And then one day, y'know, it's just, you wake up, and \"See you around!\" Let's go, Phoebe.」"
        ),
        q1="Coma Guy 醒来后只说了句「See you around」，Monica 怎么抱怨？",
        a1=(
            "「This is so typical. Y'know, we give, and we give, and we give. And then- we just get nothing back!」"
            "— [Monica 在病房发现 Coma Guy 醒了却不记得她们時]"
        ),
        a1_syn=(
            "We keep giving and never get anything back.（更紧凑）／We give and give and get nothing.（更短）"
        ),
        a1_ant="We appreciate everything you've done for us.（我們很感謝你為我們做的一切）",
        q2="用「we give, and we give, and we give」表达一再付出却没回报的抱怨",
        a2=(
            "'Y'know, we give, and we give, and we give. And then- we just get nothing back!'"
            "（你知道嗎，我們一直付出、一直付出、一直付出，結果什麼都拿不回來）"
            "— [Monica 在病房發現 Coma Guy 醒了卻不記得她們時]"
        ),
        a2_syn=(
            "We give and give and get nothing in return.（更完整）／We just keep giving and never get anything back.（換說法）"
        ),
        a2_ant="We get plenty back from you.（你回饋我們很多）",
    ),
    dict(
        slug="he-doesnt-have-anyone",
        title='Friends S01E11 - "He doesn\'t have anyone"',
        topic="S01E11 Daily",
        difficulty="A2",
        pronunciation="/hiː ˈdʌznt hæv ˈɛniwʌn/",
        content=(
            "「He doesn't have anyone」= 他沒有任何親人（家人）。\n\n"
            "**這是「have + 任何人」的省略說法**，完整是 \"He doesn't have anyone (else)\"。"
            "在英文裡 **anyone 常常省略 else**，兩者意思一樣但 anyone 更口語。\n\n"
            "**Monica 這句的妙處**：Chandler 嘲諷她們「Are there no conscious men in the city for you two?」，"
            "Monica 立刻用一句「他沒有人陪」把 Coma Guy 的可憐轉成浪漫理由——這是本集 Monica 線的核心辯證技巧："
            "**用一個具體的孤獨細節來合理化自己的期待**。"
        ),
        example=(
            "Chandler：「Are there no conscious men in the city for you two?」Monica：「He doesn't have anyone.」"
            "Phoebe：「Yeah, we-we feel kinda responsible.」"
        ),
        q1="Chandler 吐槽她们眼光差，Monica 怎么回应？",
        a1=(
            "「He doesn't have anyone.」— [Monica 在 Monica 和 Rachel 家回答 Chandler 的吐槽時]"
        ),
        a1_syn=(
            "He's got nobody.（更短）／He doesn't have anyone else.（完整寫法）"
        ),
        a1_ant="He's got a lot of friends and family.（他有很多親朋好友）",
        q2="用「He doesn't have anyone」把「他很孤單」說成無可反駁的理由",
        a2=(
            "'He doesn't have anyone.'（他沒有任何親人）— [Monica 在回答 Chandler 的吐槽時]"
        ),
        a2_syn=(
            "He's got nobody at all.（更強烈）／He doesn't have anybody.（換說法）"
        ),
        a2_ant="His whole family is here with him.（他全家人都陪著他）",
    ),
    dict(
        slug="we-thought-you-were-different-but-i-guess-it-was-just-the-coma",
        title='Friends S01E11 - "We thought you were different. But I guess it was just the coma"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/wiː θɔːt juː wər dɪˈfɜːrənt bət aɪ ɡʌs ɪt wəz dʒʌst ðə ˈkoʊmə/",
        content=(
            "「We thought you were different. But I guess it was just the coma.」"
            "= 我們以為你是不一樣的人。但我想那只是昏迷造成的錯覺。\n\n"
            "**「I guess + 句子」是「我想／我猜」最柔和的說法**，比 I think 更不確定，比 I'm sure 更不武斷。"
            "在英文口語裡 it's a softener——用來把殘忍的話說得客氣一點。\n\n"
            "**這句是全劇最漂亮的反高潮**： Phoebe 說這句時，Coma Guy 只是剛從昏迷中醒來不認得人，"
            "但兩個女生已經把他幻想成完美戀人（lawyer who teaches sculpting, can dance）。"
            "**「we thought you were X. But I guess it was just Y.」是打破幻想的萬用句型**。"
        ),
        example=(
            "Phoebe：「Y'know what? We thought you were different. But I guess it was just the coma.」"
            "Monica：「Oh, I don't know. Maybe, um, \"That was nice?\" Admit something to me? \"I'll call you?\"」"
        ),
        q1="Coma Guy 说「See you around」就走，Phoebe 用什么话戳破幻想？",
        a1=(
            "「Y'know what? We thought you were different. But I guess it was just the coma.」"
            "— [Phoebe 在病房對剛醒來的 Coma Guy 說時]"
        ),
        a1_syn=(
            "We thought you were special. I guess the coma fooled us.（換說法）／We were wrong about you.（更短）"
        ),
        a1_ant="You're everything we hoped you'd be.（你是我們期望的那樣）",
        q2="用「We thought you were X. But I guess it was just Y.」温柔地打破對某人的幻想",
        a2=(
            "'We thought you were different. But I guess it was just the coma.'"
            "（我們以為你是不一樣的人，但我想那只是昏迷造成的錯覺）"
            "— [Phoebe 在病房對剛醒來的 Coma Guy 說時]"
        ),
        a2_syn=(
            "I guess we only imagined the best.（換說法）／We thought you were special, but we were wrong.（更直接）"
        ),
        a2_ant="You are exactly who we hoped you were.（你正是我們期望的那樣）",
    ),

    # ---- Storyline 2: Chandler & Mrs. Bing (5) ----
    dict(
        slug="thats-too-much-information",
        title='Friends S01E11 - "THAT\'S TOO MUCH INFORMATION!!"',
        topic="S01E11 Daily",
        difficulty="A2",
        pronunciation="/ðæts tuː mʌtʃ ɪnfərˈmeɪʃən/",
        content=(
            "「THAT'S TOO MUCH INFORMATION!!」= 這個資訊量太大了！！\n\n"
            "**這是 Chandler 的招牌吐槽句**，也已經是英語網路流行語（TMI）。它的特點是：\n"
            "**當有人說了一句你不想知道的私人細節時，用它把話題「切斷」**。\n\n"
            "**語法上**：That's + too much + information（名詞短語）。要說「資訊太多」時，"
            "**information 不可數**，所以用 much 不用 many。口語中會把 information 縮成 info 保留原意。"
        ),
        example=(
            "Mrs. Bing：「...This is kind of embarrassing, but occasionally after I've been intimate with a man...」"
            "Chandler：「Now why would she say that's embarrassing?」All：「Shhh.」"
            "Mrs. Bing：「...I just get this craving for Kung Pow Chicken.」Chandler：「THAT'S TOO MUCH INFORMATION!!」"
        ),
        q1="电视上妈妈说了一句关于 Kung Pow Chicken 的话，Chandler 怎么反应？",
        a1=(
            "「THAT'S TOO MUCH INFORMATION!!」— [Chandler 在 Monica 和 Rachel 家看电视时脱口而出]"
        ),
        a1_syn=(
            "That's way too much information.（加強語氣）／I don't want to know that.（換說法）"
        ),
        a1_ant="That's perfectly normal information.（那是很正常的信息）",
        q2="用「That's too much information」打断不想知道的私人话题",
        a2=(
            "'THAT'S TOO MUCH INFORMATION!!'（這個資訊量太大了）"
            "— [Chandler 在看媽媽的電視訪談時脫口而出]"
        ),
        a2_syn=(
            "Okay, that's TMI.（用縮寫）／I really did not need to know that.（換角度）"
        ),
        a2_ant="That's actually really helpful information.（那其實是很實用的資訊）",
    ),
    dict(
        slug="you-can-say-that-because-shes-not-your-mom",
        title='Friends S01E11 - "You can say that because she\'s not your mom"',
        topic="S01E11 Daily",
        difficulty="A2",
        pronunciation="/juː kən seɪ ðæt bɪˈkɔːz ʃiːz nɒt jɔːr mʌm/",
        content=(
            "「You can say that because she's not your mom.」= 你可以這麼說，因為她不是你媽媽。\n\n"
            "**「because + 句子」的完整因果句型**，句尾縮寫成 because she's… 沒有問題。\n\n"
            "**這句是全劇最精準的一句邏輯反擊**：Ross 說「I love your mom. I think she's a blast」，"
            "Chandler 立刻回一句——**「我可以這麼說，因為她不是你媽」**。它同時做三件事：\n"
            "1. 承認 Ross 說的是事實（不反駁內容）\n"
            "2. 指出對話的適用範圍（那是指**別人的**媽媽）\n"
            "3. 用最短的句子結束話題\n\n"
            "**這種「邏輯上成立但語氣冷淡」的回擊，是 Chandler 全劇的招牌風格**。"
        ),
        example=(
            "Ross：「C'mon, Chandler, I love your mom. I think she's a blast.」"
            "Chandler：「You can say that because she's not your mom.」Ross：「Oh, please...」"
        ),
        q1="Ross 说「I love your mom」，Chandler 怎么一句话噎回去？",
        a1=(
            "「You can say that because she's not your mom.」— [Chandler 在 Monica 和 Rachel 家回答 Ross 時]"
        ),
        a1_syn=(
            "That's easy for you to say.（換說法）／You can say that, she's not your mother.（換字）"
        ),
        a1_ant="Of course I can say that, she's my mom too.（我當然可以說，她也是我媽媽）",
        q2="用「You can say that because...」做邏輯成立但語氣冷淡的反擊",
        a2=(
            "'You can say that because she's not your mom.'（你可以這麼說，因為她不是你媽媽）"
            "— [Chandler 在回答 Ross 時]"
        ),
        a2_syn=(
            "Sure, that's because she's not your mother.（更長）／You can say that, but it's not your mom.（換語序）"
        ),
        a2_ant="I can't say that because she is my mom.（我不能说那，因为那是我妈）",
    ),
    dict(
        slug="the-guys-a-secondary-character-a-complication-you-eventually-kill-off",
        title='Friends S01E11 - "the guy\'s a secondary character, a complication you eventually kill off"',
        topic="S01E11 Daily",
        difficulty="B2",
        pronunciation="/ðə ɡaɪz ə ˈsekəndri ˈkærəktər ə kɑːmplɪˈkeɪʃən juː ɪˈvɛntʃuəli kɪl ˈɔf/",
        content=(
            "「C'mon, the guy's a secondary character, a, y'know, complication you eventually kill off.」"
            "= 來吧，那傢伙是個次要角色，一個你最後會解決掉的麻煩。\n\n"
            "**這是 Mrs. Bing 用寫作術語分析真實人生的全劇名場面**——一個暢銷小說家告訴一個男人："
            "**你只是我書裡的配角，我寫不出你這種人。**\n\n"
            "**兩個可學的表達**：\n"
            "1. **a complication you eventually kill off** = 一個你最終會解決掉的麻煩。"
            "這裡 **kill off** 是敘事寫作術語（寫小說時把角色寫死），**用在此處是雙關**——"
            "「殺掉角色」和「甩掉情敵」同時成立。\n"
            "2. **a secondary character** = 次要角色（相對 protagonist 主角）。"
            "之後 Mrs. Bing 補一句 **\"He's not a hero. ...You know who our hero is.\"** 完成了反轉。"
        ),
        example=(
            "Mrs. Bing：「No. Because I know how to write men that women fall in love with. Believe me, I cannot sell a Paolo. "
            "People will not turn three hundred twenty-five pages for a Paolo. C'mon, the guy's a secondary character, "
            "a, y'know, complication you eventually kill off.」Ross：「When?」"
        ),
        q1="Mrs. Bing 说 Paolo 只是「secondary character」，完整句子是什么？",
        a1=(
            "「C'mon, the guy's a secondary character, a, y'know, complication you eventually kill off.」"
            "— [Mrs. Bing 在餐廳告訴 Ross 他只是配角時]"
        ),
        a1_syn=(
            "He's just a side character, an obstacle you get rid of eventually.（換說法）"
        ),
        a1_ant="He's the lead character of the story.（他是故事的主角）",
        q2="用「secondary character / kill off」這組寫作術語來比喻現實中的人",
        a2=(
            "'C'mon, the guy's a secondary character, a, y'know, complication you eventually kill off.'"
            "（來吧，那傢伙是個次要角色，一個你最後會解決掉的麻煩）"
            "— [Mrs. Bing 在餐廳告訴 Ross 他只是配角時]"
        ),
        a2_syn=(
            "He's just a minor character, someone you deal with and move on.（換說法）／"
            "He's a plot complication you get rid of.（換角度）"
        ),
        a2_ant="He's the hero of the story.（他是故事的主角）",
    ),
    dict(
        slug="whats-with-you-tonight",
        title='Friends S01E11 - "What is with you tonight?"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/wʌt ɪz wɪð juː təˈnaɪt/",
        content=(
            "「What is with you tonight?」= 你今晚是怎麼了？\n\n"
            "**「What is with you?」是英文最常見的「你還好嗎／你怎麼了」句型之一**，"
            "語氣比 \"What's wrong with you?\" 溫和（後者可以指「你哪裡不對勁」帶批評意味）。\n\n"
            "**注意介詞**：這個片語用 **with**，不是 about。「with you」在這裡表示「你這個人怎麼回事」，"
            "和 \"What's up with you?\" 是同一個意思，**up 在這裡是加強語氣的副詞，可以省略**。\n\n"
            "**加分用法**：加 tonight / lately / today 就把範圍縮小，變成「你今晚／最近／今天怎麼了」。"
        ),
        example=(
            "Mrs. Bing：「You okay there, slugger?」Ross：「Yeah, I'm fine, I'm fine. (A woman emerges from the toilet behind him "
            "and he tries to pretend he was in the other one)」Mrs. Bing：「What is with you tonight?」"
            "Ross：「Nothing. Nothing nothing nothing.」"
        ),
        q1="Ross 明显不对劲，Mrs. Bing 怎么问他？",
        a1=(
            "「What is with you tonight?」— [Mrs. Bing 在餐廳看到 Ross 從洗手間出來時]"
        ),
        a1_syn=(
            "What's up with you tonight?（加強語氣）／What's going on with you?（換說法）"
        ),
        a1_ant="Nothing's wrong with me, I'm fine.（我沒事）",
        q2="用「What is with you + 時間範圍」温和地关心对方状况",
        a2=(
            "'What is with you tonight?'（你今晚是怎麼了）— [Mrs. Bing 在餐廳看到 Ross 從洗手間出來時]"
        ),
        a2_syn=(
            "What's with you today?（更短）／Something's up with you, right?（換句型）"
        ),
        a2_ant="I'm totally fine, what's with you?（我完全沒事，你才怎麼了）",
    ),
    dict(
        slug="this-is-the-way-that-i-find-out-most-moms-use-the-phone",
        title='Friends S01E11 - "This is the way that I find out. Most moms use the phone."',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/ðɪs ɪz ðə weɪ ðæt aɪ faɪnd aʊt moʊst mʌmz juːz ðə foʊn/",
        content=(
            "「This is the way that I find out. Most moms use the phone.」"
            "= 我就是這樣知道的。一般媽媽都是打電話。\n\n"
            "**「the way that + 主語 + 動詞」是定語从句**，用來限定「方式」。口語裡 **that 常常省略**，"
            "變成 \"the way I find out\" 也完全正確。\n\n"
            "**整句的邏輯**：媽媽從電視訪談知道兒子被親了 → 她本人居然是透過電視才知道 → "
            "Chandler 酸的是「正常媽媽會打電話」。**這是 Chandler 全劇的招牌：永遠用事實做冷面嘲諷**。"
        ),
        example=(
            "Mrs. Bing：「Oh, fine. I'm leaving for New York tomorrow, which I hate- but I get to see my son, who I love...」"
            "All：「Awww!」Chandler：「This is the way that I find out. Most moms use the phone.」"
        ),
        q1="Chandler 发现自己妈妈要来看他，却在电视上才听到这件事，他怎么吐槽？",
        a1=(
            "「This is the way that I find out. Most moms use the phone.」"
            "— [Chandler 在 Monica 和 Rachel 家看媽媽的電視訪談時]"
        ),
        a1_syn=(
            "That's how I find out. Normal moms just call.（換說法）／This is how I learn about it.（更短）"
        ),
        a1_ant="She called me to tell me herself.（她打電話親口告訴我的）",
        q2="用「the way (that) + 句子」说明自己获知消息的途径",
        a2=(
            "'This is the way that I find out. Most moms use the phone.'"
            "（我就是這樣知道的，一般媽媽都是打電話）"
            "— [Chandler 在看媽媽的電視訪談時]"
        ),
        a2_syn=(
            "That's how I found out. Moms usually call.（更口語）／This is the way I hear things.（更短）"
        ),
        a2_ant="I got the news over the phone.（我是用電話收到消息的）",
    ),

    # ---- Storyline 3: Ross / Joey / Rachel (5) ----
    dict(
        slug="in-bizarro-world-you-broke-the-code",
        title='Friends S01E11 - "In Bizarro World!! You broke the code!"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/ɪn bɪˈzɑːrə wɜːrld juː broʊk ðə koʊd/",
        content=(
            "「In Bizarro World!! You broke the code!」= 在顛倒世界裡！！你把規矩打破了！\n\n"
            "**Joey 的整套「Joey Code」邏輯**：Joey 有一套自創的兄弟規矩（不可親吻朋友的媽媽，"
            "但姐姐可以、漂亮阿姨也可以）。**「You broke the code」= 你違反了我們的規矩**——"
            "code 在這裡指「不成文的規矩」，不是「密碼」。\n\n"
            "**「Bizarro World」是美國文化梗**：DC 漫畫裡 Bizarro World 的居民 Everything is opposite，"
            "所以 **In Bizarro World = 在一切相反的世界裡 = 那就代表你沒事啦**。"
            "Joey 用這個梗來把「你被罵了」反轉成「你沒事」，是冷幽默的典型。"
        ),
        example=(
            "Joey：「In Bizarro World!! You broke the code!」Ross：「What code?」"
            "Joey：「You don't kiss your friend's mom! Sisters are okay, maybe a hot-lookin' aunt... but not a mom, never a mom!」"
        ),
        q1="Ross 亲了 Chandler 的妈妈，Joey 怎么用他的「code」理论说这事？",
        a1=(
            "「In Bizarro World!! You broke the code!」— [Joey 在 Chandler 和 Joey 家對 Ross 說時]"
        ),
        a1_syn=(
            "You violated the code, man.（換說法）／You broke our rule.（更短）"
        ),
        a1_ant="You played by the rules this time.（這次你有遵守規矩）",
        q2="用「You broke the code」指违反朋友间的约定，并用 Bizarro World 做反转",
        a2=(
            "'In Bizarro World!! You broke the code!'（在顛倒世界裡！你把規矩打破了）"
            "— [Joey 在 Chandler 和 Joey 家對 Ross 說時]"
        ),
        a2_syn=(
            "You broke the code. In Bizarro World that's fine.（合併說法）／"
            "You broke our rules.（換說法）"
        ),
        a2_ant="You followed the code perfectly.（你完美遵守了規矩）",
    ),
    dict(
        slug="knowledge-is-a-tricky-thing",
        title='Friends S01E11 - "knowledge is a tricky thing"',
        topic="S01E11 Daily",
        difficulty="B1",
        pronunciation="/ˈnɒlɪdʒ ɪz ə ˈtrɪki θɪŋ/",
        content=(
            "「Uh... y'know, knowledge is a tricky thing.」= 呃……你知道嗎，知識是件很棘手的事。\n\n"
            "**Joey 明知道 Chandler 被親了媽媽的事卻一直不說**，被 Chandler 質問時用這句迴避。\n\n"
            "**「a tricky thing / a tricky situation」= 棘手的事**。tricky 在這裡不是「難」而是"
            "「處理起來很麻煩、牽一髮動全身」。\n\n"
            "**這是一種「用抽象名詞當迴避手段」的策略**：不直接承認自己知情，"
            "而是描述「知道這件事本身很複雜」——既沒說「我不知道」，也沒說「我知道」，"
            "把責任模糊掉。**Chandler 對這種迴避最不能容忍**。"
        ),
        example=(
            "Chandler：「(To Joey) You knew about this?」Joey：「Uh... y'know, knowledge is a tricky thing.」"
            "Chandler：「I spent the entire day with you, why didn't you tell me?!」"
        ),
        q1="Chandler 质问 Joey 是不是早就知道，Joey 怎么含糊带过？",
        a1=(
            "「Uh... y'know, knowledge is a tricky thing.」— [Joey 在 Chandler 和 Joey 家被 Chandler 質問時]"
        ),
        a1_syn=(
            "It's complicated, you know.（更短）／Knowing that is a complicated situation.（換說法）"
        ),
        a1_ant="Of course I knew, I told you everything.（我當然知道，我什麼都跟你說了）",
        q2="用「knowledge is a tricky thing」这类抽象说法回避直接回答",
        a2=(
            "'Uh... y'know, knowledge is a tricky thing.'（呃……你知道嗎，知道這件事是很棘手的）"
            "— [Joey 在被 Chandler 質問時]"
        ),
        a2_syn=(
            "Knowing stuff is complicated, y'know?（更口語）／It's a complicated thing to know.（換語序）"
        ),
        a2_ant="I knew the whole time and I told you.（我一直都知道而且我告訴你了）",
    ),
    dict(
        slug="the-forbidden-love-of-a-man-and-his-door",
        title='Friends S01E11 - "the forbidden love of a man and his door"',
        topic="S01E11 Daily",
        difficulty="B2",
        pronunciation="/ðə fərˈbɪdn lʌv əv ə mæn ənd hɪz dɔːr/",
        content=(
            "「the forbidden love of a man and his door」= 一個男人與他的門之間的禁忌之戀。\n\n"
            "**Ross 用文學性的誇張來說 Joey 偷聽門縫**：Joey 把耳朵貼在門上聽 Chandler 和媽媽的對話，"
            "Ross 走過來就給這場景取了一個小說標題。\n\n"
            "**「forbidden love」= 禁忌之戀**（forbidden = 禁止的），是愛情小說的固定片語。"
            "這裡是 **降格使用（bathos）**：把「偷聽父母講話」升級成「禁忌之戀」，製造喜劇落差。\n\n"
            "**「a man and his door」用 of 結構把兩個原本無關的事物綁在一起**，"
            "模仿 Shakespeare 式的高雅標題結構（a man and his…）。這種句式在英文裡很幽默，值得記成句型。"
        ),
        example=(
            "Ross：「Ah, the forbidden love of a man and his door.」"
            "Joey：「Shh. He did it. He told her off, and not just about the kiss, about everything.」"
        ),
        q1="Joey 贴在门上偷听 Chandler 和妈妈的对话，Ross 怎么吐槽？",
        a1=(
            "「Ah, the forbidden love of a man and his door.」— [Ross 在走廊看到 Joey 貼著門偷聽時]"
        ),
        a1_syn=(
            "The illicit romance between a man and his door.（更正式）／A man and his door: a love story.（換句型）"
        ),
        a1_ant="He was just standing by the door.（他只是站在門邊而已）",
        q2="用「the forbidden love of a man and X」这种夸张标题句式调侃场景",
        a2=(
            "'Ah, the forbidden love of a man and his door.'（一個男人與他的門之間的禁忌之戀）"
            "— [Ross 在走廊看到 Joey 貼著門偷聽時]"
        ),
        a2_syn=(
            "A man, his door, and something forbidden.（節奏改變）／The secret romance of a man and his door.（換說法）"
        ),
        a2_ant="Nothing romantic was happening.（完全沒有浪漫的事發生）",
    ),
    dict(
        slug="theres-no-conscious-men-in-the-city-for-you-two",
        title='Friends S01E11 - "Are there no conscious men in the city for you two?"',
        topic="S01E11 Daily",
        difficulty="B2",
        pronunciation="/ɑːr ðər noʊ ˈkɒnʃəs mɛn ɪn ðə ˈsɪti fər juː tuː/",
        content=(
            "「Are there no conscious men in the city for you two?」= 這座城市裡就沒有一個清醒的男人配你們兩個嗎？\n\n"
            "**Chandler 的招牌毒舌**。他用一個**反問句（Are there no…?）**來說「你們只能挑到昏迷的男人」。\n\n"
            "**「Are there no + 單數名詞 + for + 人?」是一個很好用的反問句型**，"
            "意為「難道完全沒有 X 嗎？」——帶著「我覺得應該有的」的語氣，比陳述句更有說服力也更有諷刺力。\n\n"
            "**「conscious」在這裡是雙關**：conscious = 有意識的（清醒的），但 conscious of = 意識到。"
            "**用 conscious 來對比 coma（昏迷）**，是本集最漂亮的雙關之一。"
        ),
        example=(
            "Chandler：「Are there no conscious men in the city for you two?」Monica：「He doesn't have anyone.」"
            "Phoebe：「Yeah, we-we feel kinda responsible.」"
        ),
        q1="Monica 和 Phoebe 迷上昏迷的 Coma Guy，Chandler 怎么嘲讽？",
        a1=(
            "「Are there no conscious men in the city for you two?」— [Chandler 在 Monica 和 Rachel 家吐槽時]"
        ),
        a1_syn=(
            "Can't you two find a man who's awake?（換說法）／Is there nobody conscious in this city?（換角度）"
        ),
        a1_ant="You two have great taste in men.（你們挑男人的品味真好）",
        q2="用「Are there no + 名詞 + for + 人?」做讽刺性反问",
        a2=(
            "'Are there no conscious men in the city for you two?'（這座城市裡就沒有一個清醒的男人配你們兩個嗎）"
            "— [Chandler 在 Monica 和 Rachel 家吐槽時]"
        ),
        a2_syn=(
            "Is there no one conscious in the city for you?（換語序）／Can't you find a man who's awake?（更口語）"
        ),
        a2_ant="There are plenty of conscious men around.（附近有的是清醒的男人）",
    ),
    dict(
        slug="i-give-it-a-shot",
        title='Friends S01E11 - "Thought I\'d give it a shot"',
        topic="S01E11 Daily",
        difficulty="A2",
        pronunciation="/θɔːt aɪd ɡɪv ɪt ə ʃɒt/",
        content=(
            "「Thought I'd give it a shot.」= 我想著試試看。\n\n"
            "**這是「I thought I'd + 原形動詞」的過去式想法句型**，用來表示"
            "「（我當時）想說要…（但實際上有點自我謙虛或不好意思）」。\n\n"
            "**「give it a shot」= 試試看**，是英語最常用的「try」說法之一。"
            "同義：give it a try / have a go / give it a whirl。\n\n"
            "**Rachel 在中央咖啡館寫小說的開場**：她說「Thought I'd give it a shot. I'm still on the first chapter.」"
            "—— **用 give it a shot 說自己的嘗試，比 I tried to write a book 謙遜得多**，"
            "而且立刻補上「我還在第一章」來降低期待。**這是自我介紹作品時的高效句型**："
            "先謙虛，再給具體進度。"
        ),
        example=(
            "Rachel：「Yeah. Thought I'd give it a shot. I'm still on the first chapter. Now, do you think his "
            "'love stick can be liberated from its denim prison'?」Monica：「(Reads) Yeah, I'd say so. And there's no "
            "'j' in 'engorged'.」"
        ),
        q1="Rachel 说自己也开始写小说了，她是怎么开头介绍自己的尝试的？",
        a1=(
            "「Yeah. Thought I'd give it a shot. I'm still on the first chapter.」"
            "— [Rachel 在 Central Perk 對 Monica 說時]"
        ),
        a1_syn=(
            "I thought I'd try it out.（更短）／I decided to give it a go.（換說法）"
        ),
        a1_ant="I've finished my novel already.（我小說已經寫完了）",
        q2="用「Thought I'd give it a shot」谦虚地介绍自己正在尝试的新事物",
        a2=(
            "'Yeah. Thought I'd give it a shot. I'm still on the first chapter.'"
            "（我想著試試看，我還在第一章）— [Rachel 在 Central Perk 對 Monica 說時]"
        ),
        a2_syn=(
            "I thought I'd have a go at it.（更英式）／I figured I'd give it a try.（換說法）"
        ),
        a2_ant="I'm a professional writer already.（我本來就是專業作家）",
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
    L.append(f"Tags: Friends::S01E11 Obsidian_to_Anki")
    L.append("END")
    return "\n".join(L)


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


PAGE_TEMPLATE = """---
title: S01E11 - The One With Mrs. Bing
season: 1
episode: 11
created: 2026-12-15
updated: 2026-12-15
type: episode
tags: [episode, s01, friends, author, family, mother, books, romance, comedy]
characters: [chandler, joey, monica, ross, rachel, phoebe, mrs-bing, coma-guy, paolo, jay-leno]
sources: [raw/transcripts/s01e11.md]
difficulty: A2-B2
---

FILE TAGS: Friends::S01E11

# S01E11 — The One With Mrs. Bing

> **首播：** 1994-11-24 · **编剧：** Alexa Junge
> **学习重点：** 母親與家庭認同 + 暈倒／照護場景用語 + 作家與文學比喻
> **难度：** A2-B2

---

## 📖 剧情摘要

本集是 **Chandler 的母親 Nora Tyler Bing 正式登場的一集**，也是 S01 第一部有「家長角色」的第一集。三條線交錯：

1. **Monica & Phoebe 的「Coma Guy」線**：Monica 和 Phoebe 在街上看到一個帥哥，Monica 拉住 Phoebe 說「Don't look now, but behind us is a guy who has the potential to break our hearts」。Phoebe 轉頭搭訕，Monica 忍不住對他喊「Woo-woo!」，結果那人轉身被卡車撞倒，變成昏迷的 Coma Guy。兩人輪流照顧他、替他買按摩器、讀報紙、唱歌、刮鬍子，甚至幫他鋪派對睡衣——**兩人一路把他幻想成「lawyer who teaches sculpting on the side and can dance」的完美戀人**。他醒來第一句是「I feel good! ...Who are you?」，然後一句「So. I guess I'll see you around.」就走人。Phoebe 的收尾是全劇最漂亮的反高潮：「We thought you were different. But I guess it was just the coma.」
2. **Chandler 與母親的相處線**：Chandler 的母親是暢銷小說家 Nora Tyler Bing，新書《Euphoria Unbound》上電視訪談。Chandler 一邊陪家人看電視一邊假裝想看 HBO 的《Weekend at Bernie's》。媽媽在電視上說「I get this craving for Kung Pow Chicken」→ Chandler 跳出「THAT'S TOO MUCH INFORMATION!!」；又說「I bought my son his first condoms」→ 全場轉頭看他，他只能補一句「...And then he burst into flames.」。晚餐時媽媽對 Ross 說「the guy's a secondary character, a complication you eventually kill off」，Ross 才剛跟她接吻。**最後 Chandler 對她說「When are you gonna grow up and start being a mom?」——這是全劇最成熟的一次母子對話**。
3. **Ross 的秘密與 Rachel 的小說線**：Ross 酒後親了 Mrs. Bing，Joey 用他的「Joey Code」判定他违规（"You don't kiss your friend's mom!"）。Chandler 質問 Joey 知情不報，Joey 用「knowledge is a tricky thing」迴避。Rachel 則在 Central Perk 開始寫小說《A Woman Undone》，書名、情節與「heaving beasts」等用詞成為全場笑點。

**特別收錄：** Phoebe 為 Coma Guy 唱的歌 "You don't have to be awake to be my man"、Mrs. Bing 的「throw in thirty euphemisms for male genitalia, and bam! You have got yourself a book」、Chandler 的「Mother-Kisser」。

---

## 🎬 主要场景

1. **街道**：Monica 拉住 Phoebe 不讓她看帥哥 → Phoebe 搭訕 → Monica 喊「Woo-woo!」→ 帥哥被卡車撞
2. **醫院**：Monica & Phoebe 輪流照顧 Coma Guy，幻想他的性格與職業
3. **Monica & Rachel's**：看 Mrs. Bing 的電視訪談（「Kung Pow Chicken」/ 第一次保險套）
4. **Mexican Restaurant**：一家人大吃 tequila，Ross 醉後與 Mrs. Bing 接吻
5. **Chandler & Joey's**：Ross 與 Joey 的「code」理論 + 假裝要去打壁球
6. **Central Perk**：Rachel 寫小說、Phoebe 唱歌（Monica 落荒而逃）
7. **Coma Guy's Room**：他醒了，卻完全不認得她們
8. **Chandler & Joey's 走廊**：Chandler 對母親說出「grow up and start being a mom」
9. **Monica & Rachel's**：Rachel 分發她的小說稿

---

## 🔍 關鍵口语現象 (Tina 整理)

### 1. Contractions / 縮寫
- **y'know**（17 次）、**gonna**（9 次）、**c'mon**（6 次）、**wanna**（4 次）、**kinda**（4 次）
- **gotta**（2 次）、**'cause**（2 次）、**gimme**（1 次）、**whaddya**（1 次）
- **本集縮寫密度高但不如 S01E10**（E10 是 gonna 17 次）；**y'know 是本集最高頻的縮寫**

### 2. Slangs / 俚語
- **break the code** — Joey 的「兄弟規矩」被打破
- **Bizarro World** — DC 漫畫梗，「一切相反的世界」＝反轉用
- **too much information / TMI** — Chandler 招牌吐槽，已成網路流行語
- **kill off** — 敘事寫作術語，「寫死一個角色」
- **secondary character** — 次要角色（Mrs. Bing 拿來分析 Paolo）
- **dive** — 難吃的餐廳／破地方（Ross 用來評價墨西哥餐廳）
- **slugger** — 老兄（Mrs. Bing 叫 Ross）
- **forbidden love** — 禁忌之戀（Ross 給 Joey 偷聽取的封號）

### 3. Phrasal Verbs / 片語動詞
- **look at**（3 次）、**grow up**（3 次）、**talk to**（2 次）
- **come out of**（長出來／從…出來）、**turn round**（回頭）、**find out**（2 次）、**go through**（經歷）
- **wake up**（醒來）、**admit**（承認）、**wait for**（等）

### 4. 家庭與親子用語 ★（本集最實用的部分）
- **I'm not really a mom** — 承認自己不是個好媽媽
- **When are you gonna grow up and start being a mom?** — 對父母說的質問句
- **I bought my son his first condoms.** — 誇張的「我兒子的成長」
- **You can say that because she's not your mom.** — 對「我喜歡你媽媽」的邏輯反擊
- **Are we okay now?** — 道歉後的確認
- **I promise it will never happen again.** — 道歉時的保證
- **Are you okay, kiddo?** — 對兒子的口語稱呼

### 5. 照護與關心用語（Monica & Phoebe 線）
- **Are you no conscious men in the city for you two?** — 反問式嘲諷
- **He doesn't have anyone.** — 用孤獨當理由
- **we feel kinda responsible** — 對陌生人產生的責任感
- **Maybe nobody's tried this.** — 嘗試沒人試過的方法
- **I just wish there was something we could do** — 無奈的想做點什麼

### 6. 作家與文學比喻（Mrs. Bing 線）
- **a complication you eventually kill off** — 一個你終會解決掉的麻煩（寫作術語）
- **You just start with half a dozen European cities, throw in thirty euphemisms, and bam!** — 寫作祕訣的逗號串列
- **People will not turn three hundred twenty-five pages for a Paolo.** — 「翻頁」＝讓讀者繼續讀
- **He's not a hero. ...You know who our hero is.** — 先否定再翻轉

### 7. 抱怨與自嘲
- **we give, and we give, and we give** — 重複遞進的抱怨節奏
- **we just get nothing back** — 付出沒回報
- **This is so typical.** — 「這太典型了」的失望
- **Thought I'd give it a shot.** — 謙虛地介紹自己的嘗試

---

## 📌 推荐学习的 15 个口语片段

| # | 台词 | 情境 | 为什么重要 |
|---|------|------|------------|
| 1 | a guy who has the potential to break our hearts | 朋友 | have the potential to + V 的正式寫法 |
| 2 | plunge us into a pit of depression | 朋友 | plunge X into Y 的書面升級詞組 |
| 3 | I just wish there was something we could do | 關心 | I just wish + 從句的完整願望句 |
| 4 | we give, and we give, and we give | 抱怨 | 重複遞進的抱怨節奏 |
| 5 | He doesn't have anyone | 辯解 | anyone 省略 else 的口語用法 |
| 6 | We thought you were different. But I guess it was just the coma. | 感情 | 打破幻想的萬用句型 |
| 7 | THAT'S TOO MUCH INFORMATION!! | 吐槽 | 切斷私人話題的招牌句（TMI） |
| 8 | You can say that because she's not your mom. | 家庭 | 邏輯成立但語氣冷淡的反擊 |
| 9 | the guy's a secondary character, a complication you eventually kill off | 職場／人生 | 寫作術語雙關 |
| 10 | What is with you tonight? | 關心 | 溫和的「你怎麼了」 |
| 11 | This is the way that I find out. Most moms use the phone. | 家庭 | the way (that) + 句子的定語從句 |
| 12 | In Bizarro World!! You broke the code! | 朋友 | 自創規矩 + 文化梗反轉 |
| 13 | knowledge is a tricky thing | 朋友 | 用抽象名詞迴避直接回答 |
| 14 | the forbidden love of a man and his door | 朋友 | 誇張標題式幽默 |
| 15 | Thought I'd give it a shot. | 自我介紹 | 謙虛地介紹嘗試 |

---

## Anki 卡片（自动产出）



<!--CARDS-->



---

## 跨連結 (Wikilinks)

- [[chandler]] — 42 行，與母親的關係主線、「THAT'S TOO MUCH INFORMATION!!」、「grow up and start being a mom」
- [[ross]] — **本集台詞最多（62 行）**，酒後親吻、Joey Code 事後崩潰、Rachel 的 Paolo 心結
- [[monica]] — 41 行，「Woo-woo!」事件、Coma Guy 照護線、Rachel 的小說初稿
- [[phoebe]] — 40 行，Coma Guy 照護線、「We thought you were different」收尾、Central Perk 唱歌
- [[joey]] — 32 行，Joey Code 理論、「knowledge is a tricky thing」、偷聽門縫
- [[mrs-bing]] — **本集 28 行**，暢銷小說家、Nora Tyler Bing、「secondary character」（建獨立頁）
- [[rachel]] — 19 行，開始寫小說《A Woman Undone》、Paolo 與 Ross 的心結
- [[coma-guy]] — **本集 7 行**，被卡車撞倒的陌生人，醒來後不認人（建獨立頁）
- [[paolo]] — 本集 3 行，義大利語打招呼（低於門檻，累積行數見 [[minor-characters]]）
- [[jay-leno]] — 本集 4 行，電視訪談主持人（累積行數見 [[minor-characters]]）
- [[contractions]] — y'know 17 次 / gonna 9 次 / c'mon 6 次
- [[slangs]] — break the code / Bizarro World / too much information / kill off / secondary character
- [[phrasal-verbs]] — look at ×3 / grow up ×3 / talk to ×2 / find out ×2
- [[hedges]] — I guess / Maybe nobody's tried this / I just wish
- [[discourse-markers]] — Yeah / Oh my God / You know
- [[fillers]] — y'know 在本集 17 次，是填充物的高頻用法
- [[cultural-references]] — Weekend At Bernie's / Showtime HBO Cinemax / Kung Pow Chicken / Miss Mistress Bitch / Bizarro World / Etch-a-Sketch
- [[patterns/small-talk]] — 「What is with you tonight?」的關心式開場
- [[patterns/disagreeing]] — 「You can say that because she's not your mom.」的邏輯反擊
- [[patterns/apologizing]] — Mrs. Bing 的道歉段落（「it was stupid / I'm sorry / Are we okay now?」）
- [[s01e10]] — 上一集

## 我的笔记

- 本集 15 張難度分布：A2=4, B1=8, B2=3（Pattern C — 3 條主線各 5 張）
  - 主線 1（Monica & Phoebe / Coma Guy）5 張
  - 主線 2（Chandler & Mrs. Bing）5 張
  - 主線 3（Ross / Joey / Rachel）5 張
- **本集是 S01 第一集有「家長角色」的一集**：Mrs. Bing 的 28 行台詞全部是喜劇金礦，而她真正厲害的地方是**用寫作術語分析真實人生**（secondary character / kill off / a complication）——一個暢銷小說家在酒桌上記得「People will not turn three hundred twenty-five pages for a Paolo」，把 Paolo 定性為配角並當場指定 Ross 才是主角
- **Coma Guy 線是 S01 最乾淨的喜劇結構**：兩個女人靠想像力把一個陌生昏迷者填滿成完美戀人（lawyer who teaches sculpting, can dance），再用一句「But I guess it was just the coma.」把整個幻想拆掉。**「We thought you were X. But I guess it was just Y.」是本集最值得記的句型**
- **Chandler 的三段式冷嘲**是本集的笑點骨架：「That was way too much information」→「You can say that because she's not your mom」→「This is the way that I find out. Most moms use the phone.」。**他最後對媽媽說「When are you gonna grow up and start being a mom?」是 S01 為止最成熟的一次親子衝突**——他抱怨了 42 行，終於給出一句真正的請求
- **Joey 的「Joey Code」是本集最成功的原創概念**：Sisters are okay, maybe a hot-lookin' aunt... but not a mom, never a mom! 這套「分級的道德規範」完全符合 Joey 的人設，也讓「break the code」成了可重用的口語表達
- **Ross 的秘密線靠「迴避」推進**：Joey 的「knowledge is a tricky thing」是最典型的模糊化回應——不承認、不否認、把責任推給「知道這件事本身很複雜」。Chandler 對這種迴避的容忍度是零
- 副角色門檻判定：Mrs. Bing(28行)、Coma Guy(7行) 建獨立頁 ✅；Paolo(3行)、Jay Leno(4行) 行數累積中，收在 [[minor-characters]]
"""

if __name__ == "__main__":
    raise SystemExit(main())
