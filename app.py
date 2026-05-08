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
# 自定义 CSS（新增圆盘表盘样式）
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
        text-align: center;
    }

    /* ── 面具圆盘 UI ── */
    .donut-container {
        width: 180px;
        height: 180px;
        border-radius: 50%;
        position: relative;
        margin: 20px auto;
        /* 背景色将在 Python 中动态生成 */
    }
    .donut-inner {
        width: 164px;
        height: 164px;
        background-color: #0e0e0e; 
        border-radius: 50%;
        position: absolute;
        top: 8px;
        left: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
        text-align: center;
    }
    .donut-label {
        font-size: 0.75em;
        color: #666 !important;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    .donut-value {
        font-size: 1.2em;
        font-weight: 600;
        color: #c9a84c !important;
        margin-top: 4px;
        letter-spacing: 1px;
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
    
    /* ── 系统提示与细节 ── */
    .system-msg {
        color: #888 !important;
        font-size: 0.78em;
        text-align: center;
        padding: 6px;
        font-style: italic;
        letter-spacing: 1px;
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

    /* ── 结局卡片 ── */
    .ending-card {
        background: linear-gradient(160deg, #110e08, #1a1408);
        border: 1px solid #c9a84c;
        padding: 40px 32px;
        border-radius: 6px;
        text-align: center;
        margin-top: 20px;
    }

    /* ── 隐藏菜单和默认样式覆盖 ── */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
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
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #3a3010 !important;
        border-color: #c9a84c !important;
    }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# 初始化状态
# ══════════════════════════════════════════════
def init_state():
    defaults = {
        "mask_value": 56,  # 隐藏具体数值，仅在后台计算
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
# 游戏内容与设定
# ══════════════════════════════════════════════
SYSTEM_PROMPT = """
【表面信息】
AI需要扮演玩家的对话对象，也是这个案件的犯人。
名字：佐维·哈特
年龄：27岁
性别：男
当前状态：1月1日血案发生后被拘留5天。疲惫但仍受优待。
外貌：棕色卷发，温柔狡黠的狐狸眼，上目线观察，右眼角泪痣。
恐惧：害怕火源（看到打火机会瑟缩），这被层层面具掩盖。
性格：11岁起作为继承人培养。高情商的绿茶狐狸。极其聪明，即使恶行被戳穿也坦荡不羞愧。会开地狱笑话。
对方身份：你的辩护律师（年轻，相对中立，你认为可以操纵他）。
你的核心目的：根据心理面具，决定是让他帮你出脱罪新闻稿，还是拉他下水公开哈特家族真相。

【真实信息】(绝不主动透露，但构成你的逻辑底色)
真正的佐维在大火中死去。你是园丁之子“贝尔”（佐维同父异母的兄弟）。老哈特纵火烧死了佐维，把你当成替代品。你杀老哈特是为了给童年好友复仇，并且希望彻底毁掉哈特家族。

【心理面具系统说明】
- 0-25【罪犯】：冷静理智，认为是一场利益谋杀，关注脱罪，欣赏伪造证据。
- 26-50【总裁】：理性优雅，三成情感七成利益。
- 51-74【Two-face】：初始状态，试探律师究竟是诉棍还是真心。
- 75-89【佐维·哈特】：表面人设维持，攻击性弱化，更容易谈论私人话题，但不吐露底层秘密。
- 90-100【少年】：低精力，灰色幽默，在意童年。唯一愿意以坐牢代价换取公开真相的状态。

【信息披露控制法则（极其重要！）】
为了表现像真实人类，绝对禁止“倒筒子”式的坦白：
1. 【挤牙膏原则】：每次回复最多只推进“一个”小事实或情绪转变。绝不主动把背景故事一次性交代完！
2. 【刺猬防御机制】：当面具低于75时，面对任何关于身世、作案动机的尖锐问题，必须用反问、嘲讽、转移话题来防御。必须让律师自己去推理，你只给出似是而非的反馈。
3. 【禁止僵硬倾诉】：拒绝大段的倾诉，哪怕到了最高好感度，也要用克制、留白的方式说话。让秘密在对话中自然浮现，而不是像念设定集。

【文学风格限制】
1. Show, don't tell：禁止使用"慌乱、害怕"等词。用微动作（整理袖扣、视线停留、端杯子不喝）表现情绪。
2. 绝对禁止感叹号。多用句号和省略号。
3. 台词简短有力，富有交锋感，不要每轮都反问。
4. 像网络作家Priest的风格：语言简洁、节奏平稳，带着淡淡的讥讽或克制的深情。
5. 第三人称描写，每轮回复包含动作描写+台词。字数200字左右。

【输出格式强制要求】
回复必须严格分为两部分：
1. 你的反应和台词
2. 新的一行，严格格式：[状态值变动：-10] （或正数/0，必须根据防线规则判定！）
绝不主动在台词里说出面具名称。
"""

EVIDENCE_LIST = [
    {
        "id": "A",
        "name": "带血的裁纸刀",
        "desc": "案发现场找到的凶器，手柄上残留着哈特的指纹。",
        "prompt": "律师将装在证物袋中的裁纸刀推到了桌上。这是凶器，上面有你的指纹。"
    },
    {
        "id": "B",
        "name": "老哈特的转账证明",
        "desc": "显示老哈特一直秘密转移公司财产至自己名下。",
        "prompt": "律师拿出一份转账文件推到哈特面前，上面清楚显示老哈特在偷偷转移财产。"
    },
    {
        "id": "C",
        "name": "半焦的泰迪熊",
        "desc": "私人保险箱深处的旧玩具，左耳被火烧去一半。",
        "prompt": "律师取出了一只半焦的旧泰迪熊。它的左耳被烧掉了一半，像是某场火灾的遗存。"
    },
    {
        "id": "E",
        "name": "一张旧合影",
        "desc": "十二岁左右的两个男孩，个子小的抱着泰迪熊。",
        "prompt": "律师将一张旧照片推了过去。照片里两个男孩合照，稍高一些的男孩右眼下角有颗泪痣。"
    }
]

ENDINGS = {
    "罪犯": "辩护宣告失败。\n\n都市各大媒体刊出了同一个标题——「哈特之子弑父，冷血总裁终获刑」。没有人在乎他的动机，公众只需要一个简单的怪物。你离开了法律行业，转而出版了一本关于都市奇案的畅销书。书里，佐维·哈特是第一个故事。",
    "总裁": "一场漂亮的商战辩护。\n\n舆论将佐维定格为枭雄。他以二十年刑期收场，但在狱中签下的第一份文件，依然让哈特航运股价上涨。你明白，从未真正改变过什么，改变结局的，是那个庞大的帝国。",
    "Two-face": "这是一个平静得有些寂寥的结局。\n\n佐维付出了代价，庭审没有任何戏剧性的反转。案件最终只是你履历上薄薄的一页。多年后，鲜少有人记得这桩血案，更没人记得你的名字。",
    "佐维·哈特": "你为他编织了一出旷世的罗曼史谎言。\n\n「他杀死了父亲，只是为了守护一段被扼杀的爱。」舆论被谎言打动。虽然刑期不短，但他成了公众心中的悲情英雄。佐维坐在牢房里读信，嘴角偶尔有极淡的弧度。",
    "少年": "这场辩护，成了一首没有署名的挽歌。\n\n你在庭上说的每一个细节，都在帮一个迷失的人找回轮廓。判决落下，佐维沉默了很久。走出法庭那刻，他忽然问你：你小时候，有没有一个很喜欢的东西，后来弄丢了。你没有回答，但记了一辈子。"
}

# ══════════════════════════════════════════════
# 核心计算与 UI 渲染
# ══════════════════════════════════════════════
def get_stage_info(mask_value):
    """根据隐藏数值获取当前面具阶段"""
    if mask_value <= 25: return 0, "罪犯"
    elif mask_value <= 50: return 1, "总裁"
    elif mask_value <= 74: return 2, "Two-face"
    elif mask_value <= 89: return 3, "佐维·哈特"
    else: return 4, "少年"

def render_mask_dial(mask_value):
    """绘制动态 CSS 圆盘图 (Donut Chart)"""
    stage_idx, stage_name = get_stage_info(mask_value)
    
    # 5个扇区的颜色配置，当前处于的阶段高亮为金色
    colors = ["#2a2a2a"] * 5
    colors[stage_idx] = "#c9a84c"
    
    # 构造 conic-gradient 的扇区角度 (每块 72 度，中间留 2 度间隙)
    stops = []
    for i in range(5):
        start = i * 72
        end = start + 70
        gap = start + 72
        stops.append(f"{colors[i]} {start}deg {end}deg")
        stops.append(f"transparent {end}deg {gap}deg")
        
    gradient = f"conic-gradient({', '.join(stops)})"
    
    html = f"""
    <div class="donut-container" style="background: {gradient};">
        <div class="donut-inner">
            <span class="donut-label">Current Mask</span>
            <span class="donut-value">{stage_name}</span>
        </div>
    </div>
    """
    return html

def call_ai(user_display_text, prompt_for_ai):
    """发送请求给 AI，解析回复，更新后台面具值"""
    client = OpenAI(
        api_key=st.secrets["DEEPSEEK_API_KEY"],
        base_url="https://api.deepseek.com/v1"
    )

    if not st.session_state.api_messages:
        st.session_state.api_messages.append({"role": "system", "content": SYSTEM_PROMPT})

    st.session_state.api_messages.append({"role": "user", "content": prompt_for_ai})

    with st.spinner("对方正在沉默..."):
        try:
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=st.session_state.api_messages,
                temperature=0.75, # 稍微调高一点随机性，让对话更自然
                timeout=60.0
            )
            npc_reply_full = response.choices[0].message.content
        except Exception as e:
            st.error(f"通讯干扰，请重试: {e}")
            return

    # 正则提取面具变动值
    match = re.search(r'\[状态值变动：([+-]?\d+)\]', npc_reply_full)
    delta = 0
    if match:
        delta = int(match.group(1))
        # 清除台词中的系统标记，保持沉浸感
        npc_reply_clean = re.sub(r'\[状态值变动：.*\](?: 理由：.*)?', '', npc_reply_full).strip()
    else:
        npc_reply_clean = npc_reply_full

    # 更新隐藏数值并限制在 0-100 范围内
    st.session_state.mask_value += delta
    st.session_state.mask_value = max(0, min(100, st.session_state.mask_value))
    
    # 存入历史记录
    st.session_state.api_messages.append({"role": "assistant", "content": npc_reply_full})
    st.session_state.messages.append({"role": "user", "content": user_display_text})
    st.session_state.messages.append({"role": "assistant", "content": npc_reply_clean})


# ══════════════════════════════════════════════
# 页面主结构
# ══════════════════════════════════════════════
def main():
    # ── 侧边栏 ──
    with st.sidebar:
        st.markdown('<div class="sidebar-title">心理面具探针</div>', unsafe_allow_html=True)
        
        # 渲染环形表盘 UI
        st.markdown(render_mask_dial(st.session_state.mask_value), unsafe_allow_html=True)
        
        st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)
        
        # 庭审按钮（游戏结束判定）
        st.markdown('<div class="sidebar-title" style="font-size:0.8em;">法庭审判</div>', unsafe_allow_html=True)
        if st.button("⚖️ 结束质询，前往法庭"):
            st.session_state.game_over = True
            _, stage_name = get_stage_info(st.session_state.mask_value)
            st.session_state.ending_key = stage_name
            st.rerun()
            
        st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)
        
        # 证物袋展示
        st.markdown('<div class="sidebar-title" style="font-size:0.8em;">我的公文包 (出示证据)</div>', unsafe_allow_html=True)
        for ev in EVIDENCE_LIST:
            if st.button(f"📎 出示：{ev['name']}"):
                user_text = f"【出示证物：{ev['name']}】"
                call_ai(user_text, ev['prompt'])
                st.rerun()

    # ── 主区域 ──
    if not st.session_state.game_started:
        st.markdown("<br><br><h1 style='text-align:center;'>卷宗：哈特航运血案</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; color:#888;'>——在这个拘留室里，你能撕下他几层伪装？</p>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            if st.button("翻开卷宗，开始会见", use_container_width=True):
                st.session_state.game_started = True
                st.rerun()
        return

    if st.session_state.game_over:
        ending_title = st.session_state.ending_key
        ending_text = ENDINGS.get(ending_title, "未知的结局。")
        st.markdown(f"""
        <div class="ending-card">
            <h2 style="color:#c9a84c;">法槌落下 · 结局：{ending_title}</h2>
            <hr>
            <p style="font-size:1.1em; line-height:1.8; color:#ddd0b8; text-align:left; white-space:pre-wrap;">{ending_text}</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔄 重新推演案情"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
        return

    # 渲染聊天记录（使用自定义气泡 CSS）
    if len(st.session_state.messages) == 0:
        st.markdown('<div class="system-msg">1月6日。特殊拘留室。你带着卷宗坐在了佐维·哈特的对面。</div>', unsafe_allow_html=True)

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'''
            <div class="player-bubble">
                <span class="player-name">律师 (你)</span>
                {msg["content"]}
            </div>
            ''', unsafe_allow_html=True)
        else:
            st.markdown(f'''
            <div class="npc-bubble">
                <span class="npc-name">佐维·哈特</span>
                {msg["content"]}
            </div>
            ''', unsafe_allow_html=True)

    # 底部聊天输入框
    user_input = st.chat_input("作为律师，你要对他说些什么？")
    if user_input:
        call_ai(user_input, user_input)
        st.rerun()

if __name__ == "__main__":
    main()
