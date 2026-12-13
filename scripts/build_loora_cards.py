#!/usr/bin/env python3
"""Generate the Loora Anki card file.

Format follows the Friends vault convention (verified working with the
Obsidian_to_Anki plugin):

    START
    English9Qs          <-- EXACT note type name, first line of the block
    title: ...
    ...
    Q1: <question>
    A1: <answer>
       <blank>
       ▸ Q2: <question>
       A2: <answer>
       ▸ Q3: ...
    ...
    t1: <slug>
    END

The Note Type has 37 fields and 9 card templates (Q1..Q9).  Only Q1/A1/t1 are
live, so each block yields ONE Anki card; the extra Q/A pairs live inside the
A1 field as labelled groups.  This is exactly how the Friends episode pages
are written.
"""
import re, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else \
    "/mnt/e/Languages/English/Loora/Loora-Spoken-English-Anki.md"

CARDS = [
 # ---------------------------------------------------------------- 1
 dict(
  title='Loora A1 - "I\'ve heard about it, actually"（句群 1 開場）',
  topic='Loora-Chunks', difficulty='A2',
  pronunciation='/aɪv hɪrd əˈbaʊt ɪt ˈæktʃuəli/',
  content=(
   '你的原句被拆成 5 個碎片、跨 17 秒：「Yes, I hear about that as」→「New French cuisine」→「where use」→「molecular」→「Misology」。'
   '**建議版：「I\'ve heard about it, actually. It\'s kind of a new French cuisine where they use molecular mixology.」** '
   '三個錯誤：① `hear about` 要用過去式 **heard**（聽過某件事 → 現完成式）② 「New French cuisine」是孤立名詞片語，缺動詞 '
   '③ `where use` 缺 be 動詞。💡 **這是全場最典型的逐字翻譯案例** —— 合成一句後，語速立刻從 59 wpm 回到正常。'),
  example=(
   '你的錄音 14.14s→31.16s（5 個碎片，17 秒）→ Loora 在 38.15s 回應：「Did you mean mixology? '
   'Molecular mixology is fascinating because it combines science with cocktails.」'),
  t1='ive-heard-about-it-actually',
  qa=[
   ('Loora 問「Have you heard about molecular mixology?」你該怎麼回答才是一整句？',
    "'I've heard about it, actually. It's kind of a new French cuisine where they use molecular mixology.'（我有聽過，其實。像是一種新的法式料理，他們用分子調酒。）— [意群: I've heard about it, actually. / It's kind of a new French cuisine / where they use molecular mixology.]",
    'Oh, that sounds interesting.（更短）/ I\'ve come across it before.（換說法）',
    'I hear about that.（時態錯：聽過某件事要用 heard）'),
   ('「New French cuisine」獨立成句有什麼問題？怎麼補成完整句？',
    "'It's kind of a new French cuisine.'（它算是有一種新的法式料理。）— [意群: It's kind of a new French cuisine.]",
    "It's like a new type of French cuisine.（換句型）/ It reminds me of a new French cuisine.（換角度）",
    'New French cuisine.（沒有動詞的孤立片語）'),
   ('「where use」缺了什麼？正確說法是？',
    "'where they use molecular mixology.'（他們用分子調酒的地方。）— [意群: where they use molecular mixology.]",
    'where they apply molecular mixology.（換動詞）/ which is where they use molecular mixology.（加關係子）',
    'where use.（缺主詞 he/she/they 和 be 動詞）'),
   ('「molecular」「Misology」分開兩個詞唸有什麼問題？',
    "'molecular mixology'（分子調酒）— [當成一個單位的名詞片語一次講完]",
    'molecular gastronomy（分子美食，換詞）/ avant-garde mixology（換說法）',
    'molecular / Misology（拆成兩個孤立單詞；拼字也要注意是 mixology 不是 misology）'),
   ('「Yes, I hear about that as」裡的「hear about」時態應該怎麼改？為什麼？',
    "'I've heard about it'（我有聽過）— [用現在完成式 because 「聽過某件事」是過去發生、現在仍然成立的狀態]",
    "I've heard of it.（更短，hear of = 聽說）/ I came across it.（換說法）",
    'I hear about that.（一般現在式表示習慣或正在聽）'),
   ('Loora 問的是「What do you think about that?」，哪個開頭能直接回答問題而不像在點頭？',
    "'I've heard about it, actually.'（我有聽過，其實。）— [直接給內容 + actually 讓語氣自然]",
    "Oh, that's interesting.（轉折式）/ Right, so...（承接式）",
    'Yes, I hear about that.（點頭機器式開頭）'),
   ('這句的意群怎麼切？切錯會發生什麼事？',
    "'[I've heard about it, actually.] [It's kind of a new French cuisine] [where they use molecular mixology.]' — [三個意群，組間只停 0.2 秒，整句約 4 秒]",
    '可以合併前兩組變兩組，但**絕對不要每個詞切一組**',
    '逐字切法 [I\'ve.] [heard.] [about.] [it.]（回到逐字翻譯）'),
   ('你原本 17 秒講完這句主要慢在哪裡？',
    '每個詞之間停 0.5–1 秒 —— 中間有 4 秒和 3 秒的停頓。**合成整句後只需約 4 秒，省下 13 秒。** — [這就是「輸出單位太碎」的核心]',
    '慢的時候先在意群層級呼吸，不要在詞的層級',
    '「講快一點」（會讓你更慌、拆得更碎）'),
  ]),
 # ---------------------------------------------------------------- 2
 dict(
  title='Loora A2 - "something was organized by other material"（句群 2 原理）',
  topic='Loora-Chunks', difficulty='B1',
  pronunciation='/ˈsʌmθɪŋ wəz ˈɔːrɡənaɪzd baɪ ˈʌðər məˈtɪriəl/',
  content=(
   '你的原句：「I think it will change the shape of the food and」→「the some some」→「something were organized by other material that\'s」。'
   '**建議版：「I think it will change the shape of the food, something was organized by other material.」** '
   '① `were → was`：`something` 是單數不可數名詞，動詞要用單數 ② 自我修正 `some some` 應改成「停頓 + 重述整句」 '
   '③ 句子結尾的 `and` / `that\'s` 是懸空連接詞，母語者會用句號收尾。'
   '✅ **`will` 這裡用對了** —— 「我認為這項技術會改變食物形狀」講的是未來影響，是很好的對照組。'),
  example=(
   '你的錄音 71.21s→101.82s。Loora 在 101.82s 接：「Are you curious about how these changes can enhance the flavors in a drink?」'),
  t1='something-was-organized-by-other-material',
  qa=[
   ('「something were organized」的主謂一致錯在哪？正確是？',
    "'something was organized'（某種東西被組織／被組裝起來）— [something 是單數不可數名詞 → 動詞用 was]",
    'something was put together（口語化）/ something was assembled（技術感）',
    'something were organized.（主謂不一致）'),
   ('「I think it will change the shape of the food and」結尾的「and」有問題嗎？',
    "'I think it will change the shape of the food,'（我認為這會改變食物的形狀，）— [用逗號收尾或換成句號；懸空的 and 會讓聽眾等你補完]",
    'I think it will change the shape of food.（去掉 the）/ It\'ll change the shape of the food.（縮寫）',
    '...change the shape of the food and（懸空 and）'),
   ('「the some some」是什麼現象？母語者會怎麼處理？',
    "自我修正重複。**母語者的做法是停頓 + 重述整句**，例如 'the... some—' 或直接從那個詞重新完整說一遍。 — [重複單字會讓聽眾以為你在問 \"some? some?\"]",
    "停頓代替重複：'the… some—'",
    "'the some some'（原樣重複）"),
   ('這句裡的「will」用得對嗎？',
    '✅ 對的。「我認為這項技術會改變食物的形狀」指的是未來影響，will 正確。 — [這句可以當作對照組，跟 Loora 的 \'changes can enhance the flavors\' 對照]',
    'I think it will change...（保留）/ It\'s going to change the shape of the food.（更口語）',
    '描述「此刻這杯的狀態」時誤用 will（那種情況要用 would / is）'),
   ('「by other material」在這裡的意思是？',
    "'by other material'（用其他材料）— [by 表示「用／以某種方式」]",
    'from other materials（換介詞，語意略不同）/ using different materials（更明確）',
    'with other material（with 是「帶著」，不合這裡的語意）'),
   ('這兩句合併後的意群怎麼切？',
    "'[I think it will change the shape of the food,] [something was organized by other material.]' — [兩個意群，各一口氣唸完]",
    '也可切三組，把 something was organized 與 by other material 分開',
    '逐字切 [I] [think] [it] [will] [change]...'),
   ('「the some some」那一段每詞平均 1.51 秒，代表什麼問題？',
    '代表**這個詞你還沒從記憶裡取出來**（輸出單位是單詞）。這是「逐字翻譯」的局部症狀，不是「卡頓」。 — [卡頓是整段停住；這裡是每個詞都在慢]',
    '練習法：把整句寫下來，用 / 標意群邊界，照著唸 10 次',
    '誤以為「多練就快了」（不解決檢索問題）'),
   ('你的原句「something were organized by other material that\'s」末尾的「that\'s」後面接什麼？',
    "接續句（你原本想說 something was organized by other material that's...）。**母語者會在句子結束時停住，而不是用 that's 懸吊。** — [that's 後面接的是「東西」而不是「關係子句」就已經語法錯了]",
    'something was organized by other material.（直接收尾）',
    '留一個沒有補語的 that\'s 在句尾'),
  ]),
 # ---------------------------------------------------------------- 3
 dict(
  title='Loora A3 - "I wonder how it has enhanced the flavors"（句群 3 追問）',
  topic='Loora-Chunks', difficulty='B1',
  pronunciation='/aɪ ˈwʌndər haʊ ɪt həz ɪnˈhænst ˈfləvərz/',
  content=(
   '你的原句：「yes I wonder know how how it」→「has enhanced the flavors in a drink could you tell me more about it」。'
   '**建議版：「I wonder how it has enhanced the flavors in a drink. Could you tell me more about it?」** '
   '① `know how how` 是自我修正重複，而且 `I wonder` 本身已含「想知道」，**不需要再說 know** '
   '② 兩個句子黏在一起沒有斷開 —— 母語者靠**語調下降**標示句界，不是靠停頓。'
   '✅ **問句能力是你的強項** —— 三次追問句型全部正確。'),
  example=(
   '你的錄音 115.80s→133.61s。Loora 在 140.65s 回應：「Molecular mixology enhances flavors by using techniques that change the drink\'s components, like altering textures or adding air to create bubbles.」'),
  t1='i-wonder-how-it-has-enhanced-the-flavors',
  qa=[
   ('「I wonder know how how it」中的「know」為什麼不需要？',
    "'I wonder how it...'（我想知道它怎麼...）— [wonder 本身已含「想知道、好奇」的語意，後面直接接 how 引導的子句]",
    "I'm curious how it...（換動詞）/ I'd love to know how it...（換說法）",
    'I wonder know how...（重複語意）'),
   ('「has enhanced the flavors in a drink could you tell me more about it」有什麼問題？',
    "兩個句子黏在一起，沒有句界。修正：'...in a drink. Could you tell me more about it?' — [用句號分開，靠語調下降標示句界]",
    "'...in a drink — could you tell me more about it?'（用破折號，語意有從屬）",
    "'in a drink could you tell me more'（讀起來像一個超長句）"),
   ('「Could you tell me more about it?」是什麼句型？',
    '請求句型（request）。**這是你已經會的結構** ✅ — [在 Loora 對話裡你成功問出三次追問]',
    'Could you go a bit deeper into that?（更正式）/ Tell me more about it.（直接）',
    'You tell me more about it.（祈使句，對 AI 客服可用但語氣較硬）'),
   ('這句的意群切分？',
    "'[I wonder how it] [has enhanced the flavors in a drink.] [Could you tell me more about it?]' — [三個意群。注意第一組只有 4 個詞，是因為 \"I wonder\" 是固定起頭]",
    '也可 [I wonder how it has enhanced] [the flavors in a drink.] [Could you tell me more about it?]',
    '每個詞切一組'),
   ('「Could you tell me what\'s your favorite cocktail?」是什麼語氣？跟直接問有什麼差異？',
    "這是**反問（tag question）**，隱含「你應該已經告訴過我了吧」。直接問 'What's your favorite cocktail?' 就是純粹的提問。 — [英語口語裡 tag question 有時帶一點點「你應該知道」的壓力]",
    'Which cocktail do you recommend?（換成建議型）',
    'You already told me your favorite cocktail, right?（真的反問句會顯得彆扭）'),
   ('「Could you tell me more about it」之後那個 0.51 秒的停頓代表什麼？',
    '那是**你在句尾停頓等回應**，不是卡頓。整場你只有 3 處句內卡頓。 — [用來對照：句尾停頓是正常的，句中停頓才是問題]',
    '母語者也會在句尾停',
    '把句尾停頓當成需要修正的錯誤'),
   ('Loora 後來用了「techniques that change the drink\'s components」這個說法，你要怎麼借用？',
    "'techniques that change the drink's components'（改變飲料成分的技術）— [Loora 的用詞直接拿來用，是最省力的進步方式 —— 你們已經在同一個話題上]",
    "techniques that alter textures（換其中一項）/ ways of changing the drink's components（換句型）",
    '硬翻成中文再翻回英文（就是你目前的模式）'),
   ('這句為什麼是「好的追問」？跟「逐字翻譯」差在哪？',
    '因為它**有完整的框架可以直接套**：I wonder how... / Could you tell me more about...。**框架好 = 檢索成本低 = 說得快。** — [對照你的最後一句 13.7 秒講 11 個詞，也是因為是回答提問、有現成框架]',
    '練習法：把常用框架寫成模板，背模板',
    '沒有框架時逐字往外搬'),
  ]),
 # ---------------------------------------------------------------- 4
 dict(
  title='Loora A4 - "What I like most about it is the strawberry flavor"（句群 4 最愛調酒）',
  topic='Loora-Chunks', difficulty='A2',
  pronunciation='/wʌt aɪ laɪk moʊst əˈbaʊt ɪt ɪz ðə ˈstrɔːbəri ˈfleɪvər/',
  content=(
   '你的原句：「Yes, my favorite cocktail is frozen daiquiri,」→「strawberry」→「Yes,」→「the one I like most about is the strawberry flavor.」'
   '**建議版：「My favorite cocktail is the frozen strawberry daiquiri. What I like most about it is the strawberry flavor.」** '
   '① `the one I like most about is X` → 固定句型 **what…is…** ② `strawberry` 應該接在 `frozen daiquiri` 前面，不要獨立成段 '
   '③ 句首 `Yes` 刪掉，直接給內容。💡 **Loora 問的是「strawberry flavor」，你應該把 strawberry 放進名詞片裡一次講完**，不然對方要回推。'),
  example=(
   '你的錄音 167.62s→210.00s。Loora 在 188.67s 問：「What do you like most about the strawberry flavor?」→ 你答 Yes, / the one I like most about is the strawberry flavor. → Loora 在 216.40s 回應：「Strawberry flavors are so refreshing.」'),
  t1='what-i-like-most-about-it-is',
  qa=[
   ('「the one I like most about is the strawberry flavor」語序錯在哪？怎麼改？',
    "'What I like most about it is the strawberry flavor.'（我最喜歡它的地方是草莓味。）— [固定句型 what + 主語 + is + 補語]",
    'The thing I like most about it is the strawberry flavor.（換說法）/ What I love most is the strawberry flavor.（更短）',
    'The one I like most about is...（語序不成立）'),
   ('為什麼「strawberry」不該獨立成一段？',
    "應該直接接進名詞片語：'the frozen strawberry daiquiri' — [拆開講會讓對方要回推「哪裡的草莓？」；Loora 問的就是 strawberry flavor，把它放進去最直接]",
    'the strawberry frozen daiquiri（也可以，但 frozen 在前更常見）',
    "'frozen daiquiri, strawberry'（順序倒置，聽起來像在補字）"),
   ('單獨一個「Yes,」（197.35s，停 1.34 秒）有什麼問題？',
    '這是「點頭機器式」開頭，而且停頓後才接內容，聽起來不自信。**直接刪掉。** — [「Yes,」後面接的應該是實質內容，不是又一個停頓]',
    '用 actually / Right, / Oh, 承接',
    "'Yes,'（單獨成段）"),
   ('「My favorite cocktail is the frozen strawberry daiquiri」的結構是什麼？',
    "主語 + be 動詞 + 表語：'My favorite cocktail' + 'is' + 'the frozen strawberry daiquiri' — [練習法：開口前先用 1 秒排好「主語 + 動詞 + 補語」]",
    "My go-to cocktail is...（更口語）/ I'd say the frozen strawberry daiquiri is my favorite.（換句型）",
    'My favorite cocktail is frozen daiquiri, strawberry.（片段堆疊）'),
   ('「frozen daiquiri」在這裡為什麼用 the？',
    "'the frozen strawberry daiquiri'（這杯特定的草莓凍代基里）— [第一次提到但已經特指那一杯 → 用 the；泛指「所有凍代基里」才用 a/an 或複數]",
    'a frozen strawberry daiquiri（泛指一杯）',
    '用複數 frozen daiquiri 卻不加 s（後面有專項卡）'),
   ('這兩句的意群切分？',
    '[My favorite cocktail is the frozen strawberry daiquiri.] [What I like most about it is the strawberry flavor.] — [兩組各約 3 秒，比原本 22 秒省一半]',
    '可切三組：[My favorite cocktail] [is the frozen strawberry daiquiri] [What I like most about it is the strawberry flavor.]',
    '逐字切 [My] [favorite] [cocktail] [is]...'),
   ('「What I like most about it is X」這個句型還能用在哪些地方？',
    "任何「我喜歡某人某物哪一點」的場景：'What I like most about him is his sense of humor.' / 'What I like most about this place is the service.' — [高頻句型，母語者很愛用]",
    'The thing I like most about it is...（口語變體）',
    'The most I like about it is...（錯誤變體）'),
   ('這段原本 22 秒、意群版只要 6 秒，省下的時間從哪來？',
    '從**消除輪次間的停頓**。原來 22.3 秒是純語音、但加上輪次間空隙是 42.4 秒 —— 中間有 23 秒在等自己的下一個詞。 — [這是「逐字翻譯」最貴的代價]',
    '練習法：把整句寫下來，用 / 標意群，唸 10 次',
    '靠「多說話」練習（不解決檢索問題）'),
  ]),
 # ---------------------------------------------------------------- 5
 dict(
  title='Loora A5 - "floral or fruity aromas would be perfect"（句群 5 風味偏好）',
  topic='Loora-Chunks', difficulty='B1',
  pronunciation='/flɔːrəl ɔːr ˈfruːti əˈroʊməz wʊd biː ˈpɜːrfɪkt/',
  content=(
   '你的原句：「yes I sometimes tried coffee mixed tea」→「and with some milk」→「I like subtle more subtle in my drinks,」→「but flower or fruit aroma will be perfection.」'
   '**建議版：「I sometimes make coffee tea — coffee mixed with tea and a little milk. I like more subtle flavors in my drinks, and floral or fruity aromas would be perfect.」** '
   '① **tried→try**：講習慣用一般現在式（中文「我曾經試過」讓你下意識用過去式）② **缺 with**：`A mixed with B` 是固定結構 '
   '③ **will→would**：描述「此刻這杯（若這樣調）會是完美的」用 would ④ `flower`→**floral**、`fruit`→**fruity**（形容詞）'
   '⚠️ **這輪每詞 1.75 秒，是你全場最慢的一句。**'),
  example=(
   '你的錄音 231.00s→282.64s。Loora 在 287.40s 回應：「Subtle flavors make drinks so enjoyable. I also love when there\'s a hint of floral or fruity aroma.」—— 她用的正是 floral / fruity。'),
  t1='floral-or-fruity-aromas-would-be-perfect',
  qa=[
   ('「I sometimes tried coffee mixed tea」有哪兩個錯？',
    "① 時態：'I sometimes **try**'（講習慣用一般現在式）② 缺介詞：'coffee mixed **with** tea' — [中文的「我曾經試過」會讓你下意識用過去式，但英文講習慣是一般現在式]",
    'I sometimes make coffee tea...（用 make 更好）/ I sometimes have coffee mixed with tea.（換動詞）',
    'I sometimes tried coffee mixed tea.（兩個錯都在）'),
   ('「A mixed with B」是什麼固定結構？',
    "'coffee mixed with tea'（咖啡混茶）— [英文說兩物混合一定要用 with；介詞缺了句子就不成立]",
    'coffee and tea combined（換說法）/ tea and coffee mixed together（更口語）',
    'coffee mixed tea.（缺 with）'),
   ('「but flower or fruit aroma will be perfection」有哪兩個錯？',
    "① **will→would**（描述此刻狀態用 would / is，will 是「將來會」）② **flower→floral、fruit→fruity**（要用形容詞修飾 aroma）— [這兩點 Loora 自己都說對了：'floral or fruity aroma'，直接借用]",
    "'but a floral or fruity aroma would be perfect.'（加冠詞更完整）/ 'and floral or fruity aromas would be perfect.'（複數 aroma 配複數）",
    "'flower or fruit aroma will be perfection.'（兩個錯都在）"),
   ('「will be」和「would be」差在哪？怎麼判斷？',
    '**will** = 說話當下決定或已知的未來（將來會）；**would** = 假設、委婉、描述當下的評價。描述「這樣調會是完美的」→ would。 — [Loora 自己的說法：\'its sweetness complements the savory flavors\' / \'the mint freshness can balance the richness\' —— 都在講性質，用 would / can]',
    "'...is perfect.'（更直接）/ '...would be just right.'（換說法）",
    '在描述當下性質時用 will'),
   ('「I like subtle more subtle in my drinks」的問題是什麼？怎麼改？',
    "'I like more subtle flavors in my drinks'（我喜歡酒裡比較細緻的風味）— [subtle 重複是自我修正；而且要補上 flavors 才完整]",
    'I like more delicate flavors in my drinks.（換同義詞）/ I prefer subtler flavors.（換句型，副詞）',
    'I like subtle more subtle in my drinks.（重複 + 缺名詞）'),
   ('「a little milk」比「some milk」好在哪？',
    "'a little milk'（一點點牛奶）— [some 語意是「某些」，a little 才是「一點點」的量；Loora 用 'a hint of'，也可以]",
    'a touch of milk（更文雅）/ a splash of milk（更口語，強調量少）',
    'some milk（量詞語意不對）'),
   ('這輪的意群切分？怎麼處理破折號？',
    "'[I sometimes make coffee tea — coffee mixed with tea and a little milk.] [I like more subtle flavors in my drinks,] [and floral or fruity aromas would be perfect.]' — [破折號用來解釋前面那個詞，母語者靠破折號的語調而不是停頓]",
    '可拆兩組：把破折號後的解釋併入第一組',
    '破折號前後各停 2 秒（會斷掉解釋的連結）'),
   ('這輪每詞 1.75 秒代表什麼？優先練哪一句？',
    '代表**這段的詞你還沒從記憶取出來** —— 「floral」「fruity」「aroma」這些專業詞是檢索瓶頸。**優先練這句**：把 \'and floral or fruity aromas would be perfect\' 寫下來唸 20 次。 — [專業詞彙是你敢講、但還沒變成主動詞彙的部分]',
    "用 Loora 的原句當模板：'floral or fruity aroma'",
    '放棄專業詞彙只講簡單詞（會失去原本的優勢）'),
  ]),
 # ---------------------------------------------------------------- 6
 dict(
  title='Loora A6 - "drinks with subtle, not too strong aromas"（句群 6 香氣）',
  topic='Loora-Chunks', difficulty='B1',
  pronunciation='/drɪŋks wɪð ˈsʌbtl nɒt tuː strɔːŋ əˈroʊməz/',
  content=(
   '你的原句：「yes I like the no notes aroma from the drink」。**建議版：「I like drinks with subtle, not too strong aromas.」** '
   '`no notes` 有歧義 —— 對方會理解成「完全沒味道」。🔍 **Loora 的回應就是證據**：她說 *"drinks with subtle notes and **no strong aroma**"* —— '
   '她額外加了一句來釐清，代表你的原話被理解成「沒有味道」。改成 `not too strong` 就完全不會有歧義，而且直接和她的用詞對上。'
   '💡 **Loora 說的「let the flavors shine through」（讓風味透出來）超美，下次直接用。**'),
  example=(
   '你的錄音 332.51s。Loora 在 350.16s 回應：「It sounds like you appreciate drinks with subtle notes and no strong aroma that can really let the flavors shine through.」'),
  t1='drinks-with-subtle-not-too-strong-aromas',
  qa=[
   ('「no notes aroma」為什麼會讓對方誤解？怎麼改？',
    "'drinks with subtle, not too strong aromas'（帶有細緻、不太濃郁香氣的酒）— [no notes 會被讀成「完全沒味道」；改成 not too strong 就精確了]",
    "I like drinks that aren't too strongly flavored.（換句型）/ I prefer a light aroma.（更短）",
    'I like the no notes aroma.（語意歧義）'),
   ('怎麼從對方的回應判斷你的原句有歧義？',
    '對方**加了釐清用的子句** —— 她說 \'and **no strong aroma**\'，這句是為了修正你原話可能的理解。**對方主動補充 = 你的原句有歧義的證據。** — [這個技巧在真實對話裡很好用：聽對方有沒有重述你的意思]',
    '也可以聽對方有沒有改用不同詞彙',
    '忽略對方的釐清句，以為對方在講新資訊'),
   ('「not too strong」和「no strong」差在哪？',
    "'not too strong'（不太濃）— [有程度，暗示「有一點但不多」；no strong 是「完全沒有濃的」，語氣更絕對]",
    "a bit light（更口語）/ on the lighter side（更口語）",
    'no strong aroma（對方聽到的版本 — 語氣過頭）'),
   ('Loora 說的「let the flavors shine through」怎麼用？',
    "'let the flavors shine through'（讓風味透出來）— [這是 Loora 自己用的超美表達，你們在同一個話題上，直接拿來用是最省力的進步]",
    'bring out the flavors（換說法）/ let the aroma come through（換重點）',
    '硬翻成「讓味道跑出來」（中式直譯）'),
   ('「subtle」和「delicate」在描述香氣時有什麼差別？',
    "'subtle' 較常用，指「不強烈但有辨識度」；'delicate' 較文雅，指「精緻、不粗獷」。兩者都對，Loora 用的是 subtle。 — [Loora 在同一場對話裡也說過 'a hint of floral or fruity aroma'，hint（暗示、一點點）也是個好詞]",
    'a hint of floral aroma（用 hint，語意更準）/ a light floral aroma',
    '用 subtle 描述重量或體型（那是另一個用法）'),
   ('這句的意群切分？',
    '[I like drinks with subtle, not too strong aromas.] — [一個意群，10 個詞一口氣唸完，約 3 秒]',
    '可切兩組：[I like drinks with subtle,] [not too strong aromas.]',
    '逐字切 [I] [like] [drinks] [with]...'),
   ('描述「我喜歡某種香氣」還有哪些句型？',
    "I'm drawn to floral aromas. / I go for subtle flavors. / I'm a big fan of citrus notes. — [「I go for X」和「I'm drawn to X」是口語裡表達偏好的兩個萬用句型]",
    'I usually prefer something light on the nose.',
    'I like the aroma which is not strong.（關係子句繞圈）'),
   ('這句原本 10.3 秒，意群版只要 3 秒。差別在哪？',
    '原本每詞 1.03 秒 —— **你是在一個詞一個詞往外搬**，不是卡頓。合成一個意群後，節奏自然就對了。 — [這就是整份報告的核心結論]',
    '練習法：整句寫下來 + 標意群 + 唸 10 次',
    '「講快一點」（你會更慌）'),
  ]),
 # ---------------------------------------------------------------- 7
 dict(
  title='Loora A7 - "What\'s your favorite cocktail?"（句群 7 提問）',
  topic='Loora-Chunks', difficulty='A2',
  pronunciation='/wʌts jʊr ˈfeɪvərɪt ˈkɒkteɪl/',
  content=(
   '你的原句：「could you tell me what\'s your favorite cocktail」——**這句本身完全正確**，結構好、發音清楚，是你的強項 ✅。'
   '唯一的小改進：這是**反問（tag question）**，隱含「你應該已經告訴過我了吧」。想更有自信就直接問：'
   '`What\'s your favorite cocktail?` 或 `Which cocktail do you recommend?` 💡 **兩種都可用，直接問更有自信感。**'),
  example=(
   '你的錄音 359.04s。Loora 在 368.85s 回應：「My favorite cocktail is a classic mojito. I love the refreshing mint and lime. What do you have a favorite way to enjoy frozen daiquiris?」'),
  t1='whats-your-favorite-cocktail',
  qa=[
   ('「Could you tell me what\'s your favorite cocktail?」是什麼句型？結構對嗎？',
    '✅ 結構完全正確。**這是請求句型 + 間接問句**（Could you tell me + what…），語法無誤，是你的強項。 — [你的三次追問句型全部正確，這一點要保持]',
    'Could you let me know your favorite cocktail?（更正式）',
    'Tell me what\'s your favorite cocktail.（祈使句，語氣較硬）'),
   ('「反問（tag question）」是什麼？為什麼直接問更有自信？',
    "Could you tell me what's your favorite cocktail? 隱含「你應該已經告訴過我了吧」。直接問 'What's your favorite cocktail?' 就是純粹的提問。 — [英語口語裡 tag question 有時帶一點點「你應該知道」的壓力]",
    'Which cocktail do you recommend?（換成建議型）',
    'You already told me your favorite cocktail, right?（真的反問句會顯得彆扭）'),
   ('提問別人最喜歡的調酒，還有哪些說法？',
    "What's your go-to cocktail? / What's your signature drink? / If you had to pick one, which would it be? — [go-to 是「最常點的」，signature 是「招牌的」，第三句最熱情]",
    'What do you always order?（更日常）',
    'What is your most liked cocktail by you?（被動式冗贅）'),
   ('這句的意群切分？',
    "[Could you tell me] [what's your favorite cocktail?]' — [兩個意群。第一組是固定的請求框架，第二組是實際問題]",
    "直接問版：[What's your favorite cocktail?]（一個意群）",
    '每個詞切一組'),
   ('Loora 回答你之後又問你「What do you have a favorite way to enjoy frozen daiquiris?」，這個句型值得學嗎？',
    '值得 —— 這是**反問變體的省略句**（把 do you have 縮掉成 what…?）＋ 非常日常的問法。**這是 Loora 教你的句子。** — [Loora 自己的英文比你母語化的部分更能直接套用]',
    'How do you usually enjoy frozen daiquiris?（更直接）',
    'What do you have the way to enjoy...（反問變體用錯）'),
   ('你問句時的 0.51 秒停頓要改嗎？',
    '**不用改。** 那是句尾停頓（等對方回答），整場你只有 3 處句內卡頓 —— 問句前的停頓是正常的思考時間。 — [要改的是「句子中間」的停頓，不是「句子結束」的停頓]',
    '母語者也會在問句前停一下',
    '把所有停頓都當成要修的問題'),
   ('為什麼「問句能力」是你這場對話的強項？',
    '因為問句是**有固定框架的**：Could you tell me… / Could you give me… / What do you… / Which… — 有框架 = 檢索成本低 = 說得快。**這正好證明「框架化」是對的方向。** — [對照你的最後一句 13.7 秒講 11 個詞、零錯誤，也是因為是回答提問、有框架可套]',
    '把這些框架寫成模板背下來',
    '問句框架背熟、陳述句卻還在逐字翻譯'),
   ('你的問句有沒有語氣問題？',
    '沒有。**整場 3 次提問全部自然、禮貌、零錯誤**，Loora 每次都順利回答。**這部分完全不用改。** — [把力氣花在陳述句的意群輸出上]',
    '可以加 "Would you mind..." 更委婉，但非必要',
    '為了顯得禮貌而把句子搞複雜'),
  ]),
 # ---------------------------------------------------------------- 8
 dict(
  title='Loora A8 - "pork ribs roasted with frozen daiquiri"（句群 8 台灣餐酒）',
  topic='Loora-Chunks', difficulty='B1',
  pronunciation='/pɔːrk rɪbz ˈroʊstɪd wɪð ˈfroʊzn ˈdaɪkɪri/',
  content=(
   '你的原句被拆成 6 段、跨 33.5 秒：「Yes,」→「always order frozen daiquiri」→「at Friday\'s, the famous American restaurant in Taiwan.」→「I always eat uh」→「pig rib roasted with」→「frozen daiquiri」。'
   '**建議版：「I always order frozen daiquiris at T.G.I. Friday\'s, the famous American restaurant in Taiwan. And I always eat pork ribs roasted with frozen daiquiri.」** '
   '✅ **這段內容超棒** —— 分享台灣的烤豬肋排配凍代基里，是很有價值的文化分享。**問題只在斷句**：'
   '① `Friday\'s` → **T.G.I. Friday\'s**（品牌正式寫法不加撇號）② `pig rib` → **pork ribs**（複數）'
   '③ `frozen daiquiri` 作可數名詞要加 **-s** ④ `uh` filler 用降調停頓取代。'),
  example=(
   '你的錄音 395.16s→428.70s。Loora 在 450.81s 回應：「Roasted pig ribs sound delicious! Do you think there\'s a special way to pair certain foods with cocktails for the best taste experience?」'),
  t1='i-always-eat-pork-ribs-roasted-with-frozen-daiquiri',
  qa=[
   ('「T.G.I. Friday\'s」的正確寫法是什麼？為什麼不要用 Friday\'s？',
    "T.G.I. Friday's（塔吉周五）— [品牌正式名稱**不加撇號**；'s 是所有格，不是縮寫。用撇號會讓人覺得是 \"Friday 的（東西）\"] — [小提醒：有很多品牌是這樣，引用時要查官方寫法]",
    "TGI Friday's（也常見，但完整正式寫法有點）",
    "Friday's（缺品牌名，看起來像一般餐廳）"),
   ('「pig rib」應該怎麼說？',
    "'pork ribs'（烤豬肋排）— [pig 作形容詞時要用 pork；ribs 是複數。你說的「肋排」本來就是多根，所以要複數]",
    "roasted pork ribs（加過去分詞）/ BBQ ribs（口語）",
    'pig rib（不可數感、語意不清）'),
   ('「frozen daiquiri」在這裡為什麼要加 s？',
    "'frozen daiquiris'（凍代基里）— [這裡是「我每次都點（好幾杯）凍代基里」，是可數名詞的複數。**泛指這種酒才不加 s。** — [Loora 自己說 'Frozen daiquiris are delicious' —— 她加了 s，直接對上]",
    'a frozen daiquiri（單數，指一杯）',
    '可數情境卻用單數'),
   ('「I always eat uh」的問題是什麼？怎麼改？',
    "'I always eat…'（我每次都吃…）— [uh 的 ASR 信心只有 0.01，太含糊。母語者要停頓時會用**降調停頓**（聲音往下掉），而不是發一個 filler 音]",
    'And I always order…（換動詞）',
    "'I always eat uh'（把 filler 留在句子裡）"),
   ('這段的意群切分？',
    "[I always order frozen daiquiris at T.G.I. Friday's, the famous American restaurant in Taiwan.] [And I always eat pork ribs roasted with frozen daiquiri.] — [兩個大意群，各 9 秒左右，比原本 33.5 秒省一大半]",
    "可切三組：[I always order frozen daiquiris] [at T.G.I. Friday's, the famous American restaurant in Taiwan.] [And I always eat pork ribs roasted with frozen daiquiri.]",
    '每個詞切一組'),
   ('這段原本 33.5 秒、其中純語音只有 26 秒、輪次間空隙 30.9 秒。問題出在哪？',
    '出在**你把一句話拆成 6 段，每段之間都在等自己的下一個詞** —— 中間那 30.9 秒空隙才是真的浪費。**這是整場最貴的一段。** — [對照：句群 1 是 17 秒，這段 33.5 秒，兩者都是同一個毛病]',
    '練習法：這段寫下來，標意群，唸 10 次',
    '靠「多說話」練（不解決檢索問題）'),
   ('描述「在某餐廳我通常點什麼」有什麼可複用的句型？',
    "I always order X at Y. / I always go for X at Y. / When I'm at Y, I always have X. — [「always + 動詞 + 具體事物」是自我介紹類話題的萬用框架，回答「你平常都吃什麼」零壓力]",
    'My go-to at Y is X.（更口語）',
    'In Y I always order X.（語序僵硬，中式直譯）'),
   ('分享文化／家鄉食物時，還有哪些能讓對方更容易聽懂的說法？',
    "① 先給食物名再給背景（'pork ribs roasted with frozen daiquiri'）② 加一句味道描述（'the mint freshness can balance the richness' —— 這是 Loora 說的，你可以學她的結構）③ 說明為什麼這樣配（'its sweetness complements the savory flavors'） — [Loora 在 519.09s 回應你時就是用這三層結構]",
    "What I love about it is…（接自己的最愛）",
    '一次丟出所有資訊不給對方接話的點'),
  ]),
 # ---------------------------------------------------------------- 9
 dict(
  title='Loora A9 - "I always pair roasted food with fresh cocktails"（句群 9 請求建議）',
  topic='Loora-Chunks', difficulty='A2',
  pronunciation='/aɪ ˈɔːlweɪz per roʊstɪd fuːd wɪð freʃ ˈkɒkteɪlz/',
  content=(
   '你的原句：「yes i always」→「pair the roasted food with fresh」→「cocktails.」→「Could you give me some」→「suggestions?」'
   '**建議版：「I always pair roasted food with fresh cocktails. Could you give me some suggestions?」** '
   '① `pair A with B` 是固定搭配，**A 前面不加 the**（英文的 pair 不用冠詞）② `cocktails.` 單獨成段、耗時 3.00 秒（**全場最慢單詞**）—— 要跟前面的 `fresh` 黏在一起 '
   '③ 句首 `Yes` 刪掉。✅ `Could you give me some suggestions?` 結構完全正確。'),
  example=(
   '你的錄音 488.89s→513.56s。Loora 在 519.09s 回應：「I suggest a fruity cocktail like a peach bellini — its sweetness complements the savory flavors well — or perhaps a mojito, as the mint freshness can balance the richness of the roasted dish.」'),
  t1='i-always-pair-roasted-food-with-fresh-cocktails',
  qa=[
   ('「pair the roasted food with fresh cocktails」有什麼錯？',
    "'pair roasted food with fresh cocktails'（用新鮮調酒搭配烤肉）— [**pair A with B 裡 A 不用冠詞 the**。英文的 pair 是「把 A 和 B 配在一起」，A 本身是泛指]",
    'I pair roasted food with fresh cocktails.（一般現在式）/ I always match roasted dishes with fresh cocktails.（換動詞）',
    'pair the roasted food with（多餘冠詞）'),
   ('「cocktails.」單獨成一段、耗時 3 秒，是什麼現象？',
    '**你把一個詞從名詞片語裡切出來單獨唸了** —— `fresh cocktails` 應該是一個整體。3.00 秒是全場最慢的單詞。把它跟 `fresh` 黏在一起立刻省下 2 秒。 — [孤立單詞是你 8 段 single-word runs 的一部分]',
    "練習法：唸 'fresh cocktails' 時一口氣唸完兩個詞",
    "'fresh … cocktails.'（中間停頓）"),
   ('「Could you give me some suggestions?」是什麼句型？',
    '請求句型（request），結構正確 ✅ — [give me some + 複數名詞，是很自然的請求框架]',
    'Could you recommend a few cocktails?（換動詞）/ What would you suggest pairing with it?（更具體）',
    'Give me some suggestions.（祈使句，對 AI 客服行但對真人較硬）'),
   ('「Yes, i always」開頭的問題？',
    "刪掉 'Yes,'，直接 'I always…' — [「點頭機器式」開頭 + 大小寫不一致（i 應該是 I）]",
    'I usually…（換頻率副詞）/ What I do is…（換句型）',
    "'Yes, i always'（Yes 開頭 + 小寫 i）"),
   ('這兩句的意群切分？',
    '[I always pair roasted food with fresh cocktails.] [Could you give me some suggestions?] — [兩個意群，約 6 秒，比原本 24.7 秒快四倍]',
    '可切三組：[I always pair roasted food] [with fresh cocktails.] [Could you give me some suggestions?]',
    '每個詞切一組'),
   ('「向對方要建議」還有哪些自然的問法？',
    "What would you recommend? / Which cocktail would pair well with it? / Any suggestions? / What goes well with roasted food? — [Loora 回答時用的是 'I suggest… or perhaps…'，她給了你兩個選項，你可以用 'Which of these would you recommend?' 追問]",
    'What are some good pairings for…?（換句型）',
    'What is your suggestion?（少了複數、不自然）'),
   ('這段原本 24.7 秒、純語音只有 17.5 秒。輪次間空隙 21.4 秒代表什麼？',
    '代表**你在等自己的下一個詞**，不是等對方回答。**每一次這樣的停頓，都是「先翻譯再說」的證據。** — [整場 10 個句群共 242.8 秒 wall clock，其中你的純語音只有 170.7 秒 —— 72 秒是停頓]',
    '意群化之後這類空隙會大幅減少',
    '誤以為「停頓多 = 英文不好」'),
   ('為什麼「請求建議」是你可以一直用的萬用句型？',
    '因為它**在幾乎任何對話場景都成立** —— 問餐廳、問旅遊、問穿搭、問 AI 客服都好用。**學會一個框架就能在無數場景重用。** — [這是「框架化學習」的價值：一個句型 → 多個場景]',
    'What would you suggest?（更短）',
    '每個場景都重新組句'),
  ]),
 # ---------------------------------------------------------------- 10
 dict(
  title='Loora A10 - "Peach Bellini sounds nice"（句群 10 結尾 最流利的一句）',
  topic='Loora-Chunks', difficulty='A2',
  pronunciation='/piːtʃ bəˈliːni saʊndz naɪs/',
  content=(
   '你的原句：「peach bellini sounds nice I also like this wine from Italy」——✅ **完整、自然、零錯誤**，11 個詞、13.7 秒。'
   '**這是你全場最好的一句。** 💡 **為什麼這句最流暢？因為它是「回答對方的提問」，你有現成的框架可以套。** '
   '唯一的改進：句號前加個 0.3 秒停頓，兩個句子分開會更清楚 —— '
   '[Peach Bellini sounds nice.] [I also like this wine from Italy.] **這一句就是「意群輸出可行的證明」。**'),
  example=(
   '你的錄音 542.20s。Loora 在 562.10s 回應：「Falinis are delightful, especially with that Italian wine. Great job sharing your thoughts today — your enthusiasm really shined through.」'),
  t1='peach-bellini-sounds-nice',
  qa=[
   ('為什麼這句是你全場最流暢的一句？',
    '因為它是**回答對方的提問**，Loora 剛剛推薦了 peach bellini，你有現成的框架（评價 + 補充自己的偏好）可以套。 — [框架好 = 檢索成本低 = 說得快。你整場 59 wpm，但這句單獨算接近 48 詞/分鐘的語流]',
    '也可以把這句當「回答類問題」的模板',
    '誤以為「這句好是因為句子簡單」（其實是因為有框架）'),
   ('這句的意群切分？',
    '[Peach Bellini sounds nice.] [I also like this wine from Italy.] — [兩個意群，中間停 0.3 秒。整句約 5 秒]',
    '可切三組：[Peach Bellini] [sounds nice.] [I also like this wine from Italy.]',
    '每個詞切一組'),
   ('「X sounds nice」是什麼句型？還能怎麼用？',
    "'X sounds nice'（X 聽起來不錯）— [用來接受別人的建議。用法：'That sounds great.' / 'That sounds delicious.' / 'I\'ll have to try that.' — **接受建議的萬用句型**，Loora 推薦東西時你可以一直用]",
    "That sounds good. / I'll give it a try.（更委婉）",
    'X is nice.（少了 sounds，少了那種「聽起來／感覺如何」的味道）'),
   ('「I also like this wine from Italy」的結構是什麼？',
    "主語 + 動詞 + 賓語 + 介詞短語：'I' + 'also like' + 'this wine' + 'from Italy' — [also（也）是加對話的關鍵詞，顯示你在回應對方的同時延伸]",
    'I also enjoy Italian wine.（換動詞）/ I like this Italian wine too.（換結構）',
    'I also like wine of Italy.（中式直譯）'),
   ('「這句是回答提問所以順」這件事，對你的練習策略意味著什麼？',
    '**把常用的回答框架寫成模板背下來。** 你不是沒有能力流暢表達 —— 你已經證明了（這句、還有三次問句）。**你的問題不是英文能力，是「沒有框架時的檢索成本」。** — [這是最重要的結論：這不是英文能力問題，是「先翻譯再說」vs「先用英文想」的習慣問題]',
    '練習法：把 10 個句群的建議版寫成模板，背模板',
    '靠「多練習」但沒有模板'),
   ('「這次對話的成績單」—— 哪些部分已經達標？',
    '✅ **詞彙**（敢用 frozen daiquiri、peach bellini、molecular mixology）✅ **問句能力**（3 次提問全部正確）✅ **填充詞控制**（全场只有 uh×1、like×4）✅ **卡頓控制**（句內只有 3 處） — [這四項都不用改]',
    '練習時把注意力放在唯一要改的那項',
    '因為語速慢就全面否定自己的英文'),
   ('唯一要改的一項是什麼？',
    '**輸出單位：從「詞」換成「意群」。** 把停頓的單位從詞換成意群，你的 59 wpm 會直接跳到 130+，聽起來會完全不一樣。 — [這是整份報告的唯一結論，其他都是細節]',
    '練習法：寫下意群切分，唸 10 次，讓它變成肌肉記憶',
    '「講快一點」（會更慌、拆得更碎）'),
   ('下次跟 Loora（或任何 AI 客服）對話前，先準備什麼？',
    "準備 **5–8 個回答框架**：① 評論 + 補充偏好（'X sounds nice. I also like Y.'）② 請求建議（'Could you give me some suggestions?'）③ 表達偏好（'I go for subtle flavors.'）④ 描述習慣（'I always order X at Y.'）⑤ 追問（'Could you tell me more about it?'） — [有了框架，輸出自然就會變成意群]",
    '每次對話前花 1 分鐘寫下 5 個框架',
    '什麼都不準備就開始講'),
  ]),
 # ---------------------------------------------------------------- B1
 dict(
  title='Loora B1 - 意群化：把停頓單位從「詞」換成「意群」',
  topic='Loora-Chunks', difficulty='B1',
  pronunciation='/ˈtʃʌŋks ˈjuːnɪts/',
  content=(
   '**整場對話唯一的核心問題。** 你的診斷不是「卡頓」（句內只有 3 處），而是**逐字翻譯** —— 每個詞之間停一下。'
   "❌ 你的模式（每詞停 0.5–1 秒）：'I've heard about that. It's like... a new... French cuisine... where they use... molecular mixology.' "
   "✅ 意群模式（每組一口氣，組間只停 0.2 秒）：**[I've heard about that.] [It's like a new French cuisine] [where they use molecular mixology.]** "
   '📊 **數字對照**：8 個句群原本合計 134.5 秒 → 意群版約 36 秒。**省下的 98 秒，就是「聽起來不再像在查字典」的關鍵。**'),
  example=(
   '對照你的兩種狀態：句群 1 原本 17.0 秒（5 個碎片，中間停 4 秒 + 3 秒）→ 意群版約 4 秒；'
   '句群 8 原本 33.5 秒（6 個碎片，輪次間空隙 30.9 秒）→ 意群版約 9 秒。'),
  t1='chunking-pause-at-meaning-unit-not-word',
  qa=[
   ('「意群（chunk）」是什麼？怎麼分辨一個句子的意群邊界？',
    '意群 = 一個可以一口氣唸完的語意單位，通常 **3–5 個詞**。邊界通常在：① 標點（句號、逗號）② 介詞片語前 ③ 從句/修飾語前。例：[where they use] [molecular mixology.] — [分法不唯一，但每次切法要前後一致]',
    '也叫 sense group / thought group / breath group',
    '按詞數硬切（每 3 個詞切一刀，不看語意）'),
   ('為什麼「每個詞停一下」聽起來像在查字典？',
    '因為**每個詞停頓都在暴露你還在檢索下一個詞**。聽眾的大腦會感知到「這個人還沒想好」，而不是「這個人正在組織語意」。 — [這是為什麼平均每詞 1.010 秒（母語 3.11 倍）聽起來特別吃力的原因]',
    '母語者的每個停頓都是「語意上的自然斷點」',
    '以為「停頓多 = 英文不好」（其實是檢索成本高）'),
   ('怎麼把一個長句切成意群？請示範。',
    "I always order frozen daiquiris at T.G.I. Friday's, the famous American restaurant in Taiwan. → [I always order frozen daiquiris] [at T.G.I. Friday's, the famous American restaurant in Taiwan.] — [逗號是主要邊界；一個意群 6–8 詞也可以，不要硬求 3–5]",
    "也可切 [I always order] [frozen daiquiris at T.G.I. Friday's] [the famous American restaurant in Taiwan.]",
    '每個詞切一組（回到逐字翻譯）'),
   ('具體練習法是什麼？',
    '**把要說的英文先寫下來，用 `/` 標出意群邊界，照著標記唸 10 次，讓它變成肌肉記憶。** — [10 次這個數字不是隨便定的：要把標記從「需要思考」變成「自動」]',
    '也可以用「咻」或輕拍桌子標記意群起點',
    '只唸一遍就錄音（沒有形成肌肉記憶）'),
   ('意群之間停多久？詞與詞之間停多久？',
    '**意群之間停 0.2–0.3 秒；同一意群內的詞之間不停。** 對照：母語者每詞 0.30–0.35 秒、意群間 0.2–0.5 秒。你現在是「每詞停 0.5–1 秒」。 — [關鍵數字：意群間停頓不長，你的停頓才長]',
    '意群間停頓可以用降調代替（不一定要完全靜音）',
    '每詞停 0.5 秒（你目前的模式）'),
   ('如果卡住了怎麼辦？母語者會重複單字嗎？',
    '**母語者的做法是「停頓 + 重述整句」，不是重複單字。** 你有兩處 `some some` / `how how` —— 重複單字會讓聽眾以為你在問 "some? some?" 正確做法：安靜停 1 秒，直接從那個詞**重新完整說一遍**。 — [例：卡在 \'the... some—\' → 停頓 → \'the... something was organized by other material.\']',
    '用 \'sorry, let me rephrase\'（明確，但要花時間）',
    "'the some some'（重複單字）"),
   ('怎麼確認自己練對了？用什麼標準量？',
    '**量「平均每詞時長」**：目標從 1.010 秒降到 0.35–0.45 秒（母語 0.30–0.35，母語者稍微慢一點可以接受）。**降到 0.45 秒以下，你的 wpm 就會自動超過 110。** — [這是唯一需要追的數字]',
    '錄音後用同一套 pipeline 量（不要憑感覺）',
    '用「感覺比上次順」當標準（不可量化）'),
   ('為什麼不建議「講快一點」？',
    '因為「講快」會讓你**更慌 → 拆得更碎 → 每個詞的檢索時間更長**，反而更慢。**改成「把停頓單位從詞換成意群」才是對的解法。** — [這是整份報告的核心建議，也是我改掉初版報告的地方]',
    '正確的心態是「整句唸完」，不是「趕快」',
    '對自己說「講快一點」'),
  ]),
 # ---------------------------------------------------------------- B2
 dict(
  title='Loora B2 - 三個時態錯誤：heard / try / would',
  topic='Loora-Grammar', difficulty='B1',
  pronunciation='/hɜːrd traɪ wʊd/',
  content=(
   '整場對話你的時態錯誤**只有 3 處**，但每一處都會讓對方多花 0.5 秒理解：'
   '① **「I hear about that」→「I\'ve heard about that」**（聽過某件事 → 現完成式）'
   '② **「I sometimes tried」→「I sometimes try」**（習慣性行為 → 一般現在式）'
   '③ **「will be perfection」→「would be perfection」**（描述此刻的評價 → would）。'
   '⚠️ **中文思維的陷阱**：「我曾經試過」讓你下意識用過去式，但英文講習慣要用**一般現在式**。'
   '✅ 對照組：你說的 \'I think it **will** change the shape of the food\' —— 這個 will **用對了**（講未來影響）。'),
  example=(
   '你的錄音：14.14s「I hear about that」/ 231.00s「I sometimes tried」/ 267.91s「will be perfection」/ 71.21s「I think it will change...」（✅ 對照組）'),
  t1='tense-heard-try-would',
  qa=[
   ('「聽過某件事」為什麼要用現在完成式？',
    "'I've heard about that.'（我有聽過那件事。）— [現在完成式 = 過去發生、對現在仍有影響。**已經聽過了，所以現在有這種認知** —— 中文沒有這個時態，所以容易漏掉]",
    "I've heard of it.（hear of = 聽說）/ I came across it before.（換說法）",
    'I hear about that.（一般現在式 = 習慣或正在聽）'),
   ('「I sometimes tried coffee tea」為什麼要用一般現在式？',
    "'I sometimes make coffee tea.'（我偶爾會做咖啡茶。）— [sometimes / always / usually / often 這些頻率副詞，英文預設配一般現在式，表示習慣。中文的「我曾經試過」讓你用了過去式]",
    'I sometimes have coffee tea.（換動詞）/ I like making coffee tea.（換句型）',
    'I sometimes tried...（頻率副詞配過去式 = 不自然）'),
   ('什麼時候用 will，什麼時候用 would？',
    '**will** = 說話當下的決定或已知的未來（I\'ll order it / I think it will change…）；**would** = 假設、委婉、描述當下的評價。\'floral or fruity aromas **would be** perfect\' = 描述「這樣調會是完美的」→ would。 — [Loora 自己說 \'its sweetness complements\' / \'the mint freshness can balance\' —— 都在講性質用 can]',
    "'...is perfect.'（更直接）/ '...would be just right.'（換說法）",
    '描述當下性質時用 will'),
   ('「something were organized」是什麼錯誤？',
    'something was organized — [主謂一致：something 是單數不可數名詞 → 動詞用 was。英文裡 something / anything / nothing 永遠是單數]',
    'something got organized（更口語）/ something was put together（更口語）',
    'something were organized.（主謂不一致）'),
   ('「I think it will change the shape of the food」的 will 對嗎？',
    '✅ **完全正確。** 「我認為（這項技術）會改變食物的形狀」講的是未來影響 → will。**這句可以當對照組，記住這個感覺。** — [對照 Loora 的 \'these changes can enhance the flavors\' —— 她用 can 表達性質，你用 will 表達未來影響，兩者都對]',
    "It'll change the shape of the food.（縮寫更口語）",
    '以為自己所有 will 都是錯的（不是）'),
   ('中文思維在時態上最容易犯什麼錯？',
    '**① 習慣用過去式**（我曾經試過 → tried）**② 忘記完成式**（聽過 → hear）**③ 用 will 代替 would 描述性質**。這三個正好是你全部的三個時態錯誤。 — [你的時態錯誤率其實很低（3 個錯誤 / 169 詞），母語者口語裡時態鬆散是常態]',
    '練法：把 3 個錯誤各寫 5 遍正確版本',
    '看到三個錯就覺得自己時態全爛了'),
   ('「something was organized by other material」為什麼要用被動式？',
    "'something was organized by other material'（某種東西被其他材料組裝而成）— [被動式強調「東西本身」，重點不在「誰做的」。這裡主詞是 something，用被動最自然]",
    'something got organized（更口語）/ something was put together（更口語）',
    'Other material organized something.（強調施動者，但不是你重點）'),
   ('你的時態錯誤率其實如何？需要擔心嗎？',
    '**3 個錯誤 / 169 詞，而且都是同一類（中文思維）。不需要擔心時態。** 你的真正問題是意群輸出。**把時間花在意群上，時態自然會對。** — [優先級：意群 > 時態。時態只是 3 個小錯]',
    '一次只改一項',
    '同時改十件事（改到什麼都記不住）'),
  ]),
 # ---------------------------------------------------------------- B3
 dict(
  title='Loora B3 - 句首 "Yes" 用 9 次：怎麼改成自然轉折',
  topic='Loora-Chunks', difficulty='A2',
  pronunciation='/jes ɪŋˈaɪt/',
  content=(
   '你的 9 輪發話以 "Yes" 開頭（其中 197s、395s 是**單獨一個 Yes**，後面還停頓）。'
   '⚠️ **為什麼是問題**：英文回答問題時直接用 "Yes" 開頭，聽起來像「點頭機器」，而且每次都要停頓再接內容。'
   '✅ **你的回答都很有內容**（你的觀點、你的文化分享、你問的好問題）—— 問題只在開頭那個多餘的字。'
   '💡 **改法三選一**：① 直接給內容 ② 用自然的轉折詞 ③ 句尾加 **actually**（最自然）。'),
  example=(
   '你的錄音 14.14s / 115.80s / 197.35s / 231.00s / 332.51s / 395.16s / 488.89s —— 共 9 輪以 Yes 開頭'),
  t1='opening-yes-replacement',
  qa=[
   ('為什麼句首「Yes」聽起來像「點頭機器」？',
    '因為 "Yes" 在英文回答裡**不帶任何資訊** —— 它只是標示「我聽到了」，然後你還要停頓再接實質內容。**加一個 Yes 等於多花 0.5 秒卻零貢獻。** — [中文的「是的」常帶著「然後我要說了」的訊號，英文的 Yes 沒有這個功能]',
    '其實中文口語的「對」才更接近英文的 Right / Exactly',
    '"Yes, I hear about that as..."（Yes 後面還要停頓接內容）'),
   ('三種改法分別給例句？',
    "① 直接給內容：'I like drinks with subtle, not too strong aromas.' ② 轉折詞：'Oh, that\'s interesting.' / 'Right, so...' ③ **句尾 actually**：'I\'ve heard about it, actually.' — [actually 最自然，因為它把你的回應框成「補充」而不是「點頭」]",
    '其實「Sure.」和「Right,」也可以',
    "用 Sure.（在英美口語裡偏「我不太確定」或「隨便」）"),
   ('「Sure.」在英文口語裡真的可以回答問題嗎？',
    "可以但要小心 —— **'Sure' 在英美口語裡有「不太確定／隨便啦」的語意**，用錯會顯得敷衍。要用的話用 'Sure, I\'d love to.'（後面接具體內容）比較安全。 — [這是我原本建議裡沒講清楚的細節]",
    "Absolutely.（更熱情）/ Of course.（安全）",
    "'Sure.' 單獨回答一個需要思考的問題"),
   ('單獨一個「Yes,」（197.35s、395.16s）為什麼特別要改？',
    '因為那兩次**只有 Yes 一個詞，後面還停了 1 秒以上** —— 聽起來像「我不知道該說什麼」。而且這兩次你的觀點其實很有內容（最喜歡的調酒、台灣的餐酒搭配）。 — [對照：你單獨 Yes 之後接的是最有價值的內容]',
    '直接把那個有內容的句子移到最前面',
    'Yes,（停頓）然後才講正題'),
   ('「Yes」在英文裡什麼時候該用？',
    '**真的在回答 Yes/No 問題時。** \'Do you like it?\' → \'Yes, I do.\' / \'Are you coming?\' → \'Yes, I\'d love to.\' **用完 Yes 一定要立刻接實質內容。** — [Loora 問的是 What / How 類的開放問題 → 不需要 Yes，直接回答]',
    'Absolutely. / Definitely.',
    "對開放問題回 'Yes.'"),
   ('「句尾 actually」為什麼這麼好用？',
    "'I've heard about it, actually.'（我有聽過，其實。）— [actually 放在句尾會把整句變成「補充說明」，語氣自然又有禮貌，同時避開了 Yes 的資訊空洞。**這是英文口語裡最好用的 filler 之一。** — [你的三次追問、你的觀點分享都可以用這招]",
    "'Actually, ...'（放句首，語意更強：但其實）/ '...actually.'（放句尾：其實呢）",
    '在句中亂插 actually'),
   ('9 輪 Yes 開頭，出現率有多高？',
    '你的 32 輪發話裡有 9 輪以 Yes 開頭（28%），其中 2 輪是單獨一個 Yes。**母語者的比例低得多，因為他們會直接給內容。** — [這是可以用一兩次對話就改掉的習慣 —— 改掉之後你的「自信感」會明顯提升]',
    '改法很簡單：每次開口前先想「我要說的第一個字是內容還是 Yes？」',
    '改成每句都用轉折詞（那樣又變成另一個口頭禪）'),
   ('刪掉 Yes 會不會讓回答顯得唐突？',
    '不會 —— 因為**你的回答本來就直接進入內容**，不需要緩衝。反而會顯得更自然、更有自信。**「Yes, I\'ve heard about it, actually.」這種折衷版也可以**（Yes + immediately 實質內容 + actually）。 — [最低風險的改法：保留 Yes 但後面立刻接內容並加 actually]',
    "'Yes — I've heard about it, actually.'（破折號版）",
    "'Yes, ...'（停頓）"),
  ]),
 # ---------------------------------------------------------------- B4
 dict(
  title='Loora B4 - 發音：ASR 沒把握的 7 個詞',
  topic='Loora-Pronunciation', difficulty='B2',
  pronunciation='/mɪˈksɑːlədʒi ˈflɔːrəl ˈfreʃ/',
  content=(
   '這些詞 **ASR 的信心很低**，通常代表發音不夠清晰，值得回聽（不是說你「說錯了」）：'
   '**`Misology` 0.271** → 應為 **mixology** /mɪˈksɑːlədʒi/（x 是 /ks/）'
   '**`floral` 0.211** → /flɔːrəl/ 重音在前 **`notes` 0.253** → /noʊts/ 的 t 要咬舌 '
   '**`fresh` 0.476** → /freʃ/ 的 sh 舌位 **`molecular` 0.451** → /məˈlekʊlər/ 重音在第二音節 '
   '**`uh` 0.010** → 太含糊，用降調停頓取代 **`New` 0.220** → 前面缺動詞導致連讀 '
   '💡 這些詞正是你「敢講但還沒變成主動詞彙」的部分 —— 專業詞彙是你最大的優勢，值得唸熟。'),
  example=(
   'ASR 信心值來自 whisper medium 模型的 word-level probability：'
   '`Misology` 0.271 / `floral`（記為 flower）0.211 / `notes` 0.253 / `fresh` 0.476 / `molecular` 0.451 / `uh` 0.010 / `New` 0.220'),
  t1='mixology-floral-molecular',
  qa=[
   ('「mixology」怎麼唸？重音在哪？',
    '/mɪˈksɑːlədʒi/ — [重音在第二音節 **mix**；x 是 /ks/ 兩個音，不要唸成 /mɪz/。Loora 溫柔糾正你時用的是 \'Did you mean mixology?\' —— 直接學她的版本]',
    'mixology = 調酒術 / mixologist = 調酒師',
    '/mɪˈzɒlədʒi/（z 音）'),
   ('「floral」和「fruit」在描述香氣時要用什麼形式？',
    "**floral** /flɔːrəl/（花香）和 **fruity** /ˈfruːti/（果香）—— 兩個都要用**形容詞**，因為修飾名詞 aroma。'floral or fruity aroma' — [Loora 自己說的就是 'a hint of floral or fruity aroma'，你只要把 flower / fruit 改成形容詞就對了]",
    'flowery / fruit-forward（更口語）',
    'flower or fruit aroma（名詞修飾名詞）'),
   ('「molecular」的重音在哪？',
    '/məˈlekʊlər/ — [重音在第二音節 **LE**。唸成 /ˈmɒlɪkjʊlər/ 會讓對方以為你在唸別的東西]',
    'molecular gastronomy（分子美食）/ molecule（分子）',
    '重音在第一音節'),
   ('「notes」這個詞在香氣語境裡是什麼意思？',
    "'notes' /noʊts/（香調）— [在酒／咖啡的語境裡，notes 指的是「味道特徵」，例如 'floral notes' / 'citrus notes' / 'nutty notes'。**Loora 用的就是 'subtle notes' —— 這是專業品鑑用語。**]",
    "'a hint of floral aroma'（換說法）/ 'flavors'（更簡單）",
    "把 notes 唸成 /noʊts/ 以外（t 要咬舌，不要唸成 /nəʊts/）"),
   ('「fresh」有什麼要注意的？',
    '/freʃ/ — [sh 舌位要後、嘴唇不要圓。ASR 信心 0.476 不算低，但既然抓到了就一起唸順]',
    'fresh ingredients（新鮮食材）/ freshly made（新鮮製作）',
    '/frɛʃ/（短音，母語者多數唸長音）'),
   ('為什麼 Loora 糾正你「mixology」時你沒有慌？',
    '因為那只是**一個詞的拼寫／發音問題，不是句子結構問題** —— 你的句型框架是對的。**碰到這種情況正確的做法是：確認一次（\'mixology?\'）然後繼續講你的想法。** — [Loora 在 38.15s 溫柔糾正，你繼續把想法講完 —— 這就是正確示範]',
    "Sorry, mixology — you mean…?（先複述確認）",
    '停下來糾結很久（打斷節奏）'),
   ('「uh」為什麼要拿掉？用什麼代替？',
    '用**降調停頓**代替 —— 聲音往下掉、停 0.3 秒。ASR 對你的 `uh` 信心只有 0.010，代表這音節不清楚、聽眾會覺得你「在想不出詞」。**降調停頓則傳達「我在組織語意」而不是「我不知道要說什麼」。** — [區分：uh = 檢索失敗；降調 = 組織語意]',
    "用 'and…' 或 'with…' 開頭下一個片語（把停頓藏進連接詞）",
    "'I always eat uh'（把 filler 留在句中）"),
   ('這 7 個詞值得單獨練嗎？',
    '**值得，但優先度低於意群。** 這些是「聽得懂但還沒自動產出」的詞 —— 花了力氣反而記更牢，是好事。**練法：每個詞寫 5 遍 + 唸 20 遍，然後放回整句裡唸。** — [優先序：意群（90% 效果）> 句首 Yes（10%）> 發音（邊際）]',
    '最好的練習是放回整句練（單獨唸詞不會改善輸出）',
    '只背單詞不上句子（變成新的逐字翻譯）'),
  ]),
 # ---------------------------------------------------------------- B5
 dict(
  title='Loora B5 - 借用 Loora 的用詞：她說的 5 個高階表達',
  topic='Loora-Chunks', difficulty='B2',
  pronunciation='/ˈflævərz ʃaɪn θruː ˈkɑmplɪmənt ˈkʌntərəkt/',
  content=(
   '**Loora 在這場對話裡說了 5 個非常地道的表達。** 既然你們在同一個話題上，直接借用是最省力的進步方式 —— 這是「框架化學習」最直接的應用。'
   '① **let the flavors shine through**（讓風味透出來）② **its sweetness complements the savory flavors**（它的甜味襯托了鹹味）'
   '③ **the mint freshness can balance the richness of the roasted dish**（薄荷的清新能平衡烤肉的厚重）'
   '④ **a hint of floral or fruity aroma**（一點點花香或果香）⑤ **preparing cocktails with roasted food**（搭配烤肉的調酒）'
   '💡 **她的用詞比你母語化的部分更值得學** —— 這是母語者（雖然是 AI）的實際用法。'),
  example=(
   'Loora 的原話（你的錄音 350.16s / 519.09s / 287.40s）：'
   '"drinks with subtle notes and no strong aroma that can really let the flavors shine through" / '
   '"I suggest a fruity cocktail like a peach bellini — its sweetness complements the savory flavors well — or perhaps a mojito, as the mint freshness can balance the richness of the roasted dish"'),
  t1='borrow-loora-vocabulary-phrases',
  qa=[
   ('「let the flavors shine through」是什麼意思？怎麼用？',
    "'let the flavors shine through'（讓風味透出來）— [shine through = 透出來、顯現出來。這個比喻很美，用在酒、菜、任何「好東西不搶戲、讓主角凸顯」的場合都能用]",
    "'bring out the flavors'（更直白）/ 'let the aroma come through'",
    "'let the flavors shine'（少了 through，語意不完整）"),
   ('「complements」在這裡是什麼意思？常見搭配是什麼？',
    "'its sweetness complements the savory flavors'（它的甜味襯托了鹹味）— [complement = 襯托、互補（不是「補充」）。固定搭配：A complements B。**這是餐酒搭配的核心動詞**，Loora 用它來解釋為什麼桃子的甜配烤肉]",
    "'pairs well with'（更口語）/ 'enhances'（加強）",
    "'its sweetness is complemented by...'（被動式，意思反了方向）"),
   ('「balance the richness」是什麼意思？',
    "'the mint freshness can balance the richness of the roasted dish'（薄荷的清新能平衡烤肉的厚重）— [balance A = 平衡／中和 A。這是描述食物搭配的高頻動詞，richness 指「厚重、油膩感」]",
    "'cuts through the richness'（更口語）/ 'offsets the heaviness'（換說法）",
    "'balance the richness' 誤用成「平衡財富」"),
   ('「a hint of + 名詞」是什麼句型？',
    "'a hint of floral or fruity aroma'（一點點花香或果香）— [a hint of = 有一點點。用在「某個特徵很淡但存在」的場合，是品鑑用語的高頻結構]",
    "'a touch of'（更口語）/ 'a trace of'（更淡）",
    "'some floral aroma'（語意模糊，some 不是「一點點」）"),
   ('「can + 動詞原形」在描述性質時用還是 will？',
    "**Loora 用 can，不用 will** —— 'the mint freshness **can** balance the richness'。這正好印证你的第三次時態錯誤：**描述性質／可能性用 can 或 would，不要用 will。** — [對照你自己的 'will be perfection' → 'would be perfect'。這是母語者的實際選擇]",
    "'works well with'（更口語）",
    '在描述性質時用 will'),
   ('「preparing cocktails with roasted food」是什麼結構？',
    "'preparing cocktails with roasted food'（搭配烤肉的調酒）— [with + 動名詞 = 「搭配／搭配著」，是英文描述搭配的固定結構。你也可以說 'pairing cocktails with roasted food']",
    "'matching cocktails with roasted food'（換動詞）",
    "'preparing cocktails for roasted food'（for 是「為了」，語意不同）"),
   ('怎麼把 Loora 的用詞變成你的主動詞彙？',
    "**同一場對話裡直接借用一次。** 她說 'subtle notes' → 你下次就說 'subtle notes'；她說 'floral or fruity aroma' → 你就說 'floral or fruity aromas'。**用過一次就變成可用的詞，下次不用檢索。** — [這就是為什麼「借用框架」比「自己造句」有效 —— 借用已經存在的、對方已經懂的東西]",
    '記錄對方說過的高階詞，列成清單',
    '自己重新組織一個更複雜的說法（對方可能聽不懂）'),
   ('Loora 這場對話的框架可以整理成多少個可複用模板？',
    "**8 個**：① 評論 + 補充偏好 ② 請求建議 ③ 表達偏好 ④ 描述習慣 ⑤ 追問細節 ⑥ 分享文化／食物 ⑦ 接受建議 ⑧ 回應對方的觀察。**下次對話前先寫下其中 5 個帶著走。** — [這 8 個框架就是這場對話最值錢的產出 —— 比 135 張單字卡有用得多]",
    '每個框架配 2–3 個可替換的詞',
    '每次對話都從零開始想怎麼說'),
  ]),
]

