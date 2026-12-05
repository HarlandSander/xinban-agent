# 心伴 Agent（首个可运行原型）

## 当前包含
- 响应式 Web/PWA 界面：首页、遥控器、动作中心、陪伴空间、模型与隐私设置。
- 网址连接：访问本地桥接服务 `/api/status`。
- Web Bluetooth / Web Serial 浏览器能力检测与设备选择入口。
- Windows 本地桥接服务：AELOS USB CDC 串口 115200 8N1；发送 `0x83` 握手并检查响应尾字节。
- 16 舵机控制帧的安全校验框架。

## 重要硬件安全限制
当前 `config.json` 中 `allow_hardware_write=false`，且动作帧字典为空。原因是已知协议帧头，但每个动作的完整 16 舵机角度序列和关节映射仍须按这台实体 AELOS 实测确认。程序不会伪造挥手、移动或急停帧。不要直接打开硬件写入开关；先填入经验证的动作帧并做架空/低速测试。

## Windows 运行
1. 安装 Python 3.11+。
2. 双击 `run_windows.bat`。
3. 电脑浏览器打开 `http://127.0.0.1:8765`。
4. USB 串口枚举和本地串口 API 需要 `pyserial`，脚本会安装。

## 生成 Windows EXE
在 Windows 电脑上双击 `build_windows.bat`，完成后文件位于 `dist/XinbanAgent.exe`。本次开发环境不是 Windows，因此未在这里生成或声称已验证 Windows EXE。首次启动若被 Windows Defender 提示，请确认文件来源后再允许运行。

## 手机访问
手机和运行服务的电脑连接同一 Wi-Fi，在手机浏览器访问 `http://电脑局域网IP:8765`。如要在公网通过网址访问，请部署 HTTPS 服务并配置身份验证；不要将未经鉴权的机器人控制端口直接暴露到公网。iOS/Android 的蓝牙和串口 API 支持因系统、浏览器和设备而异。

## 发布与下载二维码
先把 `dist/XinbanAgent.exe` 上传到你自己的 HTTPS 文件托管/下载站，取得真实公开下载 URL，再运行：
`python tools/make_qr.py https://你的真实下载地址/XinbanAgent.exe`
二维码不能在没有真实下载地址时提前生成有效版本。

## 协议基础
- 串口：115200, 8N1
- 握手：`83`
- 控制帧头：`91 00 00 00 00 10 00 00` + 16 个角度字节
- 退出：`CC`
- 当前默认角度范围：10–190（需按具体舵机校准）

## GitHub / Gitee 发布与 Android
详见 `DEPLOY_GITHUB_GITEE_ANDROID.md`。推荐 GitHub Release 自动构建 Windows EXE；Android 使用 HTTPS PWA 安装，不是 APK。
