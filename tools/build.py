# -*- coding: utf-8 -*-
"""Radio Maroc site generator.   python3 tools/build.py   -> rewrites the HTML pages, sitemap, feeds and data files in place.
Content: tools/content/   Frequencies: tools/sources/*.tsv   Stations and streams: data/stations.json   See tools/README.md"""
import os, re, sys, json, html, hashlib
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, 'content')]
import freq as F, names as N
from ui import UI, CITY, CAT, LANGWORD, LANGS, LANG_NAME, DIR, OG_LOCALE, PREFIX, SITE, AR_NAME, FR_NAME, EN_NAME
from strings import X
from stations import STATIONS
from guides import GUIDES
from articles import ARTICLES
TODAY = '2026-12-27'; SAME = {'terms': '2026-12-07', 'disclaimer': '2026-12-07', 'contact': '2026-12-07'}  # pages whose text has not changed keep their old date
EMAIL = 'contact@radiomaroc.live'
PLAY_URL = 'https://play.google.com/store/apps/details?id=com.maradioazdhj.radiomoroccoandab'
rd = lambda p: open(p, encoding='utf8').read()
def wr(rel, s):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = s.strip() + '\n'
    if os.path.exists(p) and rd(p) == s: return
    open(p, 'w', encoding='utf8').write(s)
esc = lambda s: html.escape(s, quote=True)
strip = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
LEGAL = json.load(open(os.path.join(HERE, 'content', 'legal.json'), encoding='utf8'))
ALL = json.load(open(os.path.join(ROOT, 'data', 'stations.json'), encoding='utf8'))['stations']
STN = {s['id']: s for s in ALL if s['status'] != 'off'}
ORDER = [1, 14, 15, 16, 18, 17, 19, 20, 21, 22, 23, 24, 34, 25, 29, 33, 30, 31, 32, 26, 28] + list(range(2, 14)) + list(range(35, 49))
ORDER = [i for i in ORDER if i in STN]; assert set(ORDER) == set(STN)
LIVE = [i for i in ORDER if STN[i]['status'] == 'live']
ST_KEY = {v['id']: k for k, v in STATIONS.items()}; SVC_KEY = {v['svc']: k for k, v in STATIONS.items()}
SVC_ID = {s['service']: s['id'] for s in ALL if s['service'] and s['status'] == 'live'}
ASSET = {n: hashlib.md5(open(os.path.join(ROOT, n), 'rb').read()).hexdigest()[:10] for n in ('style.css', 'app.js', 'consent.js')}
CSS_MIN = re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', open(os.path.join(ROOT, 'style.css'), encoding='utf-8').read(), flags=re.S))

# ---------------------------------------------------------------- registry
def slug(key, lang):
    if key == 'home': return ''
    if key == 'articles': return 'articles'
    if key in STATIONS: return STATIONS[key]['slug'][lang]
    if key in GUIDES: return GUIDES[key]['slug'][lang]
    if key in ARTICLES: return ARTICLES[key][lang][0]
    return LEGAL[key][lang]['slug']
url = lambda key, lang: PREFIX[lang] + '/' + slug(key, lang)
absu = lambda p: SITE + p
def meta(key, lang):
    if key in ARTICLES:
        a = ARTICLES[key]; s, h1, mt, md = a[lang]
        return dict(h1=h1, mt=mt, md=md, img=a['img'], og=a['og'], pill=a['pill'], pub=a['pub'], rel=a['rel'], kind='article')
    if key in GUIDES:
        g = GUIDES[key]; t = g[lang]
        return dict(h1=t['h1'], mt=t['mt'], md=t['md'], img=g['img'], og=g['og'], pill=g['pill'], pub=g['pub'], rel=g['rel'], kind='article')
    s = STATIONS[key]; t = s[lang]
    return dict(h1=t['h1'], mt=t['mt'], md=t['md'], img='art-stations.svg', og='og-home.jpg', pill='pill_station', pub='2026-11-20', kind='station')
def sname(sid, lang):
    d = {'ar': AR_NAME, 'fr': FR_NAME, 'en': EN_NAME}[lang]
    if sid == 31: return {'ar': 'مونت كارلو الدولية', 'fr': 'Monte Carlo Doualiya', 'en': 'Monte Carlo Doualiya'}[lang]
    if sid == 34: return {'ar': 'أزوان', 'fr': 'Radio Azawan', 'en': 'Radio Azawan'}[lang]
    if sid == 29: return {'ar': 'راديو بلوس', 'fr': 'Radio Plus', 'en': 'Radio Plus'}[lang]
    if sid == 25: return {'ar': 'راديو 2M', 'fr': 'Radio 2M', 'en': 'Radio 2M'}[lang]
    n = d.get(sid, STN[sid]['name'])
    return n if lang == 'ar' else n.replace('أضواء', 'Adwaa')
CITY2 = dict(CITY); CITY2['باريس'] = {'ar': 'باريس', 'fr': 'Paris', 'en': 'Paris'}
LW = dict(LANGWORD); LW['حسانية'] = {'ar': 'حسانية', 'fr': 'hassani', 'en': 'Hassaniya'}
cityname = lambda c, lang: CITY2.get(c, {}).get(lang, c)
def dec(v, lang): return F.mhz(v).replace('.', ',') if lang == 'fr' else F.mhz(v)
def num(n, lang): return f'{n:,}'.replace(',', '\u202f' if lang == 'fr' else ',')

# ---------------------------------------------------------------- data macros
def btn(sid, lang):
    if sid not in STN or STN[sid]['status'] != 'live': return ''
    return '<button class="pl" type="button" data-play="%d" aria-label="%s">▶</button>' % (sid, esc(UI[lang]['listen_to'].replace('{name}', sname(sid, lang))))
def svc_html(k, lang):
    n = esc(N.svc(k, lang))
    return '<a href="%s">%s</a>' % (url(SVC_KEY[k], lang), n) if k in SVC_KEY else n
def kind_of(k): return 'pub' if k in F.PUB else 'reg' if k.startswith('reg-') else 'priv'
def m_dial(arg, lang):
    x = X[lang]; rows = ''
    for v, k in F.dial(arg):
        rows += '<tr><td class="mz" dir="ltr">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (dec(v, lang), svc_html(k, lang), x[kind_of(k)], btn(SVC_ID.get(k, -1), lang))
    return '<div class="tw"><table class="freq dialt"><thead><tr><th>MHz</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div><p class="freq-src">%s</p>' % (x['station'], x['type'], x['live'], rows, src_note(lang))
def src_note(lang):
    return X[lang]['src_note'].replace('{p}', F.URL_PRIV).replace('{q}', F.URL_PUB)
