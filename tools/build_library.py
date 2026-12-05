# -*- coding: utf-8 -*-
"""把乐聚控制台动作整合成应用可用的动作库 actions.json"""
import json, re, os

BASE = r"C:/Users/Sanders Harland/WorkBuddy/2026-12-01-20-53-55/aelos_edu_src/build/blockly/lejublocks"
raw = json.load(open('actions_raw.json', encoding='utf-8'))

# ---- 机器人端认可的分组（中文名 → 分类）----
robot_src = open(r"E:/机器人/aelos_web/app.py", encoding='utf-8').read()
m = re.search(r"ACTIONS = \{(.*?)\n\}", robot_src, re.S)
cat_of, order_cat = {}, []
for gm in re.finditer(r'"([^"]+)":\s*\[(.*?)\]', m.group(1), re.S):
    cat = gm.group(1); order_cat.append(cat)
    for n in re.findall(r'"([^"]+)"', gm.group(2)):
        cat_of[n] = cat

# ---- 补 10 个行走动作（smart_actions.js）----
smart = open(os.path.join(BASE, "smart_actions.js"), encoding='utf-8').read()
def lua_seq(src, name):
    i = src.find("Blockly.Lua['%s']" % name)
    if i < 0: return None
    s = src.find('{', i); depth, j = 1, s + 1
    while j < len(src) and depth:
        if src[j] == '{': depth += 1
        elif src[j] == '}': depth -= 1
        j += 1
    return src[s:j]

def frames_of(body):
    out = []
    for fm in re.finditer(r"MOTOmove16\s*\(([^)]*)\)", body):
        nums = [int(x) for x in re.findall(r"-?\d+", fm.group(1))]
        if len(nums) == 16: out.append(nums)
    return out

WALK = [
    ("Take_a_quick_step_forward",       "向前快走1步"),
    ("Take_three_quick_steps_forward",  "向前快走3步"),
    ("Take_a_slow_step_forward",        "向前慢走1步"),
    ("Take_three_slow_steps_forward",   "向前慢走3步"),
    ("Take_a_slow_step_backward",       "向后慢走1步"),
    ("undefined",                       "向后快走1步"),
    ("Pan_right_1_step",                "向右平移1步"),
    ("Pan_left_1_step",                 "向左平移1步"),
    ("Turn_right_1_step",               "向右转动1步"),
    ("Turn_left_1_step",                "向左转动1步"),
]
walk = []
for blk, zh in WALK:
    body = lua_seq(smart, blk)
    fr = frames_of(body) if body else []
    if not fr: print("!! 行走缺帧:", blk, zh); continue
    walk.append({"id": blk, "name": zh, "cat": "行走", "frames": fr})

# ---- 合并 ----
lib, seen = [], set()

EMOJI_CAT = {"常用": "🤖", "行走": "🚶", "姿态": "🧘", "交通手势": "🚦",
             "进阶": "⭐", "格斗": "🥊", "足球": "⚽"}
