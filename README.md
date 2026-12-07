# 围住小猫

<p>
  <a href="https://hzxs163.github.io/catch-the-cat/"><img alt="在线试玩" src="https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E8%AF%95%E7%8E%A9-online-2ea44f?logo=githubpages&logoColor=white"></a>
  <a href="https://github.com/hzxs163/catch-the-cat/releases/latest"><img alt="下载" src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-APK%20%C2%B7%20EXE-informational?logo=github&logoColor=white"></a>
  <img alt="Phaser" src="https://img.shields.io/badge/Phaser-3.16.1-8e44ad?logo=phaser&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-vanilla-f7df1e?logo=javascript&logoColor=black">
  <img alt="离线可玩" src="https://img.shields.io/badge/%E7%A6%BB%E7%BA%BF%E5%8F%AF%E7%8E%A9-yes-2ea44f">
  <img alt="PWA" src="https://img.shields.io/badge/PWA-ready-5a0fc8">
  <img alt="Android" src="https://img.shields.io/badge/Android-24%2B-3DDC84?logo=android&logoColor=white">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%2F11-0078D6?logo=windows&logoColor=white">
</p>

复刻吾爱破解（52pojie）404 页面上的经典围猫小游戏。纯前端实现，无构建、无后端，打开即玩，也可完全离线运行。移动端竖屏左右贴边、右下角提供「横屏」按钮，旋转屏幕自动切换布局，横屏时自动隐藏状态栏与「重置」、棋盘铺满可用高度；棋盘底部中间实时显示**已走步数**；支持添加到主屏幕（PWA），首次加载后断网也能继续玩。

