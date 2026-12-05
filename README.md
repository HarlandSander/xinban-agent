# 心伴 Agent v0.1.1

**Windows 免安装单文件 EXE · Android / iOS 网页安装 · 国内 Gitee 直连下载**

---

## 一、下载与安装（普通用户看这里）

| 平台 | 怎么装 | 下载入口 |
| --- | --- | --- |
| **Windows 10 / 11** | 免安装单文件，下载后双击运行 | **[⬇ 直接下载 XinbanAgent.exe（8.4 MB）](https://gitee.com/sdf909046/xinban/releases/download/v0.1.1/XinbanAgent.exe)** |
| **Android** | Chrome 打开网页版 → 菜单「添加到主屏幕 / 安装应用」 | **[打开手机版网页](https://xinban-agent-41064.app.workbuddy.host/?sharecode=WQRFLC65M5)** |
| **iOS** | Safari 打开网页版 → 分享 → 「添加到主屏幕」 | 同上 |

- EXE 直链为 Gitee 官方发行版附件，国内网络可直接下载，无需登录、无需 GitHub。
- 手机版是网页应用（PWA），不装 APK；加到主屏幕后图标和全屏体验与 App 一致，后续更新自动生效。
- EXE 未做代码签名，首次运行 Windows Defender 可能提示「更多信息 → 仍要运行」，属正常现象。

### 扫码直达本页

![扫码访问](XinbanAgent-gitee-QR.png)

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
