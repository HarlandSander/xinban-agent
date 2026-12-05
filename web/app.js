/* 心伴 Agent 前端逻辑：页面路由 / 动作中心 / 音乐中心 / 连接管理 */
(function () {
  'use strict';

  var base = '', connected = false, serialPort = null, queue = [];

  /* ---------------- 通用 ---------------- */
  window.toast = function (msg) {
    var t = document.getElementById('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(function () { t.classList.remove('show'); }, 2400);
  };

  window.showPage = function (id) {
    var pages = document.querySelectorAll('.page');
    for (var i = 0; i < pages.length; i++) pages[i].classList.toggle('active', pages[i].id === id);
    var navs = document.querySelectorAll('.bottom-nav button');
    for (var j = 0; j < navs.length; j++) navs[j].classList.toggle('active', navs[j].dataset.page === id);
    window.scrollTo(0, 0);
    if (history.replaceState) history.replaceState(null, '', id === 'home' ? './' : './#' + id);
    if (id === 'music') Music.restore();
  };

  var navBtns = document.querySelectorAll('.bottom-nav button');
  for (var n = 0; n < navBtns.length; n++) {
    navBtns[n].addEventListener('click', function () { window.showPage(this.dataset.page); });
  }

  /* ---------------- 动作中心 ---------------- */
  var MOTIONS = [
    { name: '挥手', emoji: '👋', cat: '日常互动', desc: '抬手打招呼' },
    { name: '鞠躬', emoji: '🙇', cat: '日常互动', desc: '礼貌问好' },
    { name: '欢呼', emoji: '🙌', cat: '日常互动', desc: '庆祝一下' },
    { name: '拥抱', emoji: '🤗', cat: '日常互动', desc: '张开双臂' },
    { name: '点头', emoji: '😊', cat: '日常互动', desc: '表示同意' },
    { name: '比心', emoji: '🫶', cat: '日常互动', desc: '送出小心心' },
    { name: '舞蹈', emoji: '💃', cat: '舞蹈', desc: '来一段律动' },
    { name: '转圈', emoji: '🌀', cat: '舞蹈', desc: '原地旋转' },
    { name: '摆手舞', emoji: '🎵', cat: '舞蹈', desc: '配合音乐摆动' },
    { name: '慢摇', emoji: '🕺', cat: '舞蹈', desc: '放松摇摆' }
  ];

  var FAV_KEY = 'xinban.favorites';
  var favs = [];
  try { favs = JSON.parse(localStorage.getItem(FAV_KEY) || '[]'); } catch (e) { favs = []; }
  if (!Array.isArray(favs)) favs = [];

  function isFav(name) { return favs.indexOf(name) > -1; }

  window.toggleFav = function (name) {
    var i = favs.indexOf(name);
    if (i > -1) { favs.splice(i, 1); window.toast('已取消收藏：' + name); }
    else { favs.push(name); window.toast('已收藏：' + name); }
    try { localStorage.setItem(FAV_KEY, JSON.stringify(favs)); } catch (e) {}
    renderActions();
  };

  var curCat = '全部', curKey = '';

  function cardHtml(m, compact) {
    var on = isFav(m.name);
    return '<div class="action-card' + (compact ? ' compact-card' : '') + '" onclick="addQueue(\'' + m.name + '\')">' +
      '<div class="emoji">' + m.emoji + '</div>' +
      '<div class="card-txt"><b>' + m.name + '</b><small>' + m.desc + '</small></div>' +
      (compact ? '' : '<button class="fav-btn' + (on ? ' on' : '') + '" onclick="event.stopPropagation();toggleFav(\'' + m.name + '\')" aria-label="收藏">' + (on ? '★' : '☆') + '</button>') +
      '</div>';
  }

  function renderActions() {
    var list = MOTIONS.filter(function (m) {
      if (curCat === '收藏') return isFav(m.name);
      if (curCat !== '全部' && m.cat !== curCat) return false;
      return true;
    }).filter(function (m) {
      if (!curKey) return true;
      return (m.name + m.desc + m.cat).toLowerCase().indexOf(curKey) > -1;
    });

    var grid = document.getElementById('actionGrid');
    var empty = document.getElementById('actionEmpty');
    if (grid) grid.innerHTML = list.map(function (m) { return cardHtml(m, false); }).join('');
    if (empty) empty.hidden = list.length > 0;

    var quick = document.getElementById('quickGrid');
    if (quick) {
      var tops = favs.length
        ? MOTIONS.filter(function (m) { return isFav(m.name); }).slice(0, 3)
        : MOTIONS.slice(0, 3);
      quick.innerHTML = tops.map(function (m) { return cardHtml(m, true); }).join('');
    }
    renderQueue();
  }
  window.renderActions = renderActions;

  var chips = document.querySelectorAll('#catChips .chip');
  for (var c = 0; c < chips.length; c++) {
    chips[c].addEventListener('click', function () {
      for (var k = 0; k < chips.length; k++) chips[k].classList.remove('active');
      this.classList.add('active');
      curCat = this.dataset.cat;
      renderActions();
    });
  }

  var searchToggle = document.getElementById('searchToggle');
  var searchRow = document.getElementById('searchRow');
  var searchInput = document.getElementById('actionSearch');
  if (searchToggle && searchRow) {
    searchToggle.addEventListener('click', function () {
      searchRow.hidden = !searchRow.hidden;
      if (!searchRow.hidden && searchInput) { searchInput.focus(); }
      if (searchRow.hidden && searchInput) { searchInput.value = ''; curKey = ''; renderActions(); }
    });
  }
  if (searchInput) {
    searchInput.addEventListener('input', function () {
      curKey = this.value.trim().toLowerCase();
      renderActions();
    });
  }

  function renderQueue() {
    var el = document.getElementById('queueText');
    if (!el) return;
    el.textContent = queue.length ? queue.join(' → ') : '暂无动作';
  }

  window.addQueue = function (name) {
    queue.push(name);
    renderQueue();
    window.toast('已加入队列：' + name);
  };

  window.clearQueue = function () {
    queue = [];
    renderQueue();
    window.toast('动作队列已清空');
  };

  window.playQueue = function () {
    if (!queue.length) { window.toast('请先选择动作'); return; }
    window.toast('动作库尚未导入实机验证帧，暂不发送指令');
  };

  /* ---------------- 音乐中心 ---------------- */
  var TRACKS = [
    { f: '06_Morning.mp3', t: 'Morning', cn: '清晨', tag: '清晨' },
    { f: '07_Evening.mp3', t: 'Evening', cn: '夜晚', tag: '夜晚' },
    { f: '03_Cloud_Dancer.mp3', t: 'Cloud Dancer', cn: '云端舞者', tag: '律动' },
    { f: '04_Brain_Dance.mp3', t: 'Brain Dance', cn: '思维之舞', tag: '专注' },
    { f: '02_Equatorial_Complex.mp3', t: 'Equatorial Complex', cn: '赤道情结', tag: '律动' },
    { f: '05_Vibing_Over_Venus.mp3', t: 'Vibing Over Venus', cn: '金星漫游', tag: '律动' },
    { f: '08_Space_Jazz.mp3', t: 'Space Jazz', cn: '太空爵士', tag: '专注' },
    { f: '09_Journey_To_Ascend.mp3', t: 'Journey To Ascend', cn: '向上之旅', tag: '治愈' },
    { f: '10_Adventures_In_Adventureland.mp3', t: 'Adventures In Adventureland', cn: '冒险乐园', tag: '律动' },
    { f: '11_Southern_Gothic.mp3', t: 'Southern Gothic', cn: '南方哥特', tag: '复古' }
  ];

  var Music = (function () {
    var audio = new Audio();
    audio.preload = 'metadata';
    var idx = -1, ready = false, seeking = false, touched = false;

    function fmt(s) {
      if (!isFinite(s) || s < 0) return '0:00';
      var m = Math.floor(s / 60), r = Math.floor(s % 60);
      return m + ':' + (r < 10 ? '0' : '') + r;
    }

    function paint() {
      var title = document.getElementById('trackTitle');
      if (!title) return;
      var cur = idx >= 0 ? TRACKS[idx] : null;
      title.textContent = cur ? cur.t + ' · ' + cur.cn : '选一首开始播放';
      document.getElementById('trackArtist').textContent = cur ? 'Kevin MacLeod · ' + cur.tag : 'Kevin MacLeod · CC BY 4.0';
      var pb = document.getElementById('playBtn');
      pb.textContent = audio.paused ? '▶' : '❚❚';
      pb.classList.toggle('playing', !audio.paused);

      var list = document.getElementById('trackList');
      if (list) {
        list.innerHTML = TRACKS.map(function (t, i) {
          return '<button class="track-item' + (i === idx ? ' on' : '') + '" data-i="' + i + '">' +
            '<span class="track-no">' + (i === idx && !audio.paused ? '▮▮' : (i + 1)) + '</span>' +
            '<span class="track-name"><b>' + t.cn + '</b><small>' + t.t + '</small></span>' +
            '<span class="track-tag">' + t.tag + '</span>' +
            '</button>';
        }).join('');
        var items = list.querySelectorAll('.track-item');
        for (var i = 0; i < items.length; i++) {
          items[i].addEventListener('click', function () { play(parseInt(this.dataset.i, 10)); });
        }
      }
    }

    function play(i) {
      if (i < 0 || i >= TRACKS.length) return;
      idx = i;
      touched = true;
      audio.src = './music/' + TRACKS[i].f;
      var p = audio.play();
      if (p && p.catch) p.catch(function () { window.toast('浏览器阻止了自动播放，请再点一次播放'); });
      paint();
    }

    function toggle() {
      if (idx < 0) { play(0); return; }
      if (audio.paused) {
        var p = audio.play();
        if (p && p.catch) p.catch(function () {});
      } else {
        audio.pause();
      }
      paint();
    }

    audio.addEventListener('timeupdate', function () {
      if (seeking) return;
      var cur = document.getElementById('curTime'), dur = document.getElementById('durTime'),
          sk = document.getElementById('seek');
      if (cur) cur.textContent = fmt(audio.currentTime);
      if (dur) dur.textContent = fmt(audio.duration);
      if (sk && audio.duration) sk.value = String(Math.round(audio.currentTime / audio.duration * 1000));
    });
    audio.addEventListener('loadedmetadata', function () {
      var dur = document.getElementById('durTime');
      if (dur) dur.textContent = fmt(audio.duration);
    });
    audio.addEventListener('ended', function () { play((idx + 1) % TRACKS.length); });
    audio.addEventListener('play', paint);
    audio.addEventListener('pause', paint);

    function bind() {
      if (ready) return;
      ready = true;
      var playBtn = document.getElementById('playBtn');
      if (playBtn) playBtn.addEventListener('click', toggle);
      var prev = document.getElementById('prevBtn');
      if (prev) prev.addEventListener('click', function () { play(idx <= 0 ? TRACKS.length - 1 : idx - 1); });
      var next = document.getElementById('nextBtn');
      if (next) next.addEventListener('click', function () { play((idx + 1) % TRACKS.length); });
      var vol = document.getElementById('vol');
      if (vol) {
        audio.volume = 0.8;
        vol.addEventListener('input', function () { audio.volume = this.value / 100; });
      }
      var seek = document.getElementById('seek');
      if (seek) {
        seek.addEventListener('input', function () { seeking = true; });
        seek.addEventListener('change', function () {
          if (audio.duration) audio.currentTime = this.value / 1000 * audio.duration;
          seeking = false;
        });
      }
      var shuffle = document.getElementById('shuffleAll');
      if (shuffle) shuffle.addEventListener('click', function () { play(Math.floor(Math.random() * TRACKS.length)); });
      var dance = document.getElementById('danceBtn');
      if (dance) dance.addEventListener('click', function () {
        if (!connected) { window.toast('先连接机器人，再让它跟着音乐摆动'); return; }
        if (queue.indexOf('摆手舞') < 0) queue.push('摆手舞');
        renderQueue();
        window.toast('已加入「摆手舞」；动作帧未实机验证，暂不发送');
      });
      var count = document.getElementById('musicCount');
      if (count) count.textContent = TRACKS.length + ' 首';
      paint();
    }

    return { bind: bind, restore: function () { bind(); paint(); } };
  })();

  /* ---------------- 连接 ---------------- */
  function setConnected(v, mode) {
    connected = v;
    var pill = document.getElementById('connectionPill');
    var remote = document.getElementById('remoteState');
    var modeText = document.getElementById('modeText');
    if (pill) { pill.textContent = v ? '已连接' : '未连接'; pill.className = 'pill' + (v ? '' : ' off'); }
    if (remote) { remote.textContent = v ? '已连接' : '未连接'; remote.className = 'pill' + (v ? '' : ' off'); }
    if (modeText) modeText.textContent = v ? mode : '未连接';
    var dn = document.getElementById('deviceName');
    if (dn) dn.textContent = v ? '心伴01' : '未连接';
    var pulse = document.getElementById('pulse');
    if (pulse) pulse.style.background = v ? '#17b88a' : '#f2b64e';
  }

  window.connectUrl = function () {
    var input = document.getElementById('serverUrl');
    var u = input ? input.value.trim() : '';
    if (!u) { window.toast('请先填写机器人服务网址'); window.showPage('profile'); return; }
    base = u.replace(/\/$/, '');
    fetch(base + '/api/status')
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d.ok) throw new Error('服务未就绪');
        setConnected(true, '网址连接');
        var msg = document.getElementById('connectMsg');
        if (msg) msg.textContent = '已连接：' + base;
        window.toast('网址服务连接成功');
      })
      .catch(function (e) {
        setConnected(false);
        var msg = document.getElementById('connectMsg');
        if (msg) msg.textContent = '连接失败：' + e.message;
        window.toast('无法连接，请检查网址和网络');
      });
  };

  window.connectBluetooth = function () {
    if (!navigator.bluetooth) { window.toast('当前浏览器不支持 Web Bluetooth；安卓请用最新版 Chrome'); return; }
    navigator.bluetooth.requestDevice({ acceptAllDevices: true })
      .then(function (d) { window.toast('已选择蓝牙设备：' + d.name + '，还需匹配 GATT 服务'); })
      .catch(function () { window.toast('蓝牙选择已取消或失败'); });
  };

  window.connectSerial = function () {
    if (!('serial' in navigator)) { window.toast('这是安卓 App：USB 串口请在电脑端使用'); return; }
    navigator.serial.requestPort()
      .then(function (port) {
        return port.open({ baudRate: 115200, dataBits: 8, stopBits: 1, parity: 'none' }).then(function () {
          serialPort = port;
          var w = port.writable.getWriter();
          return w.write(new Uint8Array([0x83])).then(function () { w.releaseLock(); });
        });
      })
      .then(function () { setConnected(true, 'USB 串口'); window.toast('串口已打开并发送握手字节'); })
      .catch(function (e) { setConnected(false); window.toast('串口连接失败：' + e.message); });
  };

  window.disconnect = function () {
    if (serialPort) { try { serialPort.close(); } catch (e) {} serialPort = null; }
    if (base) { try { fetch(base + '/api/disconnect', { method: 'POST' }); } catch (e) {} }
    setConnected(false);
    window.toast('已断开连接');
  };

  window.stopRobot = function () {
    window.toast('急停：当前版本不猜测未验证的停止帧，请使用机器人实体急停');
  };

  window.sendChat = function () {
    var i = document.getElementById('chatInput');
    if (!i || !i.value.trim()) return;
    window.toast('对话模型尚未接入；当前为界面演示');
    i.value = '';
  };

  var moves = document.querySelectorAll('[data-move]');
  for (var m = 0; m < moves.length; m++) {
    moves[m].addEventListener('click', function () {
      window.toast('移动指令「' + this.dataset.move + '」未绑定实机验证帧，未发送');
    });
  }

  /* ---------------- 启动 ---------------- */
  renderActions();
  Music.bind();

  var hash = (location.hash || '').replace('#', '');
  if (hash && document.getElementById(hash)) window.showPage(hash);
})();
