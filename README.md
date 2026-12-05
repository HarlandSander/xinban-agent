# 心伴 Agent v0.1.3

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
- 响应式 Web/PWA 界面：首页、遥控器、动作中心、陪伴空间、模型与隐私设置。
- 网址连接：访问本地桥接服务 `/api/status`。
- Web Bluetooth / Web Serial 浏览器能力检测与设备选择入口。
- Windows 本地桥接服务：AELOS USB CDC 串口 115200 8N1；发送 `0x83` 握手并检查响应尾字节。
- 16 舵机控制帧的安全校验框架。

## 三、重要硬件安全限制
当前 `config.json` 中 `allow_hardware_write=false`，且动作帧字典为空。原因是已知协议帧头，但每个动作的完整 16 舵机角度序列和关节映射仍须按这台实体 AELOS 实测确认。程序不会伪造挥手、移动或急停帧。不要直接打开硬件写入开关；先填入经验证的动作帧并做架空/低速测试。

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

## 更新日志

### v0.1.3
- 移动端整体适配：顶部栏不再固定高度、分类条可横向滑动、动作卡片两列自适应、底部导航适配系统手势区，320–414px 宽度零横向溢出。
- 动作中心升级：分类筛选（全部 / 日常互动 / 舞蹈 / 收藏）、关键词搜索、卡片收藏（本地保存）、队列条吸底显示。
- 新增音乐中心：10 首离线曲库（Kevin MacLeod，CC BY 4.0），进度条 / 音量 / 上一首下一首 / 随机播放，可与动作队列联动「与机器人共舞」。
- PC 端保持原有响应式两栏布局不变。
