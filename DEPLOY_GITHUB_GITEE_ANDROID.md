# 心伴 Agent：GitHub / Gitee 发布与 Android 使用

## 推荐发布方式

优先使用 GitHub Releases 分发 Windows 单文件 EXE。Gitee 可作为国内源码镜像；若用 Gitee 发布二进制附件，先验证目标用户能稳定下载。

### GitHub 首次发布

1. 在 GitHub 创建空仓库，例如 `xinban-agent`。
2. 在本目录执行：

```bash
git init
git add .
git commit -m "Xinban Agent v0.1"
git branch -M main
git remote add origin https://github.com/你的用户名/xinban-agent.git
git push -u origin main
```

3. 在仓库 Releases 页面创建并发布 `v0.1.1`。
4. `.github/workflows/release-windows.yml` 会在 Release 发布后自动在 Windows Runner 上构建 `XinbanAgent.exe`，并附加到 Release。
5. 从 Release 页面复制 EXE 的真实下载地址，再生成二维码：

```bash
python -m pip install -r requirements.txt
python tools/make_qr.py "https://真实的下载地址/XinbanAgent.exe"
```

生成 `XinbanAgent-download-QR.png`。必须使用真实下载地址，不能预先伪造二维码。

### Gitee 镜像

```bash
git remote add gitee https://gitee.com/你的用户名/xinban-agent.git
git push -u gitee main
```

建议 Gitee 作为源码镜像，GitHub Releases 作为 Windows EXE 主下载源，除非已验证 Gitee 附件下载稳定。

## Android 手机安装（PWA）

Android 端当前采用 PWA 网页应用，不是 APK。将 `web/` 静态文件部署到 HTTPS 网站后，用最新版 Chrome 打开，选择“安装应用”或“添加到主屏幕”。

注意：
- PWA 安装和 Service Worker 要求 HTTPS 安全上下文。
- API 地址必须指向真实部署的 HTTPS 服务；机器人控制 API 不可无认证暴露公网。
- 正式公网部署必须增加身份认证、HTTPS、来源限制、速率限制和操作日志。
- Android 蓝牙仅有设备选择入口，尚未完成真实 GATT 服务 UUID 和数据协议适配。
- Android 浏览器对 USB CDC 串口支持有限；第一版 USB 串口由 Windows EXE 本地桥接服务负责。

## Windows EXE

Windows 安装 Python 3.11+ 后运行 `build_windows.bat`，或发布 GitHub Release 后由 Actions 自动构建。产物是单文件 EXE，不是安装向导，也没有代码签名证书。发布前应进行杀毒扫描并仅从可信仓库下载。

## 当前功能边界

- 响应式页面：原型已实现。
- 网址 API 连接：基础状态接口已实现。
- Windows USB 串口：握手桥接框架已实现。
- 动作控制：默认禁用；尚未导入实机验证的动作帧。
- 蓝牙：仅有设备选择演示，未完成 GATT 数据通信。
- 聊天/模型：界面演示，尚未接入真实模型。
- 下载二维码：需先获得真实 EXE 下载 URL 后生成。
