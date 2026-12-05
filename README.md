# 心伴 Agent v0.1.4

**安卓 APK 扫码直下 · Windows 免安装 EXE · 国内 Gitee 直连**

---

## 一、下载与安装（普通用户看这里）

### 安卓手机（推荐，团队成员用这个）

![扫码下载安卓安装包](XinbanAgent-apk-QR.png)

**扫上面二维码 → 浏览器直接开始下载 `.apk` → 点「打开」装到手机。**

1. 扫码后浏览器自动下载安装包（161 KB，几秒完成）。
2. 下载完成点「打开」；若提示无权限，按引导允许「安装未知来源应用」。
3. 装好后桌面出现「心伴」图标，直接点开即可，无需再扫码。

备用下载地址（手填网址用）：

- `https://xinban-agent-41064.app.workbuddy.host/XinbanAgent.apk?sharecode=WQRFLC65M5`
- Gitee 发行版附件：[XinbanAgent.apk](https://gitee.com/sdf909046/xinban/releases/download/v0.1.1/XinbanAgent.apk)

> iPhone 没有可安装的 APK，请用 Safari 打开网页版 `https://xinban-agent-41064.app.workbuddy.host/?sharecode=WQRFLC65M5`，点「分享」→「添加到主屏幕」。

### 电脑安装

| 平台 | 怎么装 | 入口 |
| --- | --- | --- |
| **Windows 10 / 11** | 免安装单文件，下载后双击运行 | **[⬇ 直接下载 XinbanAgent.exe（8.4 MB）](https://gitee.com/sdf909046/xinban/releases/download/v0.1.1/XinbanAgent.exe)** |

- EXE 直链为 Gitee 官方发行版附件，国内网络可直接下载，无需登录、无需 GitHub。
- EXE 未做代码签名，首次运行 Windows Defender 可能提示「更多信息 → 仍要运行」，属正常现象。

### 关于安卓安装包

APK 是原生 WebView 外壳（`com.xinban.agent`，minSdk 21 / targetSdk 35，RSA 2048 自签名），打开后加载线上网页端，因此网页端更新后 App 无需重装。未上架应用商店，安装时系统会提示"未知来源"，属正常。自签名证书指纹：`89:93:AD:5E:66:32:CF:04:10:C3:D1:58:EE:4E:8E:4B:87:6E:F3:C5:3F:24:2A:C4:8D:C6:C5:91:5D:44:CF:09`。

---

## 二、当前包含
- 响应式 Web/PWA 界面：首页、遥控器、动作中心、音乐中心、陪伴空间、设置。
- **动作中心：乐聚官方 106 个动作**（7 类分组、搜索、收藏、队列），点卡片即下发。
- 音乐中心：10 首离线曲库（Kevin MacLeod，CC BY 4.0），可与动作联动。
- 两条控制通路：机器人 WiFi（ROS `/action_receive` 按名称）、电脑 USB 串口桥（`0x91` 按帧）。
- Windows 本地桥接服务：AELOS USB CDC 115200 8N1，`0x83` 握手 → `0x22` 就绪 → `0x91` 帧 → `0xCC` 退出。

## 三、硬件安全说明
- 动作帧来自乐聚控制台官方数据，"站立"帧实测与固件一致，但**首次执行陌生动作（尤其是翻滚、劈叉、格斗类）请架空机器人或留出空间**，并先把速度调低。
- USB 插着时下位机只走 USB 通道，UART 会全程静默；演示走 WiFi 时请拔掉 USB 线，机器人重启后由 ROS 接管串口。
- 动作名不在机器人动作库中的 7 个（前倒地起身、后倒地起身、后蹲走1、右摆拳、左摆拳、右守门、左守门）只能通过电脑 USB 桥按帧播放。

## 四、Windows 源码运行
1. 安装 Python 3.11+。
2. 双击 `run_windows.bat`。
3. 电脑浏览器打开 `http://127.0.0.1:8765`。
4. USB 串口枚举和本地串口 API 需要 `pyserial`，脚本会安装。

## 五、自行构建 EXE
在 Windows 电脑上下载本仓库源码，双击 `build_windows.bat`，完成后文件位于 `dist/XinbanAgent.exe`。首次启动若被 Windows Defender 提示，请确认文件来源后再允许运行。

## 六、手机访问局域网（调试用）
手机和运行服务的电脑连接同一 Wi-Fi，在手机浏览器访问 `http://电脑局域网IP:8765`。如要在公网通过网址访问，请部署 HTTPS 服务并配置身份验证；不要将未经鉴权的机器人控制端口直接暴露到公网。iOS/Android 的蓝牙和串口 API 支持因系统、浏览器和设备而异。

## 七、协议基础
- 串口：115200, 8N1
- 握手：`83`
- 控制帧头：`91 00 00 00 00 10 00 00` + 16 个角度字节
- 退出：`CC`
- 当前默认角度范围：10–190（需按具体舵机校准）

## 八、发布流程说明
详见 `DEPLOY_GITHUB_GITEE_ANDROID.md`。Windows EXE 由 GitHub Actions 在 `v0.1.1` Release 发布后自动构建，构建产物同步上传到 Gitee 发行版附件作为国内主下载源；Android 使用 HTTPS PWA 安装，不是 APK。

---

## 动作库（乐聚官方 106 个动作）

动作数据不是手写猜的，是从乐聚教育控制台打包产物里原样提取的：

| 来源文件 | 内容 |
| --- | --- |
| `blockly/lejublocks/action_blocks_aelos_smart.js` | 95 个动作积木，含 `MOTOrigid16 / MOTOsetspeed / MOTOmove16 / MOTOwait` 序列 |
| `blockly/lejublocks/smart_actions.js` | 12 个行走类动作（向前/后走、平移、转身） |
| `blockly/lejublocks/language_cn.js` | 中文动作名 |

`MOTOmove16(a,b,…,p)` 的 16 个参数就是下位机 `0x91` 帧的 16 路舵机角度，一一对应、单位一致（实测官方「站立」帧 `50 1E 64 64 5D 37 7C 64 78 AA 64 64 6B 91 4C 64` 与固件一致）。因此这 1046 帧可以直接下发，不需要二次换算。

生成结果：`web/actions.json`，106 条 / 74 KB，字段 `id / name / cat / emoji / frames / n / dur`。

两条执行通路：

- **手机 App / 网页 → 机器人 WiFi**：`POST /api/play {name}`，机器人侧 `act.py` 调 ROS `/action_receive` 按名称执行（需机器人动作库里有该名字，99 个官方名全部命中）。
- **电脑 USB 串口桥**：`POST /api/play {name, frames, hold}`，桥按帧逐条下发 `0x91` 并等 ACK，支持全部 105 个有帧的动作（「拥抱」官方没给帧，仅 WiFi 可执行）。

---

## 更新日志

### v0.1.4
- **动作中心接入乐聚官方动作库**：从乐聚控制台 `action_blocks_aelos_smart.js` / `smart_actions.js` 提取 **106 个动作、1046 帧舵机角度**，按「常用 / 行走 / 姿态 / 交通手势 / 进阶 / 格斗 / 足球」七类分组，支持分类筛选、关键词搜索、收藏、队列。
- 交互改为「点卡片立即执行、长按加入队列」；电脑端串口桥按帧下发 `0x91`（16 路角度），机器人端按名称走 ROS `/action_receive`。
- APK 放开混合内容限制，修复 HTTPS 页面无法访问局域网 HTTP 服务、连接机器人被浏览器静默拦断的问题。

### v0.1.3
- 移动端整体适配：顶部栏不再固定高度、分类条可横向滑动、动作卡片两列自适应、底部导航适配系统手势区，320–414px 宽度零横向溢出。
- 动作中心升级：分类筛选（全部 / 日常互动 / 舞蹈 / 收藏）、关键词搜索、卡片收藏（本地保存）、队列条吸底显示。
- 新增音乐中心：10 首离线曲库（Kevin MacLeod，CC BY 4.0），进度条 / 音量 / 上一首下一首 / 随机播放，可与动作队列联动「与机器人共舞」。
- PC 端保持原有响应式两栏布局不变。