def vals(site, k, lang):
    d = F.SITES[site]
    if k == 'reg': L = [v for s in d if s.startswith('reg-') for v in d[s]]
    else: L = d.get(k, [])
    return ' / '.join(dec(v, lang) for v in sorted(L))
def matrix(svcs, cities, lang):
    h = ''.join('<th scope="col">%s</th>' % (svc_html(k, lang) if k != 'reg' else esc(N.svc(k, lang))) for k in svcs)
    r = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (esc(N.city(c, lang)), ''.join('<td dir="ltr">%s</td>' % (vals(c, k, lang) or '<span aria-label="%s">–</span>' % X[lang]['none']) for k in svcs)) for c in cities)
    return '<div class="tw"><table class="freq mx"><thead><tr><th scope="col">%s</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (X[lang]['city'], h, r)
def m_matrix(arg, lang):
    a, b = arg.split('|'); return matrix(a.split(','), b.split(','), lang) + '<p class="freq-src">%s</p>' % src_note(lang)
def m_route(arg, lang): return matrix(N.ROUTE_SVC, N.ROUTES[arg], lang)
def m_freqof(arg, lang):
    k, n = arg.split('|'); sites = [c for c in N.MAIN if k in F.SITES[c]][:int(n)]
    return '<ul class="fgrid">%s</ul><p class="freq-src">%s</p>' % (''.join('<li><span>%s</span><b dir="ltr">%s</b></li>' % (esc(N.city(c, lang)), vals(c, k, lang)) for c in sites), src_note(lang))
def m_diff(arg, lang):
    a, b = arg.split('|'); g = lambda s: {k for k in F.SITES[s] if not k.startswith('reg-')}
    out = ''
    for s, o in ((a, b), (b, a)):
        only = sorted(g(s) - g(o))
        out += '<li><strong>%s</strong> %s</li>' % (X[lang]['only'].replace('{c}', N.city(s, lang)), ', '.join('%s (%s)' % (esc(N.svc(k, lang)), vals(s, k, lang)) for k in only).replace(', ', '، ' if lang == 'ar' else ', ') or X[lang]['nothing'])
    return '<ul>%s</ul>' % out
def m_cover(arg, lang):
    x = X[lang]; rows = sorted(((p, k) for k, (p, n, d) in F.STATS.items()), reverse=True); mx = rows[0][0]; out = ''
    for p, k in rows:
        n = F.STATS[k][1] or F.count(k)
        name = x['snrt4'] if k == 'nationale' else svc_html(k, lang)
        out += '<li><span class="cv-n">%s</span><span class="cv-b" aria-hidden="true"><i style="width:%d%%"></i></span><span class="cv-v">%s</span></li>' % (name, round(p / mx * 100), x['cov_v'].replace('{p}', (('%.1f' % (p / 1e6)).replace('.', ',') if lang == 'fr' else '%.1f' % (p / 1e6))).replace(x['cov_n'], x['many'] if k == 'nationale' else '%d ترددات' % n if lang == 'ar' and 3 <= n % 100 <= 10 else x['cov_n'].replace('{n}', str(n))))
    return '<ul class="cover">%s</ul><p class="freq-src">%s</p>' % (out, x['cov_src'].replace('{u}', F.URL_STATS))
def m_timeline(arg, lang):
    ev = [(d, t[N.LI[lang]]) for d, t in TIMELINE]
    return '<ol class="tl">%s</ol><p class="freq-src">%s</p>' % (''.join('<li><time>%s</time><span>%s</span></li>' % (fdate(d, lang), t) for d, t in ev), X[lang]['tl_src'])
def m_regional(arg, lang):
    x = X[lang]; out = ''
    for k, p in sorted(N.REG_POP.items(), key=lambda t: -t[1]):
        L = F.of('reg-' + k); home = N.REG[k]
        order = sorted(L, key=lambda s: (s != home, s not in N.MAIN, s))
        cells = ('، ' if lang == 'ar' else ', ').join('%s <b dir="ltr">%s</b>' % (esc(N.city(s, lang)), ' / '.join(dec(v, lang) for v in L[s])) for s in order[:7])
        more = len(order) - 7
        out += '<tr><th scope="row">%s</th><td>%s%s</td><td>%s</td></tr>' % (esc(N.city(home, lang)), cells, (' ' + x['more_sites'].replace('{n}', str(more))) if more > 0 else '', x['mill'].replace('{p}', (str(p).replace('.', ',') if lang == 'fr' else str(p))))
    return '<div class="tw"><table class="freq"><thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>%s</tbody></table></div><p class="freq-src">%s</p>' % (x['regst'], x['freqs'], x['pop'], out, x['reg_src'])
def m_datause(arg, lang):
    x = X[lang]; f = lambda v: ('%.1f' % v).replace('.', ',') if lang == 'fr' else '%.1f' % v
    ex = {64: 'Medina FM', 128: 'Hit Radio, Radio Mars, Med Radio, Azawan'}
    rows = ''.join('<tr><td dir="ltr">%d kbit/s</td><td>%s %s</td><td>%s %s</td><td>%s</td></tr>' % (k, f(k * .45), x['mb'], f(k * .45 * 60 / 1000), x['gb'], ex.get(k, '–')) for k in (32, 64, 96, 128, 192))
    return '<div class="tw"><table class="freq"><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>' % (x['rate'], x['perh'], x['perm'], x['eg'], rows)
def m_checks(arg, lang):
    x = X[lang]; sep = '، ' if lang == 'ar' else ', '
    nm = lambda ids: sep.join('<a href="%s">%s</a>' % (url(ST_KEY[i], lang), esc(sname(i, lang))) if i in ST_KEY else esc(sname(i, lang)) for i in ids)
    ok = [i for i in LIVE if STN[i]['checked']]; fm = [i for i in ORDER if STN[i]['status'] == 'fm']; bad = [18, 20, 26, 28]
    rest = len([i for i in LIVE if i not in ok and i not in bad])
    return '<ul class="checks"><li class="ok"><strong>%s</strong> %s.</li><li class="wa"><strong>%s</strong> %s. %s</li><li class="no"><strong>%s</strong> %s. %s</li></ul><p>%s</p>' % (
        x['ck_ok'], nm(ok), x['ck_bad'], nm(bad), x['ck_bad2'], x['ck_fm'], nm(fm), x['ck_fm2'].replace('{u}', url('fm-frequencies', lang)), x['ck_rest'].replace('{n}', str(rest)))
def m_stlist(arg, lang): return stlist([int(i) for i in arg.split(',')], lang)
def m_play(arg, lang):
    i = int(arg); return '<button class="btn btn-red btn-sm" type="button" data-play="%d">▶ %s</button>' % (i, esc(UI[lang]['listen_to'].replace('{name}', sname(i, lang))))
