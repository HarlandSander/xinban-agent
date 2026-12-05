# 安卓安装包（APK）构建说明

网页端已经能装机，但如果需要一个能下载的 `.apk`，用这里的源码构建。产物是原生 WebView 外壳，打开后加载线上网页端（`https://xinban-agent-41064.app.workbuddy.host`），所以网页更新后 App 不用重装。

## 环境

- JDK 17+（本项目用 JDK 25 验证）
- Android SDK 两个包（不需要 Android Studio、不需要 Gradle）：
  - `build-tools_r34-windows.zip` —— 取 `aapt2`、`d8`、`zipalign`、`apksigner`
  - `platform-35_r01.zip` —— 取 `android.jar`

## 构建步骤

```bash
SDK=/path/to/sdk            # 解压后的目录，内含 android-14/（build-tools）与 android-35/（platform）
mkdir -p build

# 1. 资源编译
$SDK/android-14/aapt2.exe compile --dir app/res -o build/res.zip

# 2. 链接资源 + 生成基础 APK
$SDK/android-14/aapt2.exe link -o build/unsigned.apk \
  -I $SDK/android-35/android.jar --manifest app/AndroidManifest.xml \
  --java build/gen build/res.zip

# 3. 编译 Java
javac --release 8 -encoding UTF-8 -cp $SDK/android-35/android.jar \
  -d build/classes app/src/com/xinban/agent/*.java build/gen/com/xinban/agent/R.java

# 4. dex（注意：不要用匿名内部类，d8 8.2 会 NPE）
java -cp $SDK/android-14/lib/d8.jar com.android.tools.r8.D8 --release \
  --min-api 21 --lib $SDK/android-35/android.jar \
  --output build/dex build/classes/com/xinban/agent/*.class

# 5. 把 classes.dex 塞进 APK（用 zip 工具或 Python zipfile）
# 6. 对齐
$SDK/android-14/zipalign.exe -f -p 4 build/withdex.apk build/aligned.apk

# 7. 签名
java -jar $SDK/android-14/lib/apksigner.jar sign \
  --ks xinban.keystore --ks-pass pass:<你的口令> --ks-key-alias xinban \
  --min-sdk-version 21 --v1-signing-enabled true --v2-signing-enabled true \
  --out build/XinbanAgent.apk build/aligned.apk
```

首次签名需要 keystore：

```bash
keytool -genkeypair -keystore xinban.keystore -alias xinban -keyalg RSA -keysize 2048 \
  -validity 10950 -storepass <口令> -dname "CN=Xinban Agent, OU=Mobile, O=Xinban, L=Beijing, ST=Beijing, C=CN"
```

## 注意

- **keystore 必须长期保留**，换了签名证书，老用户无法覆盖安装，只能卸载重装。
- 当前包名 `com.xinban.agent`，minSdk 21，targetSdk 35。
- `AndroidManifest.xml` 里 `usesCleartextTraffic="true"`，否则 HTTPS 页面访问局域网 `http://` 桥接会被拦。
- 未上架应用商店，安装时系统提示"未知来源"，属正常。
