# -*- coding: utf-8 -*-
import re, json, os

BASE = r"C:/Users/Sanders Harland/WorkBuddy/2026-12-01-20-53-55/aelos_edu_src/build/blockly/lejublocks"
BLOCKS = os.path.join(BASE, "action_blocks_aelos_smart.js")
SMART  = os.path.join(BASE, "smart_actions.js")
LANG   = os.path.join(BASE, "language_cn.js")

blocks_src = open(BLOCKS, encoding="utf-8").read()
smart_src  = open(SMART,  encoding="utf-8").read()
lang_src   = open(LANG,   encoding="utf-8").read()

# 1) 中文名
lang = {}
for m in re.finditer(r'Blockly\.Msg\["([^"]+)"\]\s*=\s*"([^"]*)"', lang_src):
    lang[m.group(1)] = m.group(2)
print("语言条目:", len(lang))

# 2) 积木顺序 + message0 键
order = []
for m in re.finditer(r"Blockly\.Blocks\['([^']+)'\]\s*=\s*\{", blocks_src):
    name = m.group(1)
    seg = blocks_src[m.end(): m.end() + 500]
    key = re.search(r"message0:\s*'%\{BKY_([^}]+)\}'", seg)
    order.append((name, key.group(1) if key else None))
print("积木总数:", len(order))

NON_ACTION = set("""start math_number aelos_compare aelos_if aelos_if_else aelos_while wait_until
repeat_until loop sensor io_out geomagnetic_sensor geomagnetism delayed music music_stop_control
remote_control_button remote_control""".split())

# 3) 提取 Lua 代码块
def lua_blocks(src):
    out = {}
    # 匹配 Blockly.Lua['Name'] = function (...) { const code = [ ... ]; 或 直接 return
    for m in re.finditer(r"Blockly\.Lua\['([^']+)'\]\s*=\s*function\s*\([^)]*\)\s*\{", src):
        name = m.group(1)
        start = m.end()
        # 找到匹配的大括号
        depth, i = 1, start
        while i < len(src) and depth:
            c = src[i]
            if c == '{': depth += 1
            elif c == '}': depth -= 1
            i += 1
        body = src[start:i-1]
        out[name] = body
    return out

lua_main  = lua_blocks(blocks_src)
lua_smart = lua_blocks(smart_src)
print("Lua 定义(主):", len(lua_main), " (smart):", len(lua_smart))

def parse_seq(body):
    """把 MOTO* 调用解析成结构化步骤"""
    seq = []
    for m in re.finditer(r"(MOTOrigid16|MOTOsetspeed|MOTOmove16|MOTOwait)\s*\(([^)]*)\)", body):
        fn, args = m.group(1), m.group(2).strip()
        nums = [int(x) for x in re.findall(r"-?\d+", args)]
        if fn == "MOTOmove16" and len(nums) == 16:
            seq.append({"k": "move", "v": nums})
        elif fn == "MOTOrigid16" and len(nums) == 16:
            seq.append({"k": "rigid", "v": nums})
        elif fn == "MOTOsetspeed" and nums:
            seq.append({"k": "speed", "v": nums[0]})
        elif fn == "MOTOwait":
            seq.append({"k": "wait", "v": nums[0] if nums else 0})
    return seq

# 4) 组装
actions = []
missing = []
for name, key in order:
    if name in NON_ACTION:
        continue
    body = lua_main.get(name) or lua_smart.get(name)
    src_body = body
    if name in lua_smart:            # smart_actions 覆盖
        src_body = lua_smart[name]
    if not src_body:
        missing.append(name); continue
    seq = parse_seq(src_body)
    frames = [s["v"] for s in seq if s["k"] == "move"]
    if not frames:
        missing.append(name); continue
    zh = lang.get(key) or lang.get(name.upper()) or name.replace("_", " ")
    actions.append({
        "id": name,
        "name": zh,
        "key": key,
        "frames": frames,
        "steps": seq,
    })

print("解析成功:", len(actions), " 缺帧:", len(missing))
if missing: print("缺:", missing)

json.dump(actions, open(r"E:/xinban_build/tools/actions_raw.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("写出 actions_raw.json")
for a in actions[:6]:
    print(" ", a["id"], "|", a["name"], "| 帧数", len(a["frames"]), "| 步骤", len(a["steps"]))