def stlist(ids, lang):
    u = UI[lang]; out = ''
    for i in ids:
        s = STN[i]; n = esc(sname(i, lang)); nm = '<a href="%s">%s</a>' % (url(ST_KEY[i], lang), n) if i in ST_KEY else n
        m = ' · '.join([cityname(s['city'], lang), CAT[s['cat']][lang], ('، ' if lang == 'ar' else ', ').join(LW[l][lang] for l in s['lang'])])
        b = '<button class="btn btn-red btn-sm" type="button" data-play="%d" aria-label="%s">▶ %s</button>' % (i, esc(u['listen_to'].replace('{name}', sname(i, lang))), u['listen']) if s['status'] == 'live' else '<a class="btn btn-line btn-sm" href="%s">%s</a>' % (url(ST_KEY[i], lang) if i in ST_KEY else url('fm-frequencies', lang), X[lang]['fm_btn'])
        out += '<li><div class="sl-main"><b>%s</b><span class="sl-meta">%s</span></div>%s</li>' % (nm, esc(m), b)
    return '<ul class="stn-list">%s</ul>' % out
def m_freqtool(arg, lang):
    x = X[lang]; others = sorted((s for s in F.SITES if s not in N.MAIN), key=lambda s: F.slug(s))
    def box(s):
        q = ' '.join(sorted({s, F.slug(s).replace('-', ' '), N.city(s, 'ar'), N.city(s, 'en')})).lower()
        li = ''.join('<li><b dir="ltr">%s</b> %s</li>' % (dec(v, lang), esc(N.svc(k, lang))) for v, k in F.dial(s))
        return '<div class="fq" id="%s" data-q="%s"><h3>%s</h3><ul>%s</ul></div>' % (F.slug(s), esc(q), esc(N.city(s, lang)), li)
    return ('<div class="fqt" id="fqTool" data-alias="%s"><label for="fqIn">%s</label><div class="fqt-row"><input id="fqIn" type="search" autocomplete="off" list="fqList" placeholder="%s"></div>'
            '<datalist id="fqList">%s</datalist><p id="fqMsg" role="status" data-none="%s" data-some="%s"></p></div>'
            '<div id="fqGrid"><h2>%s</h2><div class="fqg">%s</div><h2>%s</h2><details class="fq-more" id="fqMore"><summary>%s</summary><div class="fqg">%s</div></details></div>'
            '<p class="freq-src">%s <a href="/data/moroccan-fm-frequencies.csv" download>%s</a></p>') % (
        esc(json.dumps({N.svc(k, lang): ' '.join(v).lower() for k, v in N.SVC.items() if k != 'reg'}, ensure_ascii=False)), x['fq_label'], esc(x['fq_ph']), ''.join('<option value="%s"></option>' % esc(N.city(s, lang)) for s in N.MAIN + others), esc(x['fq_none']), esc(x['fq_some']),
        x['fq_main'], ''.join(box(s) for s in N.MAIN), x['fq_other'], x['fq_open'].replace('{n}', str(len(others))), ''.join(box(s) for s in others), src_note(lang), x['csv'])
MACROS = dict(DIAL=m_dial, MATRIX=m_matrix, ROUTE=m_route, FREQOF=m_freqof, DIFF=m_diff, COVER=m_cover, TIMELINE=m_timeline, REGIONAL=m_regional, DATAUSE=m_datause, CHECKS=m_checks, STLIST=m_stlist, PLAY=m_play, FREQTOOL=m_freqtool)
from timeline import TIMELINE
def expand(t, lang):
    t = re.sub(r'\{\{([A-Z]+)(?::([^}]*))?\}\}', lambda m: MACROS[m.group(1)](m.group(2), lang), t)
    t = re.sub(r'\{link:([a-z0-9\-]+)\}', lambda m: url(m.group(1), lang), t)
    for k in LEGAL: t = t.replace('{%s}' % k, url(k, lang))
    t = t.replace('{home}', url('home', lang)).replace('{email}', EMAIL)
    assert not re.search(r'\{[a-z:0-9\-]+\}', t), re.search(r'.{40}\{[a-z:0-9\-]+\}', t).group(0)
    return t

# ---------------------------------------------------------------- shell
def fdate(d, lang):
    p = d.split('-')
    if len(p) == 1: return p[0]
    M = {'ar': 'يناير فبراير مارس أبريل ماي يونيو يوليوز غشت شتنبر أكتوبر نونبر دجنبر', 'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre', 'en': 'January February March April May June July August September October November December'}[lang].split()
    m = M[int(p[1]) - 1]
    if len(p) == 2: return '%s %s' % (m, p[0])
    dd = str(int(p[2])); dd = '1er' if lang == 'fr' and dd == '1' else dd
    return '%s %s %s' % (dd, m, p[0])
