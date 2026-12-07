/*
 * 围住小猫 —— 页面装配脚本
 * 负责：初始化游戏、响应式布局切换、全屏按钮、Service Worker 注册。
 * 与 index.html 解耦，便于缓存与后续加 CSP。
 */
(function () {
  'use strict';

  var host = document.getElementById('catch-the-cat');

  // 资源加载失败兜底（CDN 被拦 / Service Worker 缓存损坏 / file:// 双击）
  if (typeof Phaser === 'undefined' || typeof CatchTheCatGame === 'undefined') {
    var container = document.querySelector('.container');
    if (container) {
      container.innerHTML =
        '<p style="padding:40px 24px;line-height:1.6;color:#5a6472;font-size:15px">' +
        '游戏资源加载失败，请刷新页面重试。<br>若通过 <code>file://</code> 直接打开，请改用本地静态服务运行。</p>';
    }
    return;
  }

  // ---------- 强制 Canvas 渲染 ----------
  // 原版 CatchTheCatGame 内写死 type: Phaser.AUTO（优先 WebGL）。雷电等 x86 模拟器
  // 的 WebView 常见 WebGL 能建上下文却渲染空白 -> 白屏。本游戏用 Canvas 足够，
  // 且低端真机更稳。Phaser.AUTO 是运行时属性访问，这里把它重定向到 CANVAS。
  try {
    if (window.Phaser && typeof Phaser.CANVAS !== 'undefined') {
      Object.defineProperty(Phaser, 'AUTO', {
        value: Phaser.CANVAS, configurable: true, writable: true
      });
    }
  } catch (e) {}

  // ---------- 初始化游戏 ----------
  window.game = new CatchTheCatGame({
    w: 11,
    h: 11,
    r: 20,
    backgroundColor: 0xffffff,
    parent: 'catch-the-cat',
    statusBarAlign: 'center',
    credit: ' '
  });

  // ---------- 响应式布局 ----------
  var compactQuery = window.matchMedia('(orientation: landscape) and (max-height: 600px)');
  var portraitQuery = window.matchMedia('(max-width: 600px) and (orientation: portrait)');
  var resetLabels = { '重置': 1, '重开': 1, 'Reset': 1, 'restart': 1 };
  var resetButton = null;
  var applied = null;
  var toastTimer = null;

  function getScene() {
    try {
      var scene = window.game && window.game.mainScene;
      if (!scene || !scene.statusBar) return null;
      return scene;
    } catch (e) {
      return null;
    }
  }

  // 按文字定位重置按钮；兼容库内可能的中英文标签，避免静默失效
  function findReset(scene) {
    var list = scene.children.list;
    for (var i = 0; i < list.length; i++) {
      var it = list[i];
      if (it && typeof it.text === 'string' && resetLabels[it.text]) return it;
    }
    return null;
  }

  function isFullscreen() {
    return !!(document.fullscreenElement || document.webkitFullscreenElement);
  }

  function initSteps(scene) {
    if (scene.__stepsHooked) return;
    scene.__stepsHooked = true;
    var steps = 0;
    var g = window.game;
    var cw = (g.scale && g.scale.width) || (g.canvas && g.canvas.width) || 440;
    var ch = (g.scale && g.scale.height) || (g.canvas && g.canvas.height) || 460;
    var label;
    try {
      label = scene.add.text(cw / 2, ch - 6, '步数 0', {
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
        fontStyle: 'bold',
        color: '#e8590c',
        stroke: '#ffffff',
        strokeThickness: 3
      });
      label.setFontSize(scene.r || 20); // 与「重置」按钮字号一致（原版用 e.r）
      label.setOrigin(0.5, 1).setDepth(100);
    } catch (e) {
      return;
    }
    function upd() { label.setText('步数 ' + steps); }

    // 玩家每筑一墙，游戏调用 cat.step()（猫走一步）——计一次
    var cat = scene.cat;
    if (cat && typeof cat.step === 'function') {
      var origStep = cat.step;
      cat.step = function () {
        var r = origStep.apply(this, arguments);
        steps++;
        upd();
        return r;
      };
    }
    // 重开时归零
    var origReset = scene.reset;
    if (typeof origReset === 'function') {
      scene.reset = function () {
        var r = origReset.apply(this, arguments);
        steps = 0;
        upd();
        return r;
      };
    }
    upd();
  }

  function applyLayout() {
    var scene = getScene();
    if (!scene) return;
    initSteps(scene);
    var compact = compactQuery.matches;
    var portrait = portraitQuery.matches;
    if (!resetButton) resetButton = findReset(scene);
    if (resetButton && resetButton.shiftedForPortrait !== portrait) {
      resetButton.shiftedForPortrait = portrait;
      resetButton.x = portrait ? scene.r * 4.25 : 0;
    }
    if (applied === compact) return;
    applied = compact;
    scene.statusBar.setVisible(!compact);
    if (resetButton) {
      resetButton.setVisible(!compact);
      if (compact) resetButton.disableInteractive();
      else resetButton.setInteractive();
    }
  }

  // ---------- 全屏（仅由按钮触发，不再首触自动进入） ----------
  function showToast(text) {
    var toast = document.getElementById('fs-toast');
    if (!toast) return;
    toast.textContent = text;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('show'); }, 2600);
  }

  function lockLandscape() {
    if (window.screen && screen.orientation && screen.orientation.lock) {
      try {
        var result = screen.orientation.lock('landscape');
        if (result && result.catch) result.catch(function () {});
      } catch (e) {}
    }
  }

  function enterFullscreen() {
    var el = document.documentElement;
    var request = el.requestFullscreen || el.webkitRequestFullscreen || el.msRequestFullscreen;
    if (!request) {
      showToast('当前浏览器不支持全屏，请旋转手机横屏');
      return;
    }
    try {
      var result = request.call(el, { navigationUI: 'hide' });
      if (result && result.then) {
        result.then(lockLandscape).catch(function () {
          showToast('全屏被拦截，请用系统浏览器打开');
        });
      } else {
        setTimeout(lockLandscape, 300);
      }
    } catch (e) {
      showToast('当前浏览器不支持全屏，请旋转手机横屏');
    }
  }

  var fsButton = document.getElementById('fs-btn');
  if (fsButton) {
    fsButton.addEventListener('click', function () {
      if (isFullscreen()) {
        var exit = document.exitFullscreen || document.webkitExitFullscreen;
        if (exit) {
          try { exit.call(document); } catch (e) {}
        }
        return;
      }
      enterFullscreen();
    });
  }

  document.addEventListener('fullscreenchange', function () {
    if (isFullscreen()) lockLandscape();
  });
  document.addEventListener('webkitfullscreenchange', function () {
    if (isFullscreen()) lockLandscape();
  });

  function onOrientationChange() {
    applied = null; // 方向变化后重新判定并应用一次
    applyLayout();
  }
  if (compactQuery.addEventListener) compactQuery.addEventListener('change', onOrientationChange);
  else if (compactQuery.addListener) compactQuery.addListener(onOrientationChange);
  if (portraitQuery.addEventListener) portraitQuery.addEventListener('change', applyLayout);
  else if (portraitQuery.addListener) portraitQuery.addListener(applyLayout);
  window.addEventListener('resize', applyLayout);
  window.addEventListener('orientationchange', applyLayout);

  // 等待场景就绪：有界轮询，最多 3s，避免异常时 rAF 无限空跑
  (function waitForScene(deadline) {
    applyLayout();
    if ((!getScene() || applied === null) && performance.now() < deadline) {
      requestAnimationFrame(function () { waitForScene(deadline); });
    }
  })(performance.now() + 3000);

  // ---------- Service Worker ----------
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('sw.js').catch(function () {});
    });
  }
})();
