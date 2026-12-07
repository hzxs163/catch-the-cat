# 围住小猫

<p>
  <a href="https://hzxs163.github.io/catch-the-cat/"><img alt="在线试玩" src="https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E8%AF%95%E7%8E%A9-online-2ea44f?logo=githubpages&logoColor=white"></a>
  <img alt="Phaser" src="https://img.shields.io/badge/Phaser-3.16.1-8e44ad?logo=phaser&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-vanilla-f7df1e?logo=javascript&logoColor=black">
  <img alt="离线可玩" src="https://img.shields.io/badge/%E7%A6%BB%E7%BA%BF%E5%8F%AF%E7%8E%A9-yes-2ea44f">
  <img alt="PWA" src="https://img.shields.io/badge/PWA-ready-5a0fc8">
</p>

复刻吾爱破解（52pojie）404 页面上的经典围猫小游戏。纯前端实现，无构建、无后端，打开即玩，也可完全离线运行。移动端竖屏左右贴边、右下角提供「横屏」按钮，旋转屏幕自动切换布局，横屏时自动隐藏状态栏与「重置」、棋盘铺满可用高度；支持添加到主屏幕（PWA），首次加载后断网也能继续玩。

**在线试玩：** <https://hzxs163.github.io/catch-the-cat/>

**Cloudflare Pages：** <https://hzcat.pages.dev/>

## 玩法

- 11×11 交错点阵，开局随机生成 8 面墙
- 点击空白圆点筑墙，猫每次沿可走方向移动一步
- 把猫周围六个方向全部堵死即获胜
- 猫跑到最外圈即判负
- 左下角「重置」随时重开

## 本地运行

> 提示：直接双击 `index.html`（`file://`）在现代浏览器中会禁用 Service Worker，无法离线。建议起一个本地静态服务：

```bash
python -m http.server 8000
```

然后访问 <http://127.0.0.1:8000/>。

## 项目结构

```
.
├── index.html            页面与样式（脚本已拆分，便于缓存与 CSP）
├── manifest.json         PWA 应用信息
├── sw.js                 Service Worker（离线缓存）
├── LICENSE               本仓库自有代码许可证 (MIT)
├── NOTICE                第三方组件版权与许可证声明
└── assets/
    ├── catch-the-cat.js  原版游戏逻辑 (ganlvtech/phaser-catch-the-cat)
    ├── phaser.min.js     Phaser 3.16.1
    ├── layout.js         初始化 / 响应式布局 / 全屏 / SW 注册
    ├── favicon.svg       标签页图标（矢量）
    ├── favicon-32.png    标签页图标（位图兜底）
    ├── apple-touch-icon.png  添加到主屏幕图标
    ├── icon-192.png      PWA 图标
    ├── icon-512.png
    ├── icon-maskable-192.png
    └── icon-maskable-512.png
```

## 说明

- 移动端横屏时可点右下角「横屏」按钮进入全屏，以隐藏系统状态栏；不再在首次触摸时自动全屏，避免误触。受浏览器限制，iOS Safari 无法隐藏状态栏，`screen.orientation.lock` 也仅部分安卓 Chrome 支持。

## 许可

本仓库自有代码采用 [MIT License](LICENSE)；所捆绑的 Phaser、phaser-catch-the-cat 及美术资源保留各自版权，详见 [NOTICE](NOTICE)。
- 游戏引擎与美术资源取自吾爱破解 404 页面使用的 CatchTheCatGame（基于 Phaser 3），版权归原作者所有。
- 本项目仅作学习与怀旧交流，请勿用于商业用途。