KEYS = ['home', 'articles'] + list(STATIONS) + list(GUIDES) + list(ARTICLES) + list(LEGAL)
def head(key, lang, title, desc, og, typ, ld, pub=None, mod=None):
    u = UI[lang]; c = absu(url(key, lang)); img = absu('/' + og)
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, absu(url(key, l))) for l in LANGS) + '<link rel="alternate" hreflang="x-default" href="%s">\n' % absu(url(key, 'ar'))
    font = 'https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&amp;display=swap'
    p = ['<!DOCTYPE html>\n<html lang="%s" dir="%s">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n' % (lang, DIR[lang], esc(title), esc(desc), c), alt,
         '<meta name="robots" content="index,follow,max-image-preview:large">\n<meta name="google-adsense-account" content="ca-pub-6369463662612526">\n<meta name="theme-color" content="#b63539">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="icon" href="/icon-192.png" sizes="192x192" type="image/png">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/manifest.webmanifest">\n<link rel="alternate" type="application/rss+xml" title="%s" href="%s/feed.xml">\n' % (esc(u['brand_plain']), PREFIX[lang]),
         '<meta property="og:site_name" content="%s">\n<meta property="og:locale" content="%s">\n%s<meta property="og:type" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n<meta property="og:image" content="%s">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="%s">\n' % (
             esc(u['brand_plain']), OG_LOCALE[lang], ''.join('<meta property="og:locale:alternate" content="%s">\n' % OG_LOCALE[l] for l in LANGS if l != lang), typ, esc(title), esc(desc), c, img, esc(title))]
    if pub: p.append('<meta property="article:published_time" content="%sT08:00:00+00:00">\n<meta property="article:modified_time" content="%sT08:00:00+00:00">\n' % (pub, mod))
    p.append('<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n<meta name="twitter:image" content="%s">\n' % (esc(title), esc(desc), img))
    # The home pages inline the CSS (one round trip less before first paint); the other pages share the cached file.
    css = '<style>%s</style>' % CSS_MIN if key == 'home' else '<link rel="stylesheet" href="/style.css?v=%s">' % ASSET['style.css']
    p.append(css + '\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="%s" media="print" onload="this.media=\'all\'">\n<noscript><link rel="stylesheet" href="%s"></noscript>\n' % (font, font))
    p.append('<script type="application/ld+json">%s</script>\n</head>\n' % json.dumps({'@context': 'https://schema.org', '@graph': ld}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    return ''.join(p)
def header(key, lang, cur=''):
    u = UI[lang]; home = url('home', lang)
    a = lambda h, t, k: '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if cur == k else '', t)
    nav = a(home + '#radios', u['stations'], 'stations') + a(url('fm-frequencies', lang), X[lang]['nav_freq'], 'fm-frequencies') + a(url('articles', lang), u['articles'], 'articles') + a(url('about', lang), u['about'], 'about') + a(url('contact', lang), u['contact'], 'contact')
    sw = ''.join('<a href="%s" hreflang="%s" lang="%s" title="%s"%s>%s</a>' % (url(key, l) if key else url('home', l), l, l, LANG_NAME[l], ' aria-current="true"' if l == lang else '', l.upper()) for l in LANGS)
    return ('<body>\n<a class="skip" href="#main">%s</a>\n<header class="top"><div class="wrap top-inner">\n<a class="brand" href="%s" aria-label="%s"><img src="/app-icon-96.png" alt="" width="44" height="44"><span><span class="brand-name">%s</span><span class="brand-sub">RADIO MAROC</span></span></a>\n'
            '<nav class="nav" id="mainNav" aria-label="%s">%s</nav>\n<div class="tools"><time class="clock" id="clock" aria-hidden="true"></time><div class="langsw" role="group" aria-label="%s">%s</div><button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainNav">%s</button></div>\n</div></header>\n') % (
            u['skip'], home, esc(u['brand_plain'] + ' - ' + u['home']), u['brand_html'], u['nav_label'], nav, u['lang_label'], sw, u['menu'])
def footer(lang):
    u = UI[lang]; x = X[lang]
    L = lambda ks: ''.join('<a href="%s">%s</a>' % (h, t) for h, t in ks)
    disc = [(url('home', lang) + '#radios', u['stations']), (url('fm-frequencies', lang), x['nav_freq']), (url('articles', lang), u['articles']), (url('car', lang), x['ft_car']), (url('fix', lang), x['ft_fix'])]
    pol = [(url(k, lang), t) for k, t in (('about', u['about']), ('contact', u['contact']), ('copyright', x['ft_copy']), ('disclaimer', u['disclaimer']), ('terms', u['terms']), ('privacy', u['privacy']), ('cookies', u['cookies']))]
    return ('<footer class="foot"><div class="wrap">\n<div class="foot-in">\n<div><b>%s</b><p>%s</p></div>\n<nav class="foot-col" aria-label="%s"><b>%s</b>%s</nav>\n<nav class="foot-col foot-links" aria-label="%s"><b>%s</b>%s</nav>\n</div>\n<div class="copy">%s</div>\n</div></footer>\n') % (
        u['brand_plain'], x['foot_tag'], x['ft_disc'], x['ft_disc'], L(disc), x['ft_pol'], x['ft_pol'], L(pol), u['copy'])
def tail(lang, ids=None, extra=''):
    u = UI[lang]; s = ''
    if ids:
        s = ('<div class="player" id="playerBar" role="region" aria-label="%s"><div class="wrap player-in"><div class="logo" id="pLogo">RM</div><div class="pid"><b id="pName">%s</b><div class="pstat"><span class="dot" id="pDot" style="background:#777"></span><span id="pStatus" aria-live="polite">%s</span></div></div>'
             '<button class="pbtn" id="playBtn" type="button" aria-label="%s"><svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></button><button class="pstop" id="stopBtn" type="button" aria-label="%s"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M18 6L6 18M6 6l12 12"/></svg></button></div></div>\n') % (u['player_aria'], u['p_choose'], u['p_ready'], u['p_toggle'], u['p_close'])
        s += '<script type="application/json" id="stations-data">%s</script>\n' % json.dumps([dict(id=i, name=sname(i, lang), init=STN[i]['init'], stream=STN[i]['stream'], logo=STN[i]['logo']) for i in ids], ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    s += '<div class="toast" id="toast" role="status" aria-live="polite"></div>\n'
    if lang != 'ar' or True: s += '<script>window.RM_I18N=%s</script>\n' % json.dumps(dict(u['js'], brand=u['brand_plain'], slow=X[lang]['slow']), ensure_ascii=False, separators=(',', ':'))
    return s + '<script src="/consent.js?v=%s" defer></script>\n<script src="/app.js?v=%s" defer></script>\n%s</body>\n</html>' % (ASSET['consent.js'], ASSET['app.js'], extra)
ORG = {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'Radio Maroc', 'alternateName': 'راديو المغرب', 'url': SITE + '/', 'email': EMAIL, 'logo': {'@type': 'ImageObject', 'url': SITE + '/app-icon.png', 'width': 512, 'height': 512}}
WEB = lambda lang: {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'Radio Maroc', 'alternateName': 'راديو المغرب', 'inLanguage': ['ar', 'fr', 'en'], 'publisher': {'@id': SITE + '/#org'}}
def crumbs(items, lang):
    ld = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': absu(p)} for i, (n, p) in enumerate(items)]}
    h = '<nav class="crumbs" aria-label="%s">%s</nav>' % (UI[lang]['crumbs_label'], ' › '.join('<a href="%s">%s</a>' % (p, esc(n)) if i < len(items) - 1 else '<span aria-current="page">%s</span>' % esc(n) for i, (n, p) in enumerate(items)))
    return ld, h
def used(body): return [int(i) for i in dict.fromkeys(re.findall(r'data-play="(\d+)"', body))]
def card(key, lang, lazy=True):
    m = meta(key, lang); u = UI[lang]
    return '<a class="acard" href="%s"><div class="thumb"><img src="/%s" alt="" width="1200" height="630" decoding="async" loading="lazy"></div><div class="body"><span class="pill">%s</span><h3>%s</h3><p>%s</p></div></a>' % (url(key, lang), m['img'], u[m['pill']], esc(m['h1']), esc(m['md']))
def toc(body):
    L = []
    def r(m):
        i = m.group(1) or 's%d' % (len(L) + 1); L.append((i, strip(m.group(2)))); return '<h2 id="%s">%s</h2>' % (i, m.group(2))
    return re.sub(r'<h2(?: id="([^"]+)")?[^>]*>(.*?)</h2>', r, body, flags=re.S), L

# ---------------------------------------------------------------- pages
def page_article(key, lang):
    u = UI[lang]; x = X[lang]; m = meta(key, lang); st = STATIONS.get(key)
    if st: body = station_body(key, lang)
    elif key in GUIDES: body = expand(GUIDES[key][lang]['body'], lang)
    else: body = expand(rd(os.path.join(HERE, 'content', 'articles', '%s.%s.inc' % (key, lang))), lang)
    body, L = toc(body); path = url(key, lang); words = len(strip(body).split())
    cr, ch = crumbs([(u['home'], url('home', lang))] + ([] if st else [(u['articles'], url('articles', lang))]) + [(m['h1'] if not st else sname(st['id'], lang), path)], lang)
    page = {'@type': 'WebPage', '@id': absu(path) + '#page', 'url': absu(path), 'name': m['mt'], 'description': m['md'], 'inLanguage': lang, 'isPartOf': {'@id': SITE + '/#website'}, 'datePublished': m['pub'], 'dateModified': TODAY, 'primaryImageOfPage': {'@type': 'ImageObject', 'url': absu('/' + m['og'])}, 'publisher': {'@id': SITE + '/#org'}}
    ld = [ORG, WEB(lang), page, cr]
    if st:
        svc = st['svc']; top = [c for c in N.MAIN if svc in F.SITES[c]][:12]
        b = {'@type': 'RadioBroadcastService', '@id': absu(url(key, 'ar')) + '#station', 'name': sname(st['id'], lang), 'broadcastDisplayName': STN[st['id']]['name'], 'inLanguage': [{'عربية': 'ar', 'فرنسية': 'fr', 'دارجة': 'ary', 'أمازيغية': 'ber', 'حسانية': 'mey'}[l] for l in STN[st['id']]['lang']], 'areaServed': {'@type': 'Country', 'name': 'Morocco'}, 'broadcaster': {'@type': 'Organization', 'name': st['op']}, 'broadcastTimezone': 'Africa/Casablanca',
             'broadcastFrequency': [{'@type': 'BroadcastFrequencySpecification', 'name': N.city(c, lang), 'broadcastFrequencyValue': v, 'broadcastSignalModulation': 'FM'} for c in top for v in F.SITES[c][svc]]}
        if st['site']: b['sameAs'] = 'https://' + st['site']
        page['about'] = {'@id': b['@id']}; ld.append(b)
    else:
        ld.append({'@type': 'Article', 'headline': m['h1'], 'description': m['md'], 'inLanguage': lang, 'datePublished': m['pub'], 'dateModified': TODAY, 'image': [absu('/' + m['og'])], 'mainEntityOfPage': {'@id': absu(path) + '#page'}, 'author': {'@type': 'Organization', 'name': x['author'], 'url': absu(url('about', lang))}, 'publisher': {'@id': SITE + '/#org'}})
        if key == 'fm-frequencies':
            ld.append({'@type': 'Dataset', 'name': m['h1'], 'description': m['md'], 'inLanguage': lang, 'url': absu(path), 'creator': {'@id': SITE + '/#org'}, 'isBasedOn': [F.URL_PRIV, F.URL_PRIV23, F.URL_PUB], 'dateModified': TODAY, 'spatialCoverage': 'Morocco', 'isAccessibleForFree': True, 'license': absu(url('copyright', lang)), 'variableMeasured': 'FM frequency (MHz)', 'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': SITE + '/data/moroccan-fm-frequencies.csv'}, {'@type': 'DataDownload', 'encodingFormat': 'application/json', 'contentUrl': SITE + '/data/frequencies.json'}]})
    tl = '<ol>%s</ol>' % ''.join('<li><a href="#%s">%s</a></li>' % t for t in L)
    mins = max(2, round(words / 190)); full = absu(path)
    byl = '<div class="byline"><span>%s</span><span>%s <time datetime="%s">%s</time></span><span>%s</span></div>' % (x['by'], x['reviewed'], TODAY, fdate(TODAY, lang), '' if GUIDES.get(key, {}).get('tool') else x['mins'].replace('{n}', str(mins)))
    hero = '' if st or GUIDES.get(key, {}).get('tool') else '<figure class="hero-img"><img src="/%s" alt="" width="1200" height="630" decoding="async" fetchpriority="high"></figure>' % m['img']
    if st: rel = [k for k in [ {'الدار البيضاء': 'casablanca', 'طنجة': 'marrakech-tangier'}.get(STN[st['id']]['city'], 'regional'), 'car', {'radio-mars': 'sports', 'radio-quran': 'ramadan', 'medi-1-radio': 'medi1-channels', 'hit-radio-maroc': 'music', 'atlantic-radio': 'french-radio', 'chada-fm': 'chaabi', 'medina-fm': 'chaabi', 'mfm-radio-maroc': 'amazigh', 'cap-radio': 'abroad', 'uradio-maroc': 'music'}.get(key, 'news')]]
    else: rel = m['rel']
    srcs = '' if st or key not in SOURCES else '<section class="sources"><h2>%s</h2><ul>%s</ul></section>' % (x['sources'], ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (h, esc(t[N.LI[lang]])) for h, t in SOURCES[key]))
    share = '<div class="share"><a href="https://wa.me/?text=%s" target="_blank" rel="noopener">%s</a><a href="https://www.facebook.com/sharer/sharer.php?u=%s" target="_blank" rel="noopener">Facebook</a><button type="button" data-copy="%s">%s</button></div>' % (quote(m['h1'] + ' ' + full, safe=''), u['share_whatsapp'], quote(full, safe=''), full, u['copy_link'])
    note = '<p class="fixnote">%s <a href="%s">%s</a></p>' % (x['fixnote'], url('contact', lang), x['fixlink'])
    main = ('<main id="main">\n<div class="progress" id="progress" aria-hidden="true"></div>\n<div class="wrap art-layout">\n<article class="art-main">\n%s\n<h1>%s</h1>\n%s%s\n%s<div class="prose">%s</div>\n%s%s%s\n<section class="related" aria-labelledby="rel-h"><h2 id="rel-h">%s</h2><div class="agrid">%s</div></section>\n</article>\n<aside class="art-side" aria-label="%s"><nav class="toc side-toc" aria-label="%s"><b>%s</b>%s</nav></aside>\n</div>\n</main>\n') % (
        ch, esc(m['h1']), byl, hero, '<nav class="toc toc-inline" aria-label="%s"><b>%s</b>%s</nav>\n' % (u['toc'], u['toc'], tl) if len(L) > 3 and not st and not GUIDES.get(key, {}).get('tool') else '', body, srcs, note, share, u['related'], ''.join(card(k, lang) for k in rel), u['toc'], u['toc'], u['toc'], tl)
    ids = used(main)
    wr(path.lstrip('/') + '.html', head(key, lang, m['mt'] if '|' in m['mt'] or len(m['mt']) > 45 else m['mt'] + ' | ' + u['brand_plain'], m['md'], m['og'], 'article', ld, m['pub'], TODAY) + header(key, lang, key if key == 'fm-frequencies' else ('stations' if st else 'articles')) + main + footer(lang) + tail(lang, ids))
