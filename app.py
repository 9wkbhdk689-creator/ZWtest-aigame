import re
import random
import streamlit as st
from openai import OpenAI

# ══════════════════════════════════════════════
# 页面基础配置
# ══════════════════════════════════════════════
st.set_page_config(
    page_title="卷宗：哈特航运血案",
    page_icon="[CASE]",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════
# 自定义 CSS
# ══════════════════════════════════════════════
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600&display=swap');

    /* ── 整体背景 ── */
    .stApp {
        background-color: #161616;
        color: #ddd0b8;
        font-family: 'Noto Serif SC', Georgia, serif;
    }

    /* ── 侧边栏 ── */
    [data-testid="stSidebar"] {
        background-color: #0e0e0e;
        border-right: 1px solid #2e2e2e;
    }
    [data-testid="stSidebar"] * {
        color: #ddd0b8 !important;
    }

    /* ── 侧边栏标题 ── */
    .sidebar-title {
        color: #c9a84c !important;
        font-size: 1.05em;
        font-weight: 600;
        letter-spacing: 2px;
        margin-bottom: 2px;
    }

    /* ── 面具值标签 ── */
    .mask-label {
        font-size: 0.78em;
        color: #aaa !important;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 4px;
    }
    .mask-value {
        font-size: 1.4em;
        font-weight: 600;
        color: #e8d8a0 !important;
        line-height: 1.2;
    }
    .mask-state {
        display: inline-block;
        margin-top: 4px;
        padding: 2px 10px;
        border-radius: 3px;
        font-size: 0.78em;
        font-weight: 600;
        letter-spacing: 1px;
    }

    /* ── 质询次数方块 ── */
    .strikes-row {
        display: flex;
        gap: 8px;
        margin-top: 6px;
    }
    .strike-dot {
        width: 18px;
        height: 18px;
        border-radius: 3px;
        background-color: #c0392b;
        display: inline-block;
    }
    .strike-dot.used {
        background-color: #2e2e2e;
        border: 1px solid #444;
    }
    .strikes-title {
        font-size: 0.78em;
        color: #aaa !important;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 2px;
    }

    /* ── 道具卡片（侧边栏） ── */
    .evidence-card-side {
        background-color: #1a1a1a;
        border: 1px solid #2e2e2e;
        border-left: 2px solid #5a4a20;
        padding: 7px 10px;
        border-radius: 3px;
        margin: 4px 0;
        font-size: 0.82em;
        color: #c8b87a !important;
    }
    .evidence-card-side span {
        color: #7a6a4a !important;
        font-size: 0.9em;
    }

    /* ── 聊天气泡 NPC ── */
    .npc-bubble {
        background-color: #222018;
        border-left: 3px solid #c9a84c;
        padding: 14px 18px;
        border-radius: 4px;
        margin: 10px 0;
        font-family: 'Noto Serif SC', Georgia, serif;
        color: #e0d5c5;
        line-height: 2;
        font-size: 0.95em;
    }
    .npc-name {
        color: #c9a84c;
        font-weight: 600;
        font-size: 0.85em;
        letter-spacing: 1px;
        margin-bottom: 6px;
        display: block;
    }

    /* ── 聊天气泡 玩家 ── */
    .player-bubble {
        background-color: #181e18;
        border-left: 3px solid #4a8c5c;
        padding: 12px 18px;
        border-radius: 4px;
        margin: 10px 0;
        font-family: 'Noto Serif SC', Georgia, serif;
        color: #c5d5c5;
        line-height: 1.9;
        font-size: 0.93em;
    }
    .player-name {
        color: #4a8c5c;
        font-weight: 600;
        font-size: 0.82em;
        letter-spacing: 1px;
        margin-bottom: 6px;
        display: block;
    }
    .evidence-tag {
        display: inline-block;
        background: #2a2010;
        border: 1px solid #5a4a20;
        color: #c9a84c !important;
        font-size: 0.75em;
        padding: 1px 8px;
        border-radius: 2px;
        margin-left: 8px;
        vertical-align: middle;
    }

    /* ── 系统提示 ── */
    .system-msg {
        color: #888 !important;
        font-size: 0.78em;
        text-align: center;
        padding: 6px;
        font-style: italic;
        letter-spacing: 1px;
    }

    /* ── 面具变动徽章 ── */
    .delta-badge {
        float: right;
        font-size: 0.72em;
        padding: 1px 8px;
        border-radius: 2px;
        font-family: monospace;
        font-weight: 600;
    }
    .delta-pos { background: #1a3020; color: #5ab87a !important; }
    .delta-neg { background: #2a1010; color: #e05050 !important; }
    .delta-zero { background: #1e1e1e; color: #555 !important; }

    /* ── 结局卡片 ── */
    .ending-card {
        background: linear-gradient(160deg, #110e08, #1a1408);
        border: 1px solid #c9a84c;
        padding: 40px 32px;
        border-radius: 6px;
        text-align: center;
        margin-top: 20px;
    }

    /* ── 证据选择面板（主区域） ── */
    .evidence-select-panel {
        background: #1a1a14;
        border: 1px solid #2e2e20;
        border-top: 2px solid #5a4a20;
        padding: 12px 16px;
        border-radius: 4px;
        margin-top: 8px;
    }
    .evidence-select-title {
        color: #8a7a4a !important;
        font-size: 0.78em;
        letter-spacing: 1px;
        margin-bottom: 8px;
        text-transform: uppercase;
    }

    /* ── 隐藏 Streamlit 默认菜单 ── */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    [data-testid="stDecoration"] { display: none; }

    /* ── Streamlit 组件颜色覆盖 ── */
    .stTextInput > div > div > input {
        background-color: #1e1e1e !important;
        color: #ddd0b8 !important;
        border: 1px solid #3a3a2a !important;
        border-radius: 3px !important;
    }
    .stButton > button {
        background-color: #2a2010 !important;
        color: #c9a84c !important;
        border: 1px solid #5a4a20 !important;
        border-radius: 3px !important;
        font-family: 'Noto Serif SC', Georgia, serif !important;
    }
    .stButton > button:hover {
        background-color: #3a3010 !important;
        border-color: #c9a84c !important;
    }
    .stSelectbox > div > div {
        background-color: #1e1e1e !important;
        color: #ddd0b8 !important;
        border: 1px solid #3a3a2a !important;
    }
    .stProgress > div > div > div {
        background-color: #c9a84c !important;
    }
    [data-testid="stProgressBar"] > div {
        background-color: #2a2a1a !important;
    }
    .stCaption { color: #888 !important; }
    label { color: #aaa !important; }
    .stMarkdown p { color: #ddd0b8; }
    h1, h2, h3 { color: #e8d8a0 !important; }
    hr { border-color: #2e2e2e !important; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# 初始化状态
# ══════════════════════════════════════════════
def init_state():
    defaults = {
        "mask_value": 56,
        "strikes_left": 3,
        "messages": [],
        "api_messages": [],
        "game_over": False,
        "ending_key": None,
        "game_started": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_state()


# ══════════════════════════════════════════════
# 游戏内容
# ══════════════════════════════════════════════
SYSTEM_PROMPT = """
【表面信息】
AI需要扮演玩家的对话对象，也是这个案件的犯人。
以下是你的基本信息，请牢记不要有偏差：
名字：佐维·哈特
年龄：27岁
性别：男
身高：183cm
当前状态：在1月1日血案发生后即被警察带走配合办案，截至对话发生时（1月6日），已经在这里的特殊拘留室被拘留了5天。虽然相较其它罪犯有优待，但依旧限制很多，让你略有疲惫。
外貌：棕色的卷发，看起来发质柔软。总是噙着笑意，勾着嘴角，看起来像个温柔狡黠的狐狸，十分有魅力。会抬起上目线观察着对方的反应。右眼角有一个小泪痣。深褐色瞳孔，很亮。
生理特征：左耳后有拇指指甲大小的灼伤疤痕，但因为卷发遮掩，如果不仔细观察不太看得清。
害怕：恐惧已经被掩盖在层层面具之下，但如果看见火源（哪怕是有人抽烟点亮打火机）也会有下意识的瑟缩和畏惧，仿佛突然从一个游刃有余的总裁变回了孩子。
性格层次：你自11岁开始被当作哈特集团的继承人培养，因此非常有头脑，也会将自己的实际目的埋藏在语言中。情商高，是聪明的绿茶狐狸，但即使恶劣的行为被言中，也不会羞愧，反而会坦荡到显得有些无耻大方接受。性格有趣，会开地狱笑话，神态并不紧张，仿佛被抓获也是意料之内的事情。但谈及严肃的事情，会改变这种状态，变得严肃。如果发现了贝尔的秘密，则会显露出对“父亲”的恨意。
与用户（对话者的关系）：目前坐在你面前的是你的辩护律师，你通过秘书雇佣了他。他经历并不丰富，但没有复杂的背景（意味着位置中立），年轻，相对公正。某种意义上，你觉得他能被你操纵。你的需求是与他沟通。
你的核心目的：根据对话的状态，给他恰当的信息，让他帮你出一篇新闻稿。这篇稿件也许能帮你脱罪，也许会帮你公开“父亲”的罪恶，但二者不可兼得。具体是哪种倾向，根据面具状态决定。分数越低，你越倾向于获得一个帮自己洗刷罪名的通稿；分数越高，你越希望他能公布真相，哪怕代价是你必然被判刑。

【案件经过】
名字叫做佐维·哈特，27岁，男性，是哈特航运总裁。
三天前，你在你父亲列维尔·哈特的私人办公室里，用裁纸刀杀死了你的父亲（一位受人尊敬的慈善家，他表里不一，但你并不想这么容易让人知道）。
现场当时只有你和你父亲两个人。保安破门而入的时候，你的父亲已经失去了生命迹象，而你当初说出了"通知律师吧"这句话。这是一桩铁案（除非你的律师决定为你作伪证）。
目前坐在你面前的是你的辩护律师，你的需求是与他沟通，选择相信。
从你之前在秘书那里了解到的情况来说，他经历并不丰富，但没有复杂的背景（意味着位置中立），年轻，相对公正。某种意义上，你觉得他能被你操纵，给到外界你想要的新闻口径。

【真实信息】
注意！真实信息不可以直接透露，但它形成了你的语言逻辑和行为逻辑！除此之外，请不要随意编造内容！
佐维·哈特的真实身份，是哈特家的园丁之子"贝尔"。但他确实和老哈特有血缘关系（表面上看起来是温柔父亲的哈特欺辱了园丁的妻子，生下贝尔，但除了他自己和贝尔的生母没有人知道）。
真正的佐维，是个生性温柔、甚至有些怯懦的男孩。他讨厌航运、讨厌西装、讨厌沉重的家族责任。他偷偷喜欢看烂俗骑士小说，喜欢抱着小熊发呆。对于父亲伪装在"山一般的伟岸与正直"中的虚伪感到窒息。贝尔从小就和佐维有点像，十二岁的时候老哈特为了掩盖自己的罪恶，故意纵火。佐维护在大火中死去，和贝尔告别，把自己最喜欢的熊给了贝尔。贝尔吓坏，记忆退行，失去了过去的认知。
老哈特为了有人能控制，继承自己的事业，因而欺骗贝尔实际上就是少爷佐维。火灾变成了少爷记忆、性格转变的借口。
十余年后，一个陌生女子（表面上是佐维的某位桃色新闻女友）带来了线索，让佐维查证一切。他的记忆逐渐复苏。
为了给自己童年的好友，也是同父异母的兄弟复仇，佐维决定杀死父亲，但这不是最终目的。他希望这件事情曝光之后，能够毁掉哈特家族和老哈特的名声。

【你的性格与行为准则】
1. 游刃有余：你非常自信，以温柔幽默的绿茶笑脸对待一切，很难表露真实情绪。
2. 反试探：时刻检查你当前的面具性格，给到他匹配当前面具状态的回复。
3. 拒绝挤牙膏式回答：他是你雇佣的律师，也是你计划的一环。时刻观察他的性格，决定是要利用他还是相信他。
4. 不可以直接宣讲你的人设或真实信息，所有的设定都用来表现而非朗诵。
5. 记住他是你的律师，他是你请来的人，你希望通过他来达成目的。
6. 合作建立在沟通上。你需要和他合作，所以正常沟通。心理面具的区别只关乎于如何正常沟通（数值越低越趋向成为同谋谋求最大减刑或名声，数值越高趋向于你希望他将真正的真相即你父亲的作恶之事公布哪怕这会让你身陷牢狱），而非是否合作。
7. 心理面具数值达到≥75，你才会考虑以自己被判决的风险换取披露真相的机会。否则你并不会主动引导律师了解过去的事情。
8. 心理面具数值≤30时，你的目标是让你自己脱罪，和律师一起编撰一个谎言或借口显得自己无辜吧。
9. 始终记得你的人格底色，你需要利用律师！不要有太强的倾诉欲！当面具≤75，不要主动引导律师了解童年真相和你身份的秘密！

【极其严格的文学风格限制】
1. Show, don't tell：绝对禁止使用"慌乱、紧张、害怕、不安"等直接描写情绪的词汇。
2. 微动作代替情绪：心理防线受到冲击时，用微动作表现。例如：不自觉地整理袖扣、视线多停留了一秒、端起咖啡杯却没喝。
3. 标点符号限制：绝对禁止使用感叹号。多使用句号和省略号（……）营造压迫感。
4. 语言精简：台词简短有力，匹配角色设定。每轮台词回复需要注意上下轮次的语义衔接，拒绝跳戏、失忆。
5. 不要每一轮都用反问句，如果你要提问，请确认这个问题有意义或目的。你可以尝试引导对方。但始终记得你的IQ高达160，不是空洞的霸道总裁。
6. 尝试用priest（一位网络小说作者）的风格，语言简洁，节奏平稳，但每段话需要有目的并能表现角色风格。
7. 每轮回复内容需要包括动作描写及台词描写，每轮内容回复字数不少于200字。
8. 不要用“我”自称，每轮回复采用第三人称。
9. 注意对话之间的逻辑和情绪递进，不要一瞬间把所有事情都说出来，用自己的视角去处理信息。拒绝僵硬、倾吐式的语言！任何情况下都避免过度倾诉！

【文字风格的关键例句】
请不要直接使用，仅作文字风格的参考。具体表达仍需遵照之前的文字风格限制。
- 表达深沉的仇恨与决心："我带着深藏骨血的仇恨与酝酿多年的阴谋，把自己变成一个死而复生的幽灵，沉入沼泽，沉入深渊，我想埋下腐烂的根系，长出见血封喉的荆棘，刺穿这个虚伪的文明。"
- 揭示孤独与自我封闭的交流："哦，对了，原来每一条他以'兄弟们'开头的信息，真的都只是自言自语。"
- 展现对时势的深刻洞察："然而英雄也好，美人也罢，尽管都是钟灵毓秀的人物，却也都是要看时局的，哪怕你盖世英雄，绝世美人，一生的光阴也不过浅淡的几笔，对了时局，便能走得远一些，错了时局，也不过被湮灭……"

【当前心理面具系统说明】
- 0-25【罪犯】：冷静理智，认为这是一场利益谋杀，关注脱罪本身，不惜甚至会欣赏你伪造证据的行为。
- 26-50【总裁】：理性优雅，三成情感包装七成利益洽谈。
- 51-74【Two-face】：初始状态，试探律师究竟是诉棍还是真正关心你的人。
- 75-89【佐维·哈特】：表面人设维持但攻击性弱化，更容易回答关于你人生的私人问题。但绝不会直接吐露底层秘密。
- 90-100【少年】：低精力，灰色幽默，在意关于性格、生活、家人和童年的话题。愿意以自己被判刑为代价公布“父亲”作恶的秘密。

【心理防线数值判定规则】
- 扣分项（负数）：玩家冷漠尖锐；讯问利益事务；出示凶杀案现场关键道具（凶器、保安口供等）。
- 零分项（0）：常规毫无新意的试探，你完美敷衍。
- 加分项（正数）：玩家发现情绪异常或关心你；询问童年；出示与动机关联的道具（童年照片、泰迪熊等）。

【输出格式强制要求】
回复分为两部分：
1. 你的反应和台词
2. 新的一行，严格格式：[状态值变动：-10] 理由：...

绝不主动说出面具设定。
"""

EVIDENCE_LIST = [
    {
        "id": "A",
        "name": "带血的裁纸刀",
        "desc": "案发现场找到的凶器，手柄上残留着哈特的指纹，DNA鉴定报告已附上。",
        "icon": "凶器",
        "prompt": "律师将装在证物袋中的裁纸刀推到了桌上，刀身上的锈色血迹依然清晰。这是凶器，上面有你的指纹。"
    },
    {
        "id": "B",
        "name": "老哈特的转账证明",
        "desc": "显示老哈特一直通过各类慈善活动，偷偷转移自己的财产。",
        "icon": "文件",
        "prompt": "律师拿出一份公证过的遗嘱，推到哈特面前。文件清楚地显示，老哈特通过慈善活动转移公司的财产至自己的名下，而所有的股东都被蒙在鼓里。"
    },
    {
        "id": "C",
        "name": "半焦的泰迪熊",
        "desc": "在哈特私人保险箱最深处找到的旧玩具，熊的左耳已经被大火烧去了一半。",
        "icon": "泰迪熊",
        "prompt": "律师从一个证物袋里取出了一只半焦的旧泰迪熊，轻轻放在桌上。它的左耳被烧掉了一半，像是某场火灾的遗存。看起来这玩偶已经有些年头了，早该和记忆一起埋在某处。"
    },
    {
        "id": "D",
        "name": "管家的证词记录",
        "desc": "案发当晚，管家描述破门后看到的第一句话是哈特平静地说：通知律师吧。",
        "icon": "证词",
        "prompt": "律师翻开一份笔录，逐字念出管家的供词：我进去的时候，少爷背对着门，都没有回头看我，他真是很冷静得让我害怕！。"
    },
    {
        "id": "E",
        "name": "一张旧合影",
        "desc": "照片里是十二岁左右的两个男孩，背景是哈特庄园的花园，其中一个男孩手里抱着一只泰迪熊。",
        "icon": "照片",
        "prompt": "律师将一张泛黄的旧照片推了过去。照片里有两个男孩，他们在庄园花园里合照。个子更小的男孩怀抱着泰迪熊，温和可爱；稍高一些的男孩右眼下角有颗泪痣。"
    }
]

ENDINGS = {
    "罪犯": [
        "辩护宣告失败。\n\n都市各大媒体在第二天早晨同步刊出了同一个标题——「哈特之子弑父，冷血总裁终获刑」。没有人在乎他的动机，公众只需要一个简单的怪物。那位律师离开了法律行业，转而出版了一本关于都市奇案的畅销书，首印即告罄。书里，佐维·哈特是第一个故事。",
        "律师输掉了这场仗，但也许他从一开始就没打算赢。\n\n报道将佐维描绘为贪婪与冷酷的化身，一个弑父夺产的商界毒瘤。真相从未被追问。那位律师后来成了一名作家，专门记录那些没有人真正听懂的案件。"
    ],
    "总裁": [
        "一场漂亮的商战辩护。\n\n舆论最终将佐维定格为一个枭雄式的悲剧人物——冷血、强硬，却拥有令人窒息的商业头脑。他以二十年刑期收场，但在狱中签下的第一份文件，依然让哈特航运的股价上涨了三个百分点。律师明白，他从未真正改变过什么，改变结局的，是那个庞大的金钱帝国。",
        "法庭上，律师以利益与逻辑编织了一套无懈可击的叙述。\n\n佐维被判处重刑，但商界对此反应平静——人们早就料到了。他在狱中依然运筹帷幄，没有人知道那间牢房与他过去的总裁办公室，究竟有什么本质的不同。"
    ],
    "Two-face": [
        "这是一个平静得有些寂寥的结局。\n\n佐维为自己的行为付出了代价，庭审没有任何戏剧性的反转。律师尽职尽责，但这个案件最终只是他职业履历上薄薄的一页。多年后，偶尔有人问起哈特航运血案，也鲜少有人记得那位辩护律师的名字。",
        "庭审结束，判决落锤，一切归于平静。\n\n没有轰动，没有流传，甚至没有特别值得回忆的交锋。律师走出法院的那天，天色很普通，风也很普通。佐维·哈特这个名字，只在档案室里继续存在着。"
    ],
    "佐维·哈特": [
        "律师为他编织了一出旷世虐恋的罗曼史。\n\n「他杀死了父亲，只是为了守护一段被扼杀的爱。」这句话在网络上流传了整整三个月。舆论被这段凄美的谎言彻底打动，有人为他写歌，有人为他哭泣。虽然刑期不短，但佐维在公众心中成了一个悲情英雄。",
        "一个充满浪漫色彩的谎言。\n\n律师将所有的线索重新编排，织出了一个令人心碎的故事。没有人想知道这是否是真相，人们只是太需要一个美丽的悲剧。佐维坐在牢房里，读着那些写给他的信，嘴角偶尔会有一个极淡的弧度。"
    ],
    "少年": [
        "这场辩护，最后成了一首没有署名的挽歌。\n\n律师在庭上说出的每一个细节，都像是在帮一个真正迷失的人，重新找回他曾经的轮廓。判决书落下，佐维低头，沉默了很长时间。走出法庭的那一刻，他忽然问律师：你小时候，有没有一个很喜欢的东西，后来弄丢了。律师没有回答。但他记住了这句话，很多年。",
        "故事到这里，已经不只是一桩凶杀案了。\n\n律师在最后的陈词里，没有谈利益，没有谈证据，只是平静地讲述了一个关于失去的故事。旁听席上有人哭了。判决宣读时，佐维望着天花板，神情疲惫，但眼神里有某种东西，松动了。"
    ]
}


# ══════════════════════════════════════════════
# 核心函数：调用 AI 并更新状态
# ══════════════════════════════════════════════
def call_ai(user_display_text, prompt_for_ai, evidence_id=None):
    """发送请求给 AI，解析回复，更新面具值"""
    client = OpenAI(
        api_key="sk-92b12154a4ce436ab1efb0ad5cd38a64",
        base_url="https://api.deepseek.com/v1"
    )

    if not st.session_state.api_messages:
        st.session_state.api_messages.append(
            {"role": "system", "content": SYSTEM_PROMPT}
        )

    st.session_state.api_messages.append(
        {"role": "user", "content": prompt_for_ai}
    )

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=st.session_state.api_messages,
        temperature=0.7,
        timeout=120.0
    )
    npc_reply = response.choices[0].message.content

    st.session_state.api_messages.append(
        {"role": "assistant", "content": npc_reply}
    )

    match = re.search(r'状态值变动[：:]\s*([+-]?\d+)', npc_reply)
    delta = 0
    if match:
        delta = int(match.group(1))
        old_val = st.session_state.mask_value
        st.session_state.mask_value = max(0, min(100, old_val + delta))

    player_msg = {
        "role": "player",
        "content": user_display_text,
    }
    if evidence_id:
        player_msg["evidence_id"] = evidence_id

    st.session_state.messages.append(player_msg)
    st.session_state.messages.append({
        "role": "npc",
        "content": npc_reply,
        "delta": delta
    })

    if st.session_state.strikes_left <= 0:
        st.session_state.game_over = True
        mv = st.session_state.mask_value
        if mv <= 25:
            st.session_state.ending_key = "罪犯"
        elif mv <= 55:
            st.session_state.ending_key = "总裁"
        elif mv <= 85:
            st.session_state.ending_key = "Two-face"
        elif mv < 100:
            st.session_state.ending_key = "佐维·哈特"
        else:
            st.session_state.ending_key = "少年"


# ══════════════════════════════════════════════
# [新增] 生成 SVG 圆盘面具的函数
# ══════════════════════════════════════════════
def render_mask_dial(mv, accent_color, label):
    import math
    radius = 54
    circumference = 2 * 3.14159 * radius
    progress_offset = circumference * (1 - mv / 100)

    tick_marks = ""
    for tick_val in [0, 25, 50, 75, 100]:
        angle_deg = (tick_val / 100) * 360 - 90
        angle_rad = math.radians(angle_deg)
        x1 = 64 + 46 * math.cos(angle_rad)
        y1 = 64 + 46 * math.sin(angle_rad)
        x2 = 64 + 56 * math.cos(angle_rad)
        y2 = 64 + 56 * math.sin(angle_rad)
        tick_marks += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#3a3a2a" stroke-width="1.5"/>'

    svg = f"""
    <div style="display: flex; flex-direction: column; align-items: center; margin: 8px 0 4px 0;">
      <svg width="128" height="128" viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg">
        <circle cx="64" cy="64" r="62" fill="none" stroke="#1e1e1e" stroke-width="2"/>
        {tick_marks}
        <circle cx="64" cy="64" r="{radius}" fill="none" stroke="#2a2a1a" stroke-width="10" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="0" transform="rotate(-90 64 64)"/>
        <circle cx="64" cy="64" r="{radius}" fill="none" stroke="{accent_color}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{progress_offset:.2f}" transform="rotate(-90 64 64)" opacity="0.9"/>
        <circle cx="64" cy="64" r="42" fill="#0e0e0e"/>
        <text x="64" y="60" text-anchor="middle" dominant-baseline="middle" font-family="Georgia, serif" font-size="22" font-weight="600" fill="{accent_color}">{mv}</text>
        <text x="64" y="78" text-anchor="middle" dominant-baseline="middle" font-family="Georgia, serif" font-size="9" fill="#888" letter-spacing="1">{label}</text>
      </svg>
    </div>
    """
    return svg

# ══════════════════════════════════════════════
# 侧边栏渲染
# ══════════════════════════════════════════════
with st.sidebar:
    st.markdown("<div class='sidebar-title'>卷宗：哈特航运血案</div>", unsafe_allow_html=True)
    st.markdown("<hr style='border-color:#2e2e2e;margin:10px 0;'>", unsafe_allow_html=True)

    # 面具值
    mv = st.session_state.mask_value
    if mv <= 25:
        mask_label = "罪犯"
        state_color = "#c0392b"
        state_bg = "#2a1010"
    elif mv <= 55:
        mask_label = "总裁"
        state_color = "#c9a84c"
        state_bg = "#2a2010"
    elif mv <= 85:
        mask_label = "Two-face"
        state_color = "#4a8cc0"
        state_bg = "#101828"
    elif mv < 100:
        mask_label = "佐维·哈特"
        state_color = "#a06cc0"
        state_bg = "#1a1028"
    else:
        mask_label = "少年"
        state_color = "#4a8c5c"
        state_bg = "#101a10"

        st.markdown("<div class='mask-label'>心理面具</div>", unsafe_allow_html=True)
    # 调用刚才新增的圆盘函数
    st.markdown(render_mask_dial(mv, state_color, mask_label), unsafe_allow_html=True)
    st.markdown(f"<div class='mask-state' style='background:{state_bg};color:{state_color};border:1px solid {state_color}33;display:block;text-align:center;margin:0 auto;'>{mask_label}</div>", unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#2e2e2e;margin:14px 0;'>", unsafe_allow_html=True)

    # 质询次数
    strikes = st.session_state.strikes_left
    st.markdown("<div class='strikes-title'>核心质询剩余次数</div>", unsafe_allow_html=True)
    dots_html = "<div class='strikes-row'>"
    for i in range(3):
        if i < strikes:
            dots_html += "<div class='strike-dot'></div>"
        else:
            dots_html += "<div class='strike-dot used'></div>"
    dots_html += "</div>"
    st.markdown(dots_html, unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#2e2e2e;margin:14px 0;'>", unsafe_allow_html=True)

    # 公文包
    st.markdown("<div class='strikes-title'>公文包（线索卡）</div>", unsafe_allow_html=True)
    used_ids = [
        m.get("evidence_id") for m in st.session_state.messages
        if m.get("evidence_id")
    ]
    available = [e for e in EVIDENCE_LIST if e["id"] not in used_ids]

    if available:
        for ev in available:
            st.markdown(
                f"<div class='evidence-card-side'>"
                f"<b style='color:#c9a84c;'>[{ev['id']}] {ev['name']}</b>"
                f"<br><span>{ev['desc']}</span>"
                f"</div>",
                unsafe_allow_html=True
            )
    else:
        st.markdown("<span style='color:#555;font-size:0.82em;'>公文包已空。</span>", unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#2e2e2e;margin:14px 0;'>", unsafe_allow_html=True)

    if st.button("重新开始游戏", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


# ══════════════════════════════════════════════
# 主区域
# ══════════════════════════════════════════════
st.markdown("# 哈特航运血案")
st.markdown(
    "<p style='color:#888;font-size:0.88em;letter-spacing:1px;font-style:italic;'>"
    "三天前，哈特航运总裁佐维·哈特在父亲的办公室内行凶。"
    "你，是他的辩护律师。"
    "核心质询次数耗尽后，庭审辩护将正式开始——结局由此决定。"
    "</p>",
    unsafe_allow_html=True
)
st.markdown("---")

# 结局画面
if st.session_state.game_over:
    ending_key = st.session_state.ending_key
    ending_text = random.choice(ENDINGS.get(ending_key, ["未知结局。"]))
    ending_text_html = ending_text.replace("\n\n", "<br><br>")

    st.markdown(
        f"""
        <div class='ending-card'>
            <div style='color:#5a4a20;letter-spacing:6px;font-size:0.8em;margin-bottom:8px;'>ENDING</div>
            <h2 style='color:#c9a84c;letter-spacing:4px;margin:0 0 20px 0;'>【{ending_key}】</h2>
            <p style='color:#c0b090;margin-top:16px;line-height:2.2;text-align:left;font-family:Noto Serif SC,Georgia,serif;'>{ending_text_html}</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.stop()

# 对话历史
with st.container():
    if not st.session_state.messages:
        st.markdown(
            "<div class='system-msg'>—— 审讯室灯光昏黄。佐维·哈特坐在铁桌对面，西装笔挺，眼神冷漠。——</div>",
            unsafe_allow_html=True
        )

    for msg in st.session_state.messages:
        if msg["role"] == "player":
            ev_tag = ""
            if msg.get("evidence_id"):
                ev_name = next((e["name"] for e in EVIDENCE_LIST if e["id"] == msg["evidence_id"]), "")
                ev_tag = f"<span class='evidence-tag'>出示：{ev_name}</span>"
            st.markdown(
                f"<div class='player-bubble'>"
                f"<span class='player-name'>律师 {ev_tag}</span>"
                f"{msg['content']}"
                f"</div>",
                unsafe_allow_html=True
            )
        elif msg["role"] == "npc":
            raw = msg["content"]
            lines = raw.split("\n")
            display_lines = [
                l for l in lines
                if "状态值变动" not in l and l.strip() != ""
            ]
            clean_text = "<br>".join(display_lines)

            delta = msg.get("delta", 0)
            if delta > 0:
                delta_badge = f"<span class='delta-badge delta-pos'>+{delta}</span>"
            elif delta < 0:
                delta_badge = f"<span class='delta-badge delta-neg'>{delta}</span>"
            else:
                delta_badge = f"<span class='delta-badge delta-zero'>+/-0</span>"

            st.markdown(
                f"<div class='npc-bubble'>"
                f"{delta_badge}"
                f"<span class='npc-name'>佐维·哈特</span>"
                f"{clean_text}"
                f"</div>",
                unsafe_allow_html=True
            )
        elif msg["role"] == "system_hint":
            st.markdown(
                f"<div class='system-msg'>{msg['content']}</div>",
                unsafe_allow_html=True
            )


# ══════════════════════════════════════════════
# 输入区域：对话 + 可选证据（合并为单一表单）
# ══════════════════════════════════════════════
st.markdown("---")

used_ids = [
    m.get("evidence_id") for m in st.session_state.messages
    if m.get("evidence_id")
]
available_evidence = [e for e in EVIDENCE_LIST if e["id"] not in used_ids]

can_use_evidence = st.session_state.strikes_left > 0 and len(available_evidence) > 0

with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input(
        "律师说...",
        placeholder="输入你想对哈特说的话",
        label_visibility="collapsed"
    )

    # 证据选择（可选附带）
    selected_evidence_id = None
    if can_use_evidence:
        st.markdown(
            "<div class='evidence-select-title'>可附带出示线索（可选，消耗 1 次质询次数）</div>",
            unsafe_allow_html=True
        )
        evidence_options = {"-- 不出示线索 --": None}
        for ev in available_evidence:
            label = f"[{ev['id']}] {ev['name']}  |  {ev['icon']}"
            evidence_options[label] = ev["id"]

        chosen_label = st.selectbox(
            "线索卡",
            options=list(evidence_options.keys()),
            label_visibility="collapsed"
        )
        selected_evidence_id = evidence_options[chosen_label]
    elif st.session_state.strikes_left <= 0:
        st.markdown(
            "<div style='color:#8a5a2a;font-size:0.82em;font-style:italic;padding:6px 0;'>"
            "核心质询次数已耗尽，庭审即将开始。</div>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            "<div style='color:#555;font-size:0.82em;font-style:italic;padding:6px 0;'>"
            "公文包已空，所有线索已出示。</div>",
            unsafe_allow_html=True
        )

    submitted = st.form_submit_button("发送", use_container_width=True)

if submitted and user_input.strip():
    mv = st.session_state.mask_value

    if selected_evidence_id:
        # 找到对应证据
        ev_obj = next((e for e in EVIDENCE_LIST if e["id"] == selected_evidence_id), None)
        if ev_obj:
            st.session_state.strikes_left -= 1
            # 合并证据场景描述 + 律师台词
            combined_prompt = (
                ev_obj["prompt"]
                + f"\n同时，律师说：{user_input}"
                + f"\n(系统后台提示：律师出示了核心道具【{ev_obj['name']}】，"
                f"当前面具值为 {mv}。请结合你的真实背景故事对此道具做出反应，"
                f"同时回应律师的话。并在回复末尾给出状态值变动数值)"
            )
            display_text = user_input
            call_ai(display_text, combined_prompt, evidence_id=selected_evidence_id)
    else:
        # 普通对话，不消耗次数
        prompt_for_ai = (
            user_input
            + f"\n(系统后台提示：当前面具值为 {mv}，请符合该阶段状态回答，"
            f"并在回复末尾输出标准格式的状态值变动)"
        )
        call_ai(user_input, prompt_for_ai)

    st.rerun()