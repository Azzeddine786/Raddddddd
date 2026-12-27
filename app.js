(function () {
  'use strict';
  var I = window.RM_I18N || {loading:'جاري التحميل…',live:'مباشر',paused:'متوقف مؤقتاً',unavail:'البث غير متوفر حالياً',fail:'تعذّر تشغيل هذا البث. جرّب محطة أخرى أو أعد المحاولة لاحقاً.',playing:'قيد التشغيل',listen:'استمع',fav_add:'أضيفت إلى المفضلة',fav_del:'أزيلت من المفضلة',copied:'تم نسخ الرابط',brand:'راديو المغرب'};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  var toastEl = $('#toast'), toastTimer;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 2600);
  }

  /* ---------- common: menu, clock, cookie notice ---------- */
  var menuBtn = $('#menuBtn'), nav = $('#mainNav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false'); menuBtn.focus(); }
    });
  }

  var clock = $('#clock');
  if (clock) {
    var tick = function () {
      try {
        clock.textContent = new Date().toLocaleTimeString('en-GB', { timeZone: 'Africa/Casablanca', hour: '2-digit', minute: '2-digit' });
      } catch (e) { clock.textContent = ''; }
    };
    tick(); setInterval(tick, 20000);
  }

  /* ---------- article: reading progress + copy link ---------- */
  var bar2 = $('#progress'), prose = $('.prose');
  if (bar2 && prose) {
    var onScroll = function () {
      var r = prose.getBoundingClientRect(), total = r.height - window.innerHeight * 0.6;
      var pct = Math.min(100, Math.max(0, (-r.top / Math.max(total, 1)) * 100));
      bar2.style.width = pct + '%';
    };
    window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var u = b.getAttribute('data-copy');
      var done = function () { toast(I.copied); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(done, done); else done();
    });
  });

  /* ---------- FM frequency finder ---------- */
  var fqIn = $('#fqIn');
  if (fqIn) {
    var alias = {}; try { alias = JSON.parse($('#fqTool').getAttribute('data-alias')) || {}; } catch (e) {}
    var fqMsg = $('#fqMsg'), fqMore = $('#fqMore'), boxes = $$('#fqGrid .fq'), fqT;
    var fold = function (s) { s = (s || '').toLowerCase().trim(); if (s.normalize) s = s.normalize('NFD').replace(/[\u0300-\u036f\u064b-\u0652]/g, ''); return s.replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/[’'\-]/g, ' ').replace(/\s+/g, ' '); };
    boxes.forEach(function (b) { b._q = fold(b.getAttribute('data-q')); b._l = $$('li', b).map(function (l) { var nm = l.textContent.replace(/^[\d.,]+\s*/, '').trim(); return { el: l, t: fold(l.textContent + ' ' + (alias[nm] || '')) }; }); });
    var fq = function () {
      var q = fold(fqIn.value), n = 0, exact = q && boxes.some(function (b) { return (' ' + b._q + ' ').indexOf(' ' + q + ' ') > -1; });
      boxes.forEach(function (b) {
        var city = !q || (exact ? (' ' + b._q + ' ').indexOf(' ' + q + ' ') > -1 : b._q.indexOf(q) > -1), any = false;
        b._l.forEach(function (l) { var on = city || (!exact && l.t.indexOf(q) > -1); l.el.hidden = !on; if (on) any = true; });
        b.hidden = !any; if (any) n++;
      });
      if (fqMore) { if (q) fqMore.open = true; }
      document.body.classList.toggle('fq-on', !!q);
      fqMsg.textContent = !q ? '' : n ? fqMsg.getAttribute('data-some').replace('%n', n) : fqMsg.getAttribute('data-none');
    };
    fqIn.addEventListener('input', function () { clearTimeout(fqT); fqT = setTimeout(fq, 120); });
    var pq = null; try { pq = new URLSearchParams(location.search).get('q'); } catch (e) {}
    if (pq) { fqIn.value = pq; fq(); }
    else if (location.hash.length > 1) { var hb = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (hb && fqMore && fqMore.contains(hb)) { fqMore.open = true; hb.scrollIntoView(); } }
  }

  /* ---------- home: directory + player ---------- */
  var grid = $('#stationGrid');
  if (!$('#playerBar')) return;

  var stations = [];
  try { stations = JSON.parse($('#stations-data').textContent); } catch (e) {}
  var byId = {};
  stations.forEach(function (s) { byId[s.id] = s; });

  var favs = [];
  try { favs = JSON.parse(lsGet('rm_favs') || '[]'); } catch (e) { favs = []; }
  favs = favs.filter(function (f) { return byId[f] || !grid || $('.fav[data-fav="' + f + '"]'); });
  var filter = 'all', query = '';
  var cards = grid ? $$('.station', grid) : [];
  var countEl = $('#countTxt'), emptyEl = $('#emptyBox'), search = $('#mainSearch');

  function norm(s) { return (s || '').toLowerCase().trim(); }

  function applyFilter() {
    var shown = 0;
    cards.forEach(function (c) {
      var id = +c.getAttribute('data-id');
      var ok = true;
      if (filter === 'fav') ok = favs.indexOf(id) > -1;
      else if (filter.indexOf('cat:') === 0) ok = c.getAttribute('data-cat') === filter.slice(4);
      else if (filter.indexOf('lang:') === 0) ok = c.getAttribute('data-lang').indexOf(filter.slice(5)) > -1;
      if (ok && query) ok = c.getAttribute('data-search').indexOf(query) > -1;
      c.hidden = !ok;
      if (ok) shown++;
    });
    if (countEl) countEl.textContent = shown;
    if (emptyEl) emptyEl.hidden = shown > 0;
  }

  $$('.chip').forEach(function (chip) {
    chip.addEventListener('click', function () {
      $$('.chip').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
      chip.setAttribute('aria-pressed', 'true');
      filter = chip.getAttribute('data-filter');
      applyFilter();
    });
  });

  var st;
  if (search) {
    search.addEventListener('input', function () {
      clearTimeout(st);
      st = setTimeout(function () { query = norm(search.value); applyFilter(); }, 120);
    });
  }

  function setFavUi(btn, on) { btn.setAttribute('aria-pressed', on ? 'true' : 'false'); }
  cards.forEach(function (c) {
    var id = +c.getAttribute('data-id');
    setFavUi($('.fav', c), favs.indexOf(id) > -1);
    var img = $('.logo img', c);
    if (img) img.addEventListener('error', function () { img.remove(); });
  });

  (grid || document).addEventListener('click', function (e) {
    var fav = e.target.closest('.fav');
    if (fav) {
      var id = +fav.getAttribute('data-fav');
      var i = favs.indexOf(id);
      if (i > -1) favs.splice(i, 1); else favs.push(id);
      lsSet('rm_favs', JSON.stringify(favs));
      setFavUi(fav, i === -1);
      toast(i === -1 ? I.fav_add : I.fav_del);
      if (filter === 'fav') applyFilter();
      return;
    }
    var play = e.target.closest('[data-play]');
    if (play) playStation(+play.getAttribute('data-play'));
  });

  var heroPlay = $('#heroPlay');
  if (heroPlay) heroPlay.addEventListener('click', function () { playStation(1); });

  /* player */
  var audio = new Audio();
  audio.preload = 'none';
  var hls = null, currentId = null, hlsPromise = null;
  var retried = false, logged = null, errLogged = null, waitT = null;
  var t0 = 0, listenId = null;
  function track(ev, id, extra) {
    try {
      var st = byId[id], p = { station_id: id, station_name: st ? st.name : '', page_language: document.documentElement.lang || 'ar' };
      for (var k in (extra || {})) p[k] = extra[k];
      if (window.rmTrack) window.rmTrack(ev, p);   // no-op unless the visitor accepted analytics
    } catch (e) {}
  }
  function flushListen() {
    if (t0 && listenId) { var s = Math.round((Date.now() - t0) / 1000); t0 = 0; if (s >= 5) track('radio_listen', listenId, { listen_seconds: s }); }
    t0 = 0;
  }
  window.addEventListener('pagehide', flushListen);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') { var keep = t0; flushListen(); if (keep && !audio.paused) { t0 = Date.now(); } } });
  var bar = $('#playerBar'), pName = $('#pName'), pStatus = $('#pStatus'), pDot = $('#pDot'), pLogo = $('#pLogo'), playBtn = $('#playBtn');
  var ICON_PLAY = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>';
  var ICON_PAUSE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';

  function loadHls() {
    if (window.Hls) return Promise.resolve();
    if (hlsPromise) return hlsPromise;
    hlsPromise = new Promise(function (res, rej) {
      var s = document.createElement('script');
      s.src = 'https://cdn.jsdelivr.net/npm/hls.js@1';
      s.onload = res; s.onerror = rej;
      document.head.appendChild(s);
    });
    return hlsPromise;
  }

  function markPlaying() {
    cards.forEach(function (c) {
      var on = currentId === +c.getAttribute('data-id') && !audio.paused;
      c.classList.toggle('playing', on);
      var label = $('.play-label', c);
      if (label) label.textContent = on ? I.playing : I.listen;
    });
  }

  function fail() {
    clearTimeout(waitT);
    if (errLogged !== currentId) { errLogged = currentId; track('radio_error', currentId); }
    pStatus.textContent = I.unavail;
    pDot.style.background = '#777';
    playBtn.innerHTML = ICON_PLAY;
    toast(I.fail);
    markPlaying();
  }

  function playStation(id) {
    var s = byId[id];
    if (!s) return;
    if (currentId === id && !audio.paused) { audio.pause(); return; }
    flushListen(); track('radio_select', id);
    currentId = id; retried = false; logged = null; errLogged = null;
    bar.classList.add('open');
    document.body.classList.add('player-open');
    pName.textContent = s.name;
    pStatus.textContent = I.loading;
    pDot.style.background = '#f39c7d';
    pLogo.textContent = s.init;
    if (s.logo) {
      var im = new Image();
      im.alt = '';
      im.referrerPolicy = 'no-referrer';
      im.onload = function () { if (currentId === id) { pLogo.textContent = ''; pLogo.appendChild(im); } };
      im.src = s.logo;
    }
    playBtn.innerHTML = '<span class="spin"></span>';
    clearTimeout(waitT);
    waitT = setTimeout(function () {            // never leave the visitor in front of an endless spinner
      if (currentId !== id || !audio.paused && audio.currentTime > 0) return;
      if (hls) { hls.destroy(); hls = null; }
      audio.pause(); audio.removeAttribute('src'); audio.load(); fail(); if (I.slow) pStatus.textContent = I.slow;
    }, 20000);
    if (hls) { hls.destroy(); hls = null; }
    audio.pause(); audio.removeAttribute('src'); audio.load();

    if (/\.m3u8(\?|$)/.test(s.stream) && !audio.canPlayType('application/vnd.apple.mpegurl')) {
      loadHls().then(function () {
        if (currentId !== id) return;
        if (!window.Hls || !Hls.isSupported()) return fail();
        hls = new Hls();
        hls.loadSource(s.stream);
        hls.attachMedia(audio);
        hls.on(Hls.Events.MANIFEST_PARSED, function () { audio.play().catch(function (e) { if (currentId === id && !(e && e.name === 'AbortError')) fail(); }); });
        hls.on(Hls.Events.ERROR, function (_, d) { if (d && d.fatal) fail(); });
      }).catch(fail);
    } else {
      audio.src = s.stream;
      audio.play().catch(function (e) { if (currentId === id && !(e && e.name === 'AbortError')) fail(); });
    }

    if ('mediaSession' in navigator) {
      try {
        navigator.mediaSession.metadata = new MediaMetadata({ title: s.name, artist: (I.brand || 'راديو المغرب') });
        navigator.mediaSession.setActionHandler('play', function () { audio.play(); });
        navigator.mediaSession.setActionHandler('pause', function () { audio.pause(); });
        navigator.mediaSession.setActionHandler('stop', stop);
      } catch (e) {}
    }
    markPlaying();
  }

  function stop() {
    clearTimeout(waitT);
    audio.pause();
    if (hls) { hls.destroy(); hls = null; }
    audio.removeAttribute('src'); audio.load();
    currentId = null;
    bar.classList.remove('open');
    document.body.classList.remove('player-open');
    markPlaying();
  }

  audio.addEventListener('playing', function () {
    clearTimeout(waitT);
    if (logged !== currentId) { logged = currentId; track('radio_play', currentId); }
    if (!t0) { t0 = Date.now(); listenId = currentId; }
    pStatus.textContent = I.live;
    pDot.style.background = '#4ade80';
    playBtn.innerHTML = ICON_PAUSE;
    markPlaying();
  });
  audio.addEventListener('pause', function () {
    flushListen();
    if (currentId) pStatus.textContent = I.paused;
    playBtn.innerHTML = ICON_PLAY;
    markPlaying();
  });
  audio.addEventListener('error', function () {
    if (!currentId || !audio.getAttribute('src')) return;
    if (!retried) {            // one silent reconnect attempt before showing an error
      retried = true; var rid = currentId;
      pStatus.textContent = I.loading;
      setTimeout(function () { if (currentId === rid) { audio.load(); audio.play().catch(fail); } }, 2000);
      return;
    }
    fail();
  });

  playBtn.addEventListener('click', function () {
    if (!currentId) return playStation(stations[0] ? stations[0].id : 1);
    if (!audio.paused) audio.pause();
    else if (!audio.getAttribute('src') && !hls) { var again = currentId; currentId = null; playStation(again); }
    else audio.play().catch(fail);
  });
  $('#stopBtn').addEventListener('click', stop);

  /* promo banner (home only, once per browser unless dismissed) */
  var promo = $('#promo');
  if (promo && !lsGet('rm_promo')) {
    window.__rmPromo = function () { var cb = document.getElementById('rmConsent'); if (!(cb && cb.classList.contains('show'))) promo.classList.add('show'); };
    setTimeout(window.__rmPromo, 2500);
    $('#promoClose').addEventListener('click', function () {
      promo.classList.remove('show');
      lsSet('rm_promo', '1');
    });
  } else if (promo) { promo.remove(); }

  if (grid) applyFilter();
})();