def station_body(key, lang):
    u = UI[lang]; x = X[lang]; st = STATIONS[key]; t = st[lang]; s = STN[st['id']]; n = sname(st['id'], lang); svc = st['svc']; L = F.of(svc); cnt = F.count(svc)
    logo = '<img src="%s" alt="" width="78" height="78" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">' % esc(s['logo']) if s['logo'] else ''
    act = '<button class="btn btn-red" type="button" data-play="%d">%s</button>' % (st['id'], u['listen_now']) if s['status'] == 'live' else '<a class="btn btn-red" href="#freq">%s</a>' % x['find_freq']
    main4 = ('، ' if lang == 'ar' else ' · ').join('%s <b dir="ltr">%s</b>' % (esc(N.city(c, lang)), vals(c, svc, lang)) for c in [c for c in N.MAIN if c in L][:4])
    hero = '<div class="stn-hero"><div class="stn-logo"><span>%s</span>%s</div><div class="stn-top"><p class="stn-f">%s</p><p class="stn-m">%s · %s</p></div>%s</div>' % (esc(s['init']), logo, main4, esc(t['h1'] and st['fmt'][lang]), esc(('، ' if lang == 'ar' else ', ').join(LW[l][lang] for l in s['lang'])), act)
    p, nf, d = F.STATS.get(svc, (None, None, None)); d = st.get('start') or d
    if svc == 'coran': p = F.STATS['nationale'][0]
    rows = [(x['f_op'], esc(st['op'])), (x['f_hq'], esc(cityname(st['hq'], lang))), (x['f_start'], fdate(d, lang)), (x['f_fmt'], esc(st['fmt'][lang])), (x['f_cov'], esc(st['cov'][lang])),
            (x['f_pop'], x['f_popv'].replace('{p}', ('%.1f' % (p / 1e6)).replace('.', ',') if lang == 'fr' else '%.1f' % (p / 1e6))), (x['f_n'], x['f_nv'].replace('{n}', str(cnt)).replace('{s}', str(len(L)))), (x['f_h'], x['f_hv'].replace('{h}', st['hours']) if st['hours'] else None)]
    if st['site']: rows.append((x['f_site'], '<a href="https://%s" target="_blank" rel="noopener" dir="ltr">%s</a>' % (st['site'], st['site'])))
    facts = '<h2>%s</h2><div class="tw"><table class="freq facts"><tbody>%s</tbody></table></div>' % (x['h_facts'], ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % r for r in rows if r[1]))
    order = [c for c in N.MAIN if c in L] + sorted((c for c in L if c not in N.MAIN), key=F.slug)
    li = lambda cs: ''.join('<li><span>%s</span><b dir="ltr">%s</b></li>' % (esc(N.city(c, lang)), vals(c, svc, lang)) for c in cs)
    miss = [c for c in N.MAIN[:20] if c not in L]
    fr = '<h2 id="freq">%s</h2><p>%s</p><ul class="fgrid">%s</ul>' % (x['h_freq'].replace('{n}', n), x['p_freq'].replace('{c}', str(cnt)).replace('{s}', str(len(L))), li(order[:24]))
    if len(order) > 24: fr += '<details class="fq-more"><summary>%s</summary><ul class="fgrid">%s</ul></details>' % (x['more_freq'].replace('{n}', str(len(order) - 24)), li(order[24:]))
    if miss and len(miss) < 14: fr += '<p>%s</p>' % x['miss'].replace('{c}', ('، ' if lang == 'ar' else ', ').join(N.city(c, lang) for c in miss))
    if s['status'] == 'live':
        bits = []
        if st.get('kbps'): bits.append(x['bit'].replace('{k}', str(st['kbps'])).replace('{m}', ('%.0f' % (st['kbps'] * .45))))
        bits.append(x['chk'].replace('{d}', fdate(s['checked'], lang)) if s['checked'] else x['nochk'])
        bits.append(x['trouble'].replace('{u}', url('fix', lang)))
        fr += '<h2>%s</h2><p>%s</p>' % (x['h_online'], ' '.join(bits))
    src = [('HACA – ' + STN[st['id']]['name'], st['haca']), (x['s_freq'], F.URL_PRIV23 if svc == 'medi1' else F.URL_PUB if svc in F.PUB else F.URL_PRIV), (x['s_stat'], F.URL_STATS)] + [st[k] for k in ('src', 'src2') if k in st]
    sr = '<h2>%s</h2><ul>%s</ul>' % (x['sources'], ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (h, esc(a)) for a, h in src))
    return hero + '<p class="lead">%s</p>' % expand(t['intro'], lang) + expand(t['body'], lang) + fr + facts + '<h2>%s</h2>' % u['st_h_sim'] + stlist(st['sim'], lang) + sr
def page_legal(key, lang):
    u = UI[lang]; m = LEGAL[key][lang]; path = url(key, lang); body = expand(rd(os.path.join(HERE, 'content', 'legal', '%s.%s.inc' % (key, lang))), lang)
    cr, ch = crumbs([(u['home'], url('home', lang)), (m['h1'], path)], lang)
    typ = {'about': 'AboutPage', 'contact': 'ContactPage'}.get(key, 'WebPage')
    ld = [ORG, WEB(lang), {'@type': typ, '@id': absu(path) + '#page', 'url': absu(path), 'name': m['mt'], 'description': m['desc'], 'inLanguage': lang, 'isPartOf': {'@id': SITE + '/#website'}, 'publisher': {'@id': SITE + '/#org'}}, cr]
    main = '<main id="main">\n<div class="wrap page">\n%s\n<h1>%s</h1>\n<div class="prose">%s</div>\n</div>\n</main>\n' % (ch, esc(m['h1']), body)
    wr(path.lstrip('/') + '.html', head(key, lang, m['mt'], m['desc'], 'og-home.jpg', 'website', ld) + header(key, lang, key) + main + footer(lang) + tail(lang))
HUB = [('hub1', ['fm-frequencies', 'car', 'casablanca', 'marrakech-tangier', 'regional']), ('hub2', ['listen-online', 'fix', 'abroad', 'smart-speaker', 'ramadan']), ('hub3', ['best', 'news', 'sports', 'french-radio']), ('hub4', ['history', 'music', 'medi1-channels', 'chaabi', 'amazigh'])]
assert sorted(sum((k for _, k in HUB), [])) == sorted(list(GUIDES) + list(ARTICLES))
def page_hub(lang):
    u = UI[lang]; x = X[lang]; path = url('articles', lang)
    cr, ch = crumbs([(u['home'], url('home', lang)), (u['articles'], path)], lang)
    secs = ''.join('<section class="sec" aria-labelledby="g%d"><h2 class="sec-title" id="g%d">%s</h2><div class="agrid">%s</div></section>' % (i, i, x[h], ''.join(card(k, lang) for k in ks)) for i, (h, ks) in enumerate(HUB))
    secs += '<section class="sec" aria-labelledby="g9"><h2 class="sec-title" id="g9">%s</h2><p class="intro">%s</p><div class="topics">%s</div></section>' % (u['pages_title'], x['pages_intro'], ''.join('<a class="topic" href="%s"><span>%s</span></a>' % (url(k, lang), esc(sname(v['id'], lang))) for k, v in STATIONS.items()))
    keys = [k for _, ks in HUB for k in ks]
    ld = [ORG, WEB(lang), {'@type': 'CollectionPage', '@id': absu(path) + '#page', 'url': absu(path), 'name': x['hub_t'], 'description': x['hub_d'], 'inLanguage': lang, 'isPartOf': {'@id': SITE + '/#website'}, 'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': absu(url(k, lang)), 'name': meta(k, lang)['h1']} for i, k in enumerate(keys)]}}, cr]
    main = '<main id="main">\n<div class="wrap page-wide">\n%s\n<h1>%s</h1>\n<p class="intro">%s</p>\n%s\n</div>\n</main>\n' % (ch, x['hub_h1'], x['hub_i'], secs)
    wr(path.lstrip('/') + '.html', head('articles', lang, x['hub_t'], x['hub_d'], 'og-home.jpg', 'website', ld) + header('articles', lang, 'articles') + main + footer(lang) + tail(lang))