HEADER = """---
title: Loora 對話 口語糾錯 A 組（句型對照 10 句群 + 專項 5 卡）
topic: Loora-Chunks
difficulty: A2-B2
tags: [Loora::Molecular Mixology, spoken-english, chunks, english9qs]
source: Loora 錄音 cocktail-molecular_120152.m4a（2026-12-08 分析 / 2026-12-13 重驗）
---

# Loora 對話口語糾錯 — 15 個 block（每個 block = 1 張 Anki 卡）

> 來源：2026-12-08 與 Loora AI 客服的 9 分 37 秒對話（分子調酒主題）
> 核心診斷：**你不是卡頓，你是逐字翻譯**。平均每詞 1.010 秒 = 母語的 3.11 倍。
> 這組 15 張卡把整場對話的 32 個發話輪次，收斂成 10 個可整句唸出的意群 + 5 張專項規則卡。

**使用方法**：看到 Q，先在腦裡排出「主語 + 動詞 + 補語」，然後用 A 欄的意群切分唸出來。每個意群一口氣唸完，組間只停 0.2 秒。

---

## 🎬 對話脈絡（唸卡前先看這段）

| 輪次 | Loora 的問題 | 你的回應 |
|------|------------|---------|
| 1 | Have you heard about molecular mixology? It's like a magic show with drinks. What do you think about that? | 【A1】 |
| 2 | What has intrigued you about it? | 【A2】 |
| 3 | Are you curious about how these changes can enhance the flavors in a drink? | 【A3】 |
| 4 | What do you like most about the strawberry flavor? | 【A4】 |
| 5 | Do you enjoy strong flavors or do you prefer something more subtle in your drinks? | 【A5】 |
| 6 | （Loora 回應你的香氣描述） | 【A6】 |
| 7 | My favorite cocktail is a classic mojito... Do you have a favorite way to enjoy frozen daiquiris? | 【A8】 |
| 8 | Do you think there's a special way to pair certain foods with cocktails for the best taste experience? | 【A9】 |
| 9 | I suggest a fruity cocktail like a peach bellini... | 【A10】 |

---

## 📊 全場數據速覽

| 指標 | 你的值 | 母語參考 | 判定 |
|------|--------|----------|------|
| 總詞數 | 169 詞 | — | — |
| 發話總時長 | 170.7s | — | — |
| **平均每詞時長** | **1.010s** | 0.30–0.35s | ⚠️ **3.11 倍** |
| 語速 | 59.4 wpm | 140–160 | ⚠️ 偏低 |
| 句內卡頓 | 3 處 | ~0 | ✅ 幾乎不卡頓 |
| 連續語流長度 | 5.12 詞 | 5–8 | ✅ 正常 |
| 孤立單詞 | 8 段 | 少 | ⚠️ 輸出單位太碎 |
| 填充詞 | uh×1、like×4 | — | ✅ 很少 |
| 句首 "Yes" | 9 輪 | — | ⚠️ 偏多 |

> 驗算：`sum(word_durations) = 170.7s` = `sum(turn_spans) = 170.7s` → 59 wpm 是真的，不是統計假象。

---

## A 組：句型對照（10 張卡）

> 每張卡的 A1 欄位含 8 組問答（Q2–Q9 以「▸ Qn:」標記內嵌），
> 與 Friends vault 的 episode 頁格式一致 —— 一個 block = 一張 Anki 卡。

"""