同一套前端还通过 **GitHub Actions** 自动打包为 **安卓 APK** 与 **Windows 便携 exe**，在 [Releases](https://github.com/hzxs163/catch-the-cat/releases/latest) 直接下载。

**在线试玩：** <https://hzxs163.github.io/catch-the-cat/>

**Cloudflare Pages：** <https://hzcat.pages.dev/>

## 玩法

- 11×11 交错点阵，开局随机生成 8 面墙
- 点击空白圆点筑墙，猫每次沿可走方向移动一步
- 把猫周围六个方向全部堵死即获胜
- 猫跑到最外圈即判负
- 棋盘底部中间显示**已走步数**（与「重置」同字号，重开归零）
- 左下角「重置」随时重开

## 本地运行（网页）

> 提示：直接双击 `index.html`（`file://`）在现代浏览器中会禁用 Service Worker，无法离线。建议起一个本地静态服务：

```bash
python -m http.server 8000
```

然后访问 <http://127.0.0.1:8000/>。

## 桌面与安卓构建

两条流水线都由 **GitHub Actions** 驱动，**推送 `v*` 标签即自动构建并创建 Release**（或在 [Actions](../../actions) 手动 `Run workflow`）。版本号自动递增：`versionName` 取自 tag，安卓 `versionCode = major*10000 + minor*100 + patch`。

### 安卓 APK（`android/`）

内嵌 WebView 原生壳，网页资源打包进 APK，**完全离线**，无需联网校验。

- 产物：
  - `catch-the-cat-debug`：debug 签名，可直接安装
  - `catch-the-cat-release-signed`：**release keystore 正式签名**（zip 内含 `围小猫v<版本>.apk`）
- Release 附件用 ASCII 名 `catch-the-cat-v<版本>.apk`（GitHub 会剥离附件名里的中文），并把中文显示名写进 `label`；需要中文文件名可从 artifact 取 `围小猫v<版本>.apk` 网页上传。
- 签名密钥：读取 Secrets `KEYSTORE_BASE64` / `KEYSTORE_PASSWORD` / `KEY_ALIAS`（PKCS12）。**密钥库请离线备份**，丢失将无法发布可覆盖升级的版本。
- 应用 ID `icu.catchthecat.game`，最低 Android 7.0 (API 24)。
- 本地构建：装好 JDK 17 + Android SDK 后
  ```bash
  pip install Pillow && python tools/gen_launcher_icons.py
  mkdir -p android/app/src/main/assets/www
  cp index.html manifest.json sw.js android/app/src/main/assets/www/
  cp -r assets android/app/src/main/assets/www/assets
  cd android && gradle assembleDebug -PVERSION_NAME=1.0.0
  ```

### Windows 便携 exe（`desktop/`）

原生 **WebView2 + Win32 + C++/WRL**，静态链接，产物为**单个免安装 exe（约 1MB）**。前端在构建时编译为**自包含单 HTML**（内联全部 JS）再嵌入 exe，离线可玩。

- 产物：`catch-the-cat-win-x64-v<版本>.exe`（label `围小猫v<版本>-win.exe`）
- 运行依赖系统 **WebView2 Runtime**（Win10/11 基本自带；缺失时程序弹窗提示安装）。不支持 Win7/8。
- 本地构建（需 MSVC）：
  ```bash
  python tools/build_bundle.py && python tools/emit_header.py
  cl /EHsc /std:c++17 /O2 /MT /utf-8 /I <WebView2SDK>/include \
     desktop/main.cpp /Fe:catch-the-cat.exe /link /SUBSYSTEM:WINDOWS \
     /LIBPATH:<WebView2SDK>/x64 WebView2LoaderStatic.lib advapi32.lib shell32.lib ole32.lib user32.lib
  ```

### 兼容性说明

- 渲染强制走 **Canvas**（`Phaser.AUTO` → `CANVAS`）：规避雷电等 x86 模拟器 / 低端机 WebView 的 WebGL「能建上下文却画不出」白屏问题。
- 安卓壳原生实现 `WebChromeClient` 全屏回调并采用 `SCREEN_ORIENTATION_FULL_SENSOR`：网页「横屏」按钮在 App 内可全屏，且系统「自动旋转」关闭时转动设备仍能横屏。

## 项目结构

```
.
├── index.html            页面与样式（脚本已拆分，便于缓存与 CSP）
├── manifest.json         PWA 应用信息
├── sw.js                 Service Worker（离线缓存）
├── LICENSE               本仓库自有代码许可证 (MIT)
├── NOTICE                第三方组件版权与许可证声明
├── assets/
│   ├── catch-the-cat.js  原版游戏逻辑 (ganlvtech/phaser-catch-the-cat)
│   ├── phaser.min.js     Phaser 3.16.1
│   └── layout.js         初始化 / 响应式布局 / 全屏 / 步数显示 / SW 注册
├── android/              安卓 WebView 原生壳 (Gradle / AGP 8.1)
├── desktop/
│   ├── main.cpp          Windows WebView2 原生壳 (Win32 + WRL)
│   └── (bundle 由 CI 生成，未入库)
├── tools/
│   ├── gen_launcher_icons.py   安卓启动图标（黑猫）
│   ├── build_bundle.py         前端 → 自包含单 HTML
│   └── emit_header.py          自包含 HTML → C 字节数组头
└── .github/workflows/
    ├── android.yml       构建签名 APK + 自动建 Release
    └── windows.yml       构建便携 exe + 自动建 Release
```

## 说明

- 移动端横屏时可点右下角「横屏」按钮进入全屏，以隐藏系统状态栏；不再在首次触摸时自动全屏，避免误触。受浏览器限制，iOS Safari 无法隐藏状态栏，`screen.orientation.lock` 也仅部分安卓 Chrome 支持。

## 许可

本仓库自有代码采用 [MIT License](LICENSE)；所捆绑的 Phaser、phaser-catch-the-cat 及美术资源保留各自版权，详见 [NOTICE](NOTICE)。

- 游戏引擎与美术资源取自吾爱破解 404 页面使用的 CatchTheCatGame（基于 Phaser 3），版权归原作者所有。
- 本项目仅作学习与怀旧交流，请勿用于商业用途。
