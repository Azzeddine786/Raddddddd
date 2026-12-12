/* Radio Maroc — consent manager (Google Consent Mode v2, "basic" mode).
   Nothing that tracks or serves ads is loaded before the visitor chooses.
   Core features (radio player, favourites in localStorage) never depend on consent. */
(function () {
  'use strict';
  var GTM_ID = 'GTM-MWW4PWDM', GA_ID = 'G-R5JGW5G4PD', ADS_CLIENT = 'ca-pub-6369463662612526', WPADM_ID = '473321';
  var KEY = 'rm_consent', MAX_AGE = 365 * 24 * 3600 * 1000;
  var lang = (document.documentElement.lang || 'ar').slice(0, 2);
  var TXT = {
    ar: { t: 'خصوصيتك', p: 'نستعمل التخزين المحلي لحفظ مفضلتك (ضروري). وبموافقتك نستعمل أيضاً ملفات قياس الزيارات (Google Analytics) وملفات الإعلانات. يمكنك القبول أو الرفض أو الاختيار، وتغيير قرارك في أي وقت من «إعدادات الكوكيز» أسفل الصفحة.', acc: 'قبول الكل', rej: 'رفض الكل', set: 'تخصيص', save: 'حفظ اختياري', nec: 'ضرورية: حفظ المفضلة وتشغيل الموقع (دائماً مفعّلة)', an: 'قياس الزيارات (Google Analytics): يساعدنا على معرفة المحطات والصفحات المفيدة', ad: 'الإعلانات (Google AdSense وشركاء إعلانيون): تموّل الموقع، وقد تستعمل ملفات تعريف ارتباط', more: 'سياسة الكوكيز', link: 'إعدادات الكوكيز', close: 'إغلاق' },
    fr: { t: 'Votre vie privée', p: 'Nous utilisons le stockage local pour garder vos favoris (nécessaire). Avec votre accord, nous utilisons aussi la mesure d’audience (Google Analytics) et la publicité. Vous pouvez accepter, refuser ou personnaliser, et changer d’avis à tout moment via « Paramètres des cookies » en bas de page.', acc: 'Tout accepter', rej: 'Tout refuser', set: 'Personnaliser', save: 'Enregistrer mon choix', nec: 'Nécessaires : favoris et fonctionnement du site (toujours actifs)', an: 'Mesure d’audience (Google Analytics) : nous aide à savoir quelles stations et pages sont utiles', ad: 'Publicité (Google AdSense et partenaires) : finance le site, peut utiliser des cookies', more: 'Politique de cookies', link: 'Paramètres des cookies', close: 'Fermer' },
    en: { t: 'Your privacy', p: 'We use local storage to remember your favourites (necessary). With your consent we also use audience measurement (Google Analytics) and advertising. You can accept, reject or customise, and change your mind any time via “Cookie settings” at the bottom of the page.', acc: 'Accept all', rej: 'Reject all', set: 'Customise', save: 'Save my choice', nec: 'Necessary: favourites and site operation (always on)', an: 'Audience measurement (Google Analytics): helps us see which stations and pages are useful', ad: 'Advertising (Google AdSense and partners): funds the site, may use cookies', more: 'Cookie policy', link: 'Cookie settings', close: 'Close' }
  };
  var T = TXT[lang] || TXT.ar;
  var COOKIES_URL = lang === 'fr' ? '/fr/cookies' : lang === 'en' ? '/en/cookies' : '/cookies';

  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied', wait_for_update: 500 });

  var state = { a: 0, d: 0 }, loaded = { a: 0, d: 0 };
  function read() { try { var c = JSON.parse(localStorage.getItem(KEY)); if (c && c.v === 1 && Date.now() - c.t < MAX_AGE) return c; } catch (e) {} return null; }
  function write(a, d) { try { localStorage.setItem(KEY, JSON.stringify({ v: 1, a: a, d: d, t: Date.now() })); } catch (e) {} }
  function script(src, attrs) { var s = document.createElement('script'); s.async = true; s.src = src; for (var k in (attrs || {})) s.setAttribute(k, attrs[k]); document.head.appendChild(s); return s; }

  function loadAnalytics() {
    if (loaded.a) return; loaded.a = 1;
    (function (w, d, s, l, i) { w[l] = w[l] || []; w[l].push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' }); script('https://www.googletagmanager.com/gtm.js?id=' + i); })(window, document, 'script', 'dataLayer', GTM_ID);
    script('https://www.googletagmanager.com/gtag/js?id=' + GA_ID);
    gtag('js', new Date()); gtag('config', GA_ID);
  }
  function loadAds() {
    if (loaded.d) return; loaded.d = 1;
    script('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADS_CLIENT, { crossorigin: 'anonymous' });
    script('https://js.wpadmngr.com/static/adManager.js', { 'data-admpid': WPADM_ID });
    var p = location.pathname.replace(/\/index\.html$/, '');
    if ('serviceWorker' in navigator && (p === '' || p === '/' || p === '/fr' || p === '/fr/' || p === '/en' || p === '/en/')) {
      try { navigator.serviceWorker.register('/sw.js'); } catch (e) {}
    }
  }
  function apply(a, d, initial) {
    var downgrade = !initial && ((state.a && !a) || (state.d && !d));
    state.a = a; state.d = d;
    gtag('consent', 'update', { analytics_storage: a ? 'granted' : 'denied', ad_storage: d ? 'granted' : 'denied', ad_user_data: d ? 'granted' : 'denied', ad_personalization: d ? 'granted' : 'denied' });
    if (a) loadAnalytics();
    if (d) loadAds();
    if (downgrade) { setTimeout(function () { location.reload(); }, 150); }   // scripts cannot be unloaded: reload without them
  }
  window.rmTrack = function (name, params) { if (state.a && window.gtag) gtag('event', name, params || {}); };

  /* ---------- UI ---------- */
  var css = '#rmConsent,#rmConsentSet{font-family:inherit;color:#fff6ed;background:#272225;border-radius:14px;z-index:95;box-shadow:0 8px 30px rgba(0,0,0,.35)}' +
    '#rmConsent{position:fixed;inset-inline:12px;bottom:12px;padding:14px 16px;display:none;max-width:760px;margin-inline:auto}#rmConsent.show{display:block}' +
    '#rmConsent h2{margin:0 0 6px;font-size:15px;color:#fff6ed}#rmConsent p{margin:0 0 10px;font-size:13.5px;line-height:1.7}#rmConsent a{color:#f4b496}' +
    '.rmc-row{display:flex;gap:8px;flex-wrap:wrap}.rmc-b{flex:1;min-width:110px;border:1.5px solid #f4b496;background:transparent;color:#fff6ed;border-radius:10px;padding:10px 12px;font:inherit;font-weight:700;font-size:14px;cursor:pointer}' +
    '.rmc-b.main{background:#f4b496;color:#272225}.rmc-b:focus-visible,#rmConsentSet input:focus-visible{outline:3px solid #fff;outline-offset:2px}' +
    '#rmConsentSet{position:fixed;inset:0;margin:auto;width:min(520px,92vw);height:fit-content;max-height:88vh;overflow:auto;padding:18px;display:none}#rmConsentSet.show{display:block}' +
    '#rmConsentSet label{display:flex;gap:10px;align-items:flex-start;margin:12px 0;font-size:14px;line-height:1.6}#rmConsentSet input{margin-top:5px;width:18px;height:18px;flex:none}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var box, set;
  function el(tag, attrs, html) { var e = document.createElement(tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (html) e.innerHTML = html; return e; }
  function build() {
    if (box) return;
    box = el('div', { id: 'rmConsent', role: 'dialog', 'aria-label': T.t },
      '<h2>' + T.t + '</h2><p>' + T.p + ' <a href="' + COOKIES_URL + '">' + T.more + '</a></p>' +
      '<div class="rmc-row"><button type="button" class="rmc-b main" data-a="all">' + T.acc + '</button><button type="button" class="rmc-b" data-a="none">' + T.rej + '</button><button type="button" class="rmc-b" data-a="set">' + T.set + '</button></div>');
    set = el('div', { id: 'rmConsentSet', role: 'dialog', 'aria-modal': 'true', 'aria-label': T.set },
      '<h2 style="margin:0 0 6px;font-size:16px">' + T.t + '</h2>' +
      '<label><input type="checkbox" checked disabled><span>' + T.nec + '</span></label>' +
      '<label><input type="checkbox" id="rmcA"><span>' + T.an + '</span></label>' +
      '<label><input type="checkbox" id="rmcD"><span>' + T.ad + '</span></label>' +
      '<div class="rmc-row"><button type="button" class="rmc-b main" data-a="save">' + T.save + '</button><button type="button" class="rmc-b" data-a="close">' + T.close + '</button></div>');
    document.body.appendChild(box); document.body.appendChild(set);
    function act(e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      if (a === 'all') choose(1, 1); else if (a === 'none') choose(0, 0);
      else if (a === 'set') openSet(); else if (a === 'save') choose(set.querySelector('#rmcA').checked ? 1 : 0, set.querySelector('#rmcD').checked ? 1 : 0);
      else if (a === 'close') set.classList.remove('show');
    }
    box.addEventListener('click', act); set.addEventListener('click', act);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set.classList.remove('show'); });
  }
  function openSet() { build(); set.querySelector('#rmcA').checked = !!state.a; set.querySelector('#rmcD').checked = !!state.d; box.classList.remove('show'); set.classList.add('show'); set.querySelector('#rmcA').focus(); }
  function choose(a, d) {
    var first = !read(); write(a, d); apply(a, d, false);
    if (box) box.classList.remove('show'); if (set) set.classList.remove('show');
    if (first && window.__rmPromo) window.__rmPromo();
  }
  function footerLink() {
    var nav = document.querySelector('.foot-links'); if (!nav || document.getElementById('rmCookieSettings')) return;
    var a = el('a', { href: '#', id: 'rmCookieSettings' }, T.link); a.addEventListener('click', function (e) { e.preventDefault(); openSet(); }); nav.appendChild(a);
  }
  function init() {
    var old = document.getElementById('cookieBar'); if (old && old.parentNode) old.parentNode.removeChild(old);
    footerLink();
    var c = read();
    if (c) { apply(c.a ? 1 : 0, c.d ? 1 : 0, true); } else { build(); box.classList.add('show'); }
  }
  window.rmConsentOpen = openSet;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