FOOTER = """
---

## 🔗 相關連結

- [[loora-sentence-level-advice]] — 完整逐句建議表（10 個句群 + 附表）
- [[loora-conversation-analysis]] — 整體指標報告（2026-12-08）

---

## 📋 交付統計

| 項目 | 數值 |
|------|------|
| START/END block | **15 個** |
| Anki 卡片 | **15 張**（每 block 1 張，Q1/A1/t1 為主） |
| 內嵌問答組 | **120 組**（每 block 8 組，Q2–Q9 寫在 A1 欄位內） |
| `<!--ID: -->` | **0**（新卡不寫 ID，plugin 自動編號） |
| block 首行 | 精確 `English9Qs` |
| topic 分佈 | `Loora-Chunks` × 12、`Loora-Grammar` × 1、`Loora-Pronunciation` × 1、`Loora-Chunks` × 1 |
| 對應句群 | A1–A10 = 10 個句群；B1–B5 = 5 張專項（意群/時態/Yes/發音/Loora用詞） |
"""


def build_card(c, idx):
    # per-card structured tag, mirroring the Friends convention
    # (Friends::S01E01 -> Loora::Molecular Mixology::A01)
    code = re.search(r"Loora ([AB]\d+)", c["title"]).group(1)
    # The plugin splits Anki tags on SPACES (TAG_SEP = " "), so a tag with a
    # space would be split into two broken tags.  The Obsidian frontmatter
    # keeps the readable "Loora::Molecular Mixology"; the Anki tag line uses
    # the underscore form, which Anki displays as
    #   Loora > Molecular_Mixology > A1
    c["tag"] = f"Loora::Molecular_Mixology::{code}"
    out = ["START", "English9Qs"]
    out.append(f"title: {c['title']}")
    out.append(f"topic: {c['topic']}")
    out.append(f"difficulty: {c['difficulty']}")
    out.append(f"pronunciation: {c['pronunciation']}")
    out.append(f"content: {c['content']}")
    out.append(f"example: {c['example']}")
    out.append("Context:")
    out.append("Obsidian Link:")

    # Q1 / A1 / t1  are the LIVE fields; Q2..Q9 live inside A1.
    q1, a1, syn1, ant1 = c["qa"][0]
    out.append(f"Q1: {q1}")
    out.append(f"A1: {a1}")
    out.append(f"💡 同义: {syn1}")
    out.append(f"⚠️ 反义: {ant1}")
    out.append("")
    for n, (q, a, syn, ant) in enumerate(c["qa"][1:], start=2):
        out.append(f"▸ Q{n}: {q}")
        out.append(f"↳ A{n}: {a}")
        out.append(f"💡 同义: {syn}")
        out.append(f"⚠️ 反义: {ant}")
        out.append("")
    out.append(f"t1: {c['t1']}")
    out.append(f"Tags: {c['tag']} Obsidian_to_Anki")
    out.append("END")
    return "\n".join(out)


blocks_txt = []
for i, c in enumerate(CARDS, 1):
    blocks_txt.append(build_card(c, i))

body = HEADER + "\n".join(blocks_txt) + "\n" + FOOTER
open(OUT, "w", encoding="utf-8").write(body)
print(f"wrote {OUT}: {len(CARDS)} blocks, {len(body)} chars")