EMOJI = {
    "挥手": "👋", "拍手": "👏", "鞠躬": "🙇", "站立": "🧍", "坐下": "🪑",
    "双手上举": "🙌", "拥抱": "🤗", "握手": "🤝",
    "下蹲": "🏋️", "举右手": "🙋", "举左手": "🙋", "前伸双手": "🤲",
    "前拥抱": "🤗", "前翻滚": "🔄", "后翻滚": "🔄", "前蹲走": "🚶",
    "伸展手臂": "💪", "压右腿": "🦵", "压左腿": "🦵",
    "拍脑袋": "🤦", "挠头": "🤔", "摆臂": "💪", "左右晃": "↔️",
    "停止信号": "✋", "减速慢行信号": "🐢", "示意车辆靠边停车信号": "🛑",
    "敬军礼": "🫡", "敬队礼": "🫡", "左转弯信号": "⬅️", "左转弯待转信号": "⬅️",
    "变道信号": "↔️", "直行信号": "⬆️", "右转弯信号": "➡️",
    "旗语LOVE": "❤️", "旗语SOS": "🆘", "旗语STOP": "🛑",
    "前倒地舞蹈": "💃", "俯卧撑": "💪", "劈跨伸腿": "🤸", "右体侧运动": "🤸",
    "右擦背": "🧽", "后仰欢呼": "🙌", "后倾展开手臂": "🕊️", "大鹏展翅": "🕊️",
    "左体侧运动": "🤸", "左右摇摆转手": "🙌", "左右晃手": "👐", "左擦背": "🧽",
    "左蹲走": "🚶", "庆祝": "🎉", "慢摇手臂": "💃", "摇手臂": "👐",
    "敲木鱼": "🪵", "斜拥抱": "🤗", "欢呼": "🎉", "献花": "💐", "瞭望": "🔭",
    "稍息立正": "🧍", "背手鞠躬": "🙇", "蹲坐敲木鱼": "🪵", "蹲起摆手": "👋",
    "金鸡独立": "🦩", "飞吻": "😘",
    "新双手前击": "👊", "右下铲": "🦵", "右侧击": "👊", "右前击": "👊",
    "右后击": "👊", "右踢": "🦶", "后仰右前踢": "🦶", "后仰左前踢": "🦶",
    "左下铲": "🦵", "左侧击": "👊", "左前击": "👊", "左后击": "👊",
    "左踢": "🦶", "连续出拳": "🥊",
    "劈叉守门": "🥅", "右侧踢": "🦶", "右脚射门": "⚽", "左侧踢": "🦶",
    "左脚射门": "⚽", "拨球": "⚽",
    "右摆拳": "🥊", "左摆拳": "🥊", "右守门": "🥅", "左守门": "🥅",
    "前倒地起身": "🔄", "后倒地起身": "🔄", "后蹲走1": "🚶",
    "向前快走1步": "🚶", "向前快走3步": "🚶", "向前慢走1步": "🚶",
    "向前慢走3步": "🚶", "向后慢走1步": "🚶", "向后快走1步": "🚶",
    "向右平移1步": "➡️", "向左平移1步": "⬅️",
    "向右转动1步": "🔃", "向左转动1步": "🔃",
}

def add(entry):
    if entry["name"] in seen: return
    seen.add(entry["name"])
    entry["emoji"] = EMOJI.get(entry["name"], EMOJI_CAT.get(entry["cat"], "🤖"))
    entry["frames"] = entry.get("frames") or []
    entry["n"] = len(entry["frames"])
    entry["dur"] = round(len(entry["frames"]) * 0.36 + 0.4, 1)
    lib.append(entry)

# 先放机器人端认可的动作（保证 WiFi 可执行），顺序按分组
by_name = {a["name"]: a for a in raw}
for cat in order_cat:
    for name in re.findall(r'"([^"]+)"', re.search(r'"%s":\s*\[(.*?)\]' % cat, m.group(1), re.S).group(1)):
        if name in by_name:
            add({"id": by_name[name]["id"], "name": name, "cat": cat,
                 "frames": by_name[name]["frames"], "src": "console"})
        elif name in {w["name"] for w in walk}:
            w = [x for x in walk if x["name"] == name][0]
            add({"id": w["id"], "name": name, "cat": cat,
                 "frames": w["frames"], "src": "console"})
        else:
            add({"id": name, "name": name, "cat": cat, "frames": [], "src": "robot-only"})

# 再补控制台有、机器人分组里没列的动作
EXTRA_CAT = {"前倒地起身": "进阶", "后倒地起身": "进阶", "后蹲走1": "进阶",
             "右摆拳": "格斗", "左摆拳": "格斗", "右守门": "足球", "左守门": "足球"}
for a in raw:
    if a["name"] not in seen:
        add({"id": a["id"], "name": a["name"], "cat": EXTRA_CAT.get(a["name"], "进阶"),
             "frames": a["frames"], "src": "console-extra"})

json.dump(lib, open(r"E:/xinban_build/tools/actions_lib.json", "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
print("动作库总数:", len(lib))
from collections import Counter
print("分组:", dict(Counter(x["cat"] for x in lib)))
print("有帧:", sum(1 for x in lib if x["n"] > 0), " 无帧:", sum(1 for x in lib if x["n"] == 0))
print("总帧数:", sum(x["n"] for x in lib))
print("无帧项:", [x["name"] for x in lib if x["n"] == 0])
print("大小:", os.path.getsize(r"E:/xinban_build/tools/actions_lib.json"), "字节")