BOOK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M19 21l-7-5-7 5V5a2 2 0 012-2h10a2 2 0 012 2z"/></svg>'
def stcard(i, lang):
    u = UI[lang]; s = STN[i]; n = sname(i, lang); cat = CAT[s['cat']][lang]; ct = cityname(s['city'], lang); lg = ' / '.join(LW[l][lang] for l in s['lang'])
    q = ' '.join(dict.fromkeys([s['name'], n, s['cat'], cat, s['city'], ct] + s['lang'] + [LW[l][lang] for l in s['lang']])).lower()
    logo = '<img src="%s" alt="" width="62" height="62" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">' % esc(s['logo']) if s['logo'] else ''
    ttl = '<a href="%s">%s</a>' % (url(ST_KEY[i], lang), esc(n)) if i in ST_KEY else esc(n)
    act = '<button class="play" type="button" data-play="%d" aria-label="%s"><span class="disc"><svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></span><span class="play-label">%s</span></button>' % (i, esc(u['listen_to'].replace('{name}', n)), u['listen']) if s['status'] == 'live' else '<a class="play" href="%s"><span class="disc">FM</span>%s</a>' % (url(ST_KEY[i], lang) + '#freq' if i in ST_KEY else url('fm-frequencies', lang) + '?q=' + quote(N.svc(s['service'], lang)), X[lang]['fm_btn'])
    return ('<article class="station" data-id="%d" data-cat="%s" data-lang="%s" data-search="%s"><div class="tile-top"><div class="logo"><span>%s</span>%s</div><button class="fav" type="button" data-fav="%d" aria-pressed="false" aria-label="%s">%s</button></div><h3>%s</h3><p class="meta">%s • %s</p><div class="tile-foot">%s<span class="tag">%s</span></div></article>') % (
        i, s['cat'], ' / '.join(s['lang']), esc(q), esc(s['init']), logo, i, esc(u['fav_save'].replace('{name}', n)), BOOK, ttl, esc(ct), esc(lg), act, esc(cat))
