# 动作库提取工具

从乐聚教育控制台打包产物中提取动作帧，生成 `web/actions.json`。

## 步骤

1. 把控制台的 `build/blockly/lejublocks/` 目录放到本机，改 `extract_actions.py` 里的 `BASE` 路径。
2. `python extract_actions.py` → 生成 `actions_raw.json`（95 个积木动作）。
3. `python build_library.py` → 合并 `smart_actions.js` 的 12 个行走动作与中文名，输出 `actions_lib.json`（106 条）。
4. 把 `actions_lib.json` 复制为 `web/actions.json`。

## 数据结构

```json
{
  "id": "Push-up",
  "name": "俯卧撑",
  "cat": "进阶",
  "emoji": "💪",
  "frames": [[80,30,100,100,93,55,124,100,120,170,100,100,107,145,76,100], "..."],
  "n": 26,
  "dur": 9.8
}
```

`frames` 里每一帧的 16 个整数即下位机 `0x91` 帧的 16 路舵机角度（0~255，实际取值 10~190）。