def page_home(lang):
    u = UI[lang]; x = X[lang]; nf = sum(len(F.dial(s)) for s in F.SITES)
    chips = [('all', u['all'])] + [('cat:' + k, CAT[k][lang]) for k in ('أخبار', 'موسيقى', 'مجتمع', 'رياضة', 'دينية', 'جهوية', 'وطنية')] + [('lang:فرنسية', u['f_fr']), ('lang:أمازيغية', u['f_am']), ('fav', u['fav_chip'])]
    chip = ''.join('<button class="chip" type="button" data-filter="%s" aria-pressed="%s">%s</button>' % (f, 'true' if f == 'all' else 'false', l) for f, l in chips)
    tl = u['topic_labels']; topics = ''.join('<a class="topic" href="%s"><span>%s</span></a>' % (url(k, lang), tl[a]) for a, k in (('news', 'news'), ('sports', 'sports'), ('music', 'music'), ('ramadan', 'ramadan'), ('amazigh', 'amazigh'), ('abroad', 'abroad'), ('car', 'car'), ('fix', 'fix')))
    faq = ''.join('<details class="faq"><summary>%s</summary><p>%s</p></details>' % (q, expand(a, lang)) for q, a in x['faq'])
    finder = '<section class="wrap finder" aria-labelledby="fi-h"><div><h2 id="fi-h">%s</h2><p>%s</p></div><form action="%s" method="get" class="fi-form"><label class="vh" for="fiSel">%s</label><select id="fiSel" name="q">%s</select><button class="btn btn-red" type="submit">%s</button></form></section>\n' % (
        x['fi_h'], x['fi_p'].replace('{n}', num(nf, lang)).replace('{s}', str(len(F.SITES))), url('fm-frequencies', lang), x['city'], ''.join('<option>%s</option>' % esc(N.city(c, lang)) for c in N.MAIN), x['fi_b'])
    stats = '<div class="wrap"><ul class="stats">%s</ul></div>\n' % ''.join('<li><b>%s</b><span>%s</span></li>' % t for t in ((len(STN), x['s1']), (num(nf, lang), x['s2']), (len(F.SITES), x['s3']), ('0', x['s4'])))
    promo = '<div class="promo" id="promo" role="complementary" aria-label="%s"><span class="app-icon p-ico"><img src="/app-icon-96.png" alt="" width="40" height="40" decoding="async" loading="lazy"></span><div class="p-txt"><b>%s</b><small>%s</small></div><a class="p-btn" href="%s" target="_blank" rel="noopener">%s</a><button class="p-close" id="promoClose" type="button" aria-label="%s">✕</button></div>\n' % (esc(u['app_alt']), u['promo_b'], u['promo_s'], PLAY_URL, u['promo_btn'], x['close'])
    main = ('<main id="main">\n<section class="wrap hero" aria-labelledby="h1">\n<div class="hero-copy"><span class="kicker"><span class="dot"></span> %s</span>\n<h1 id="h1">%s</h1>\n<p>%s</p>\n<div class="hero-actions"><button class="btn btn-ivory" id="heroPlay" type="button">%s</button><a class="btn btn-ghost" href="#radios">%s</a></div></div>\n<div class="hero-art"><img src="/art-stations.svg" alt="" width="1200" height="630" fetchpriority="high" decoding="async"></div>\n</section>\n') % (u['h_kicker'], x['h1'], x['hp'], u['listen_now'], u['h_browse'])
    main += stats + finder
    main += ('<section id="radios" class="wrap sec" aria-labelledby="dir-h">\n<div class="head"><h2 class="sec-title" id="dir-h">%s <span class="count" id="countTxt">%d</span></h2>\n<label class="search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#6b6966" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg><input id="mainSearch" type="search" placeholder="%s" aria-label="%s"></label></div>\n<p class="intro">%s</p>\n<div class="filters" role="group" aria-label="%s">%s</div>\n<div class="grid" id="stationGrid">%s</div>\n<div class="empty" id="emptyBox" hidden>%s</div>\n</section>\n') % (
        u['dir_title'], len(STN), esc(u['search_ph']), esc(u['search_aria']), expand(x['dir_i'], lang), esc(u['filters_aria']), chip, ''.join(stcard(i, lang) for i in ORDER), u['empty'].replace('{contact}', url('contact', lang)))
    main += '<section class="wrap sec" aria-labelledby="topics-h">\n<h2 class="sec-title" id="topics-h">%s</h2>\n<div class="topics">%s</div>\n</section>\n' % (u['topics_title'], topics)
    main += '<section class="wrap sec" aria-labelledby="art-h">\n<div class="head"><h2 class="sec-title" id="art-h">%s</h2><a class="all" href="%s">%s</a></div>\n<div class="agrid">%s</div>\n</section>\n' % (x['guides_t'], url('articles', lang), x['all_g'], ''.join(card(k, lang) for k in ('fm-frequencies', 'car', 'abroad', 'listen-online', 'history', 'regional')))
    main += '<div class="wrap"><div class="app-card"><span class="app-icon"><img src="/icon-192.png" alt="%s" width="64" height="64" decoding="async" loading="lazy"></span><div><b>%s</b><small>%s</small></div><a class="btn" href="%s" target="_blank" rel="noopener">%s</a></div></div>\n' % (esc(u['app_alt']), u['app_b'], u['app_s'], PLAY_URL, u['app_btn'])
    main += '<section class="wrap box" aria-labelledby="about-h">\n<h2 id="about-h">%s</h2>\n%s\n<h3>%s</h3>\n%s\n</section>\n</main>\n' % (u['about_h'], expand(x['about'], lang), u['faq_h'], faq)
    ld = [ORG, WEB(lang), {'@type': 'WebPage', '@id': absu(url('home', lang)) + '#page', 'url': absu(url('home', lang)), 'name': x['ht'], 'description': x['hd'], 'inLanguage': lang, 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#org'}, 'dateModified': TODAY}]
    wr(url('home', lang).lstrip('/') + 'index.html', head('home', lang, x['ht'], x['hd'], 'og-home.jpg', 'website', ld) + header('home', lang, 'home') + main + footer(lang) + promo + tail(lang, LIVE))
def page_404():
    b = ''.join('<div lang="%s" dir="%s"><h2>%s</h2><p>%s</p><p><a class="btn btn-red" href="%s">%s</a> <a class="btn btn-line" href="%s">%s</a></p></div>' % (l, DIR[l], X[l]['nf_h'], X[l]['nf_p'], url('home', l), UI[l]['home'], url('articles', l), UI[l]['articles']) for l in LANGS)
    h = '<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>404 | راديو المغرب – Radio Maroc</title>\n<meta name="description" content="الصفحة غير موجودة. Page introuvable. Page not found.">\n<meta name="robots" content="noindex,follow">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<link rel="stylesheet" href="/style.css?v=%s">\n</head>\n' % ASSET['style.css']
    wr('404.html', h + header('', 'ar') + '<main id="main"><div class="wrap page nf"><h1>404</h1>%s</div></main>\n' % b + footer('ar') + tail('ar'))

def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for k in KEYS:
        alt = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l, absu(url(k, l))) for l in LANGS) + '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % absu(url(k, 'ar'))
        for l in LANGS: out.append('<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>' % (absu(url(k, l)), SAME.get(k, TODAY), alt))
    wr('sitemap.xml', '\n'.join(out) + '\n</urlset>')
def feeds():
    for l in LANGS:
        it = ''.join('<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><description>%s</description><pubDate>%s</pubDate></item>\n' % (esc(meta(k, l)['h1']), absu(url(k, l)), absu(url(k, l)), esc(meta(k, l)['md']), {'2026-11-18': 'Wed, 18 Nov 2026', '2026-11-20': 'Fri, 20 Nov 2026'}[meta(k, l)['pub']] + ' 08:00:00 +0000') for _, ks in HUB for k in ks)
        wr(PREFIX[l].lstrip('/') + ('/' if PREFIX[l] else '') + 'feed.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>%s</title><link>%s</link><description>%s</description><language>%s</language><lastBuildDate>Sun, 27 Dec 2026 21:00:00 +0000</lastBuildDate><atom:link href="%s/feed.xml" rel="self" type="application/rss+xml"/>\n%s</channel></rss>' % (esc(UI[l]['brand_plain']), absu(url('home', l)), esc(X[l]['hub_d']), l, absu(PREFIX[l]), it))
from timeline import SOURCES
if __name__ == '__main__':
    F.export(ROOT)
    for l in LANGS:
        page_home(l); page_hub(l)
        for k in list(STATIONS) + list(GUIDES) + list(ARTICLES): page_article(k, l)
        for k in LEGAL: page_legal(k, l)
    page_404(); sitemap(); feeds()
    print('built', len(KEYS) * 3, 'pages;', len(STN), 'stations;', sum(len(F.dial(s)) for s in F.SITES), 'frequencies')
