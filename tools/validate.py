#!/usr/bin/env python3
"""Quality gate for radiomaroc.live. Reads files only, never writes.
  python3 tools/validate.py              check the files in this repository
  python3 tools/validate.py --live       also request every sitemap URL, robots.txt and ads.txt on the live domain
Exit code 1 when an error is found."""
import re, sys, json, collections, urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, urljoin, unquote
ROOT = Path(__file__).resolve().parent.parent; HOST = 'radiomaroc.live'; BASE = 'https://' + HOST
E, W = [], []
err = lambda f, m: E.append(f'{f}: {m}'); warn = lambda f, m: W.append(f'{f}: {m}')
VOID = set('area base br col embed hr img input link meta source track wbr path circle'.split())
class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.title = ''; s.h = []; s.meta = {}; s.links = []; s.src = []; s.imgs = []; s.canon = []; s.alt = []; s.ld = []; s.ids = []; s.lang = s.dir = None; s.refresh = None; s.btn = []; s.play = []; s.stn = ''; s._cap = None; s._buf = ''; s.stack = []; s.bad = []; s.text = []; s.labels = set(); s.inputs = []
    def handle_starttag(s, t, a):
        a = dict(a)
        if t not in VOID: s.stack.append(t)
        if t == 'html': s.lang, s.dir = a.get('lang'), a.get('dir')
        if a.get('id'): s.ids.append(a['id'])
        if t == 'meta':
            k = a.get('name') or a.get('property') or a.get('http-equiv')
            if k: s.meta.setdefault(k.lower(), a.get('content', ''))
            if (a.get('http-equiv') or '').lower() == 'refresh': s.refresh = a.get('content', '')
        if t == 'link':
            r = a.get('rel', '')
            if r == 'canonical': s.canon.append(a.get('href'))
            elif r == 'alternate' and a.get('hreflang'): s.alt.append((a['hreflang'], a.get('href')))
            elif a.get('href'): s.src.append(a['href'])
        if t == 'a': s.links.append(a.get('href'))
        if t in ('script', 'iframe', 'source') and a.get('src'): s.src.append(a['src'])
        if t == 'img': s.imgs.append(a)
        if t == 'button': s.btn.append([a, ''])
        if a.get('data-play'): s.play.append(int(a['data-play']))
        if t == 'label' and a.get('for'): s.labels.add(a['for'])
        if t in ('input', 'select', 'textarea'): s.inputs.append((a, 'label' in s.stack))
        if t in ('title', 'h1', 'h2', 'h3', 'h4'): s._cap = t; s._buf = ''
        if t == 'script': s._cap = 'ld' if a.get('type') == 'application/ld+json' else 'stn' if a.get('id') == 'stations-data' else 'js'; s._buf = ''
    def handle_endtag(s, t):
        if t in VOID: return
        if s.stack and s.stack[-1] == t: s.stack.pop()
        else: s.bad.append(t); 
        if s._cap == t or (t == 'script' and s._cap in ('ld', 'stn', 'js')):
            b = s._buf.strip()
            if s._cap == 'title': s.title = s.title or b
            elif s._cap == 'ld': s.ld.append(b)
            elif s._cap == 'stn': s.stn = b
            elif s._cap != 'js': s.h.append((int(t[1]), b))
            s._cap = None
    def handle_data(s, d):
        if s._cap: s._buf += d
        if s.btn and s.stack and 'button' in s.stack: s.btn[-1][1] += d
        if s._cap not in ('js', 'ld', 'stn'): s.text.append(d)
def u2f(u):
    p = unquote(urlparse(u).path)
    return (p + 'index.html' if p.endswith('/') else p if Path(p).suffix else p + '.html').lstrip('/')
def f2u(f): return BASE + '/' + (f[:-10] if f.endswith('index.html') else f[:-5])
pages = {}
for f in sorted(ROOT.rglob('*.html')):
    r = f.relative_to(ROOT).as_posix()
    if r.startswith(('tools/', '.git')): continue
    p = P(); p.feed(f.read_text(encoding='utf-8')); pages[r] = p
stubs = {r for r, p in pages.items() if p.refresh is not None}
real = {r: p for r, p in pages.items() if r not in stubs and r != '404.html'}
sm = (ROOT / 'sitemap.xml').read_text(encoding='utf-8'); locs = re.findall(r'<loc>(.*?)</loc>', sm); smf = [u2f(u) for u in locs]
seen = {k: collections.defaultdict(list) for k in ('title', 'description', 'canonical', 'h1')}
BANNED = ('wpadmngr', 'wpush', 'a-ads.com', 'data-banner-id', 'serviceWorker.register')
STATIONS = {s['id']: s for s in json.loads((ROOT / 'data/stations.json').read_text(encoding='utf-8'))['stations']}
inlinks = collections.Counter()
def exists(u): return (ROOT / u2f(u)).is_file()
for r in stubs:
    p = pages[r]; t = re.search(r'url=(\S+)', p.refresh)
    if not t or not p.canon or t.group(1) != p.canon[0]: err(r, 'redirect target and canonical differ')
    elif u2f(p.canon[0]) not in real: err(r, 'redirect target missing')
for r, p in list(real.items()) + [('404.html', pages['404.html'])]:
    raw = (ROOT / r).read_text(encoding='utf-8'); is404 = r == '404.html'
    lang = r.split('/')[0] if r[:3] in ('fr/', 'en/') else 'ar'
    if p.lang != lang: err(r, f'lang="{p.lang}", expected {lang}')
    if p.dir != ('rtl' if lang == 'ar' else 'ltr'): err(r, 'wrong dir attribute')
    if p.bad or p.stack: err(r, f'unbalanced HTML {p.bad[:3]} {p.stack[:3]}')
    d = [i for i, c in collections.Counter(p.ids).items() if c > 1]
    if d: err(r, f'duplicate ids {d[:3]}')
    h1 = [t for l, t in p.h if l == 1]
    if len(h1) != 1 or not h1[0]: err(r, f'{len(h1)} H1')
    for (a, _), (b, t) in zip(p.h, p.h[1:]):
        if b - a > 1: warn(r, f'heading level jumps from h{a} to h{b}: {t[:40]}')
    for b in BANNED:
        if b in raw: err(r, f'forbidden third-party code: {b}')
    for i in p.imgs:
        if 'alt' not in i: err(r, f'image without alt: {i.get("src")}')
        if not (i.get('width') and i.get('height')): warn(r, f'image without dimensions: {i.get("src")}')
    for a, t in p.btn:
        if not (t.strip() or a.get('aria-label')): err(r, 'button without a name')
    for a, wrapped in p.inputs:
        if not (wrapped or a.get('aria-label') or a.get('id') in p.labels): err(r, f'form field without label: {a.get("id")}')
    for s in p.src + [i.get('src') for i in p.imgs]:
        if s and not s.startswith(('http', 'data:', '//')) and not (ROOT / s.split('?')[0].lstrip('/')).is_file(): err(r, f'missing file {s}')
        if s and s.startswith('http://'): err(r, f'insecure resource {s}')
    for h in p.links:
        if not h: err(r, 'link without address'); continue
        if h.startswith(('mailto:', 'tel:')): continue
        if h.startswith('http://'): warn(r, f'http link {h}')
        u = urljoin(f2u(r) if not is404 else BASE + '/404', h); q = urlparse(u)
        if q.netloc != HOST: continue
        if not exists(u): err(r, f'broken link {h}'); continue
        t = u2f(u); inlinks[t] += t != r
        if t in stubs: err(r, f'link goes through a redirect: {h}')
        if q.fragment and t in pages and unquote(q.fragment) not in pages[t].ids: err(r, f'missing anchor {h}')
    try: data = {x['id']: x for x in json.loads(p.stn)} if p.stn else {}
    except ValueError: err(r, 'invalid station data'); data = {}
    for i in set(p.play):
        if i not in data: err(r, f'play button {i} has no station data')
    for i, s in data.items():
        if not s['stream'].startswith('https://'): err(r, f'insecure stream for station {i}')
        if STATIONS[i]['stream'] != s['stream']: err(r, f'stream of station {i} differs from data/stations.json')
    if p.play and 'playerBar' not in p.ids: err(r, 'play buttons but no player')
    if is404:
        if 'noindex' not in p.meta.get('robots', ''): err(r, '404 page must be noindex')
        continue
    if 'noindex' in p.meta.get('robots', ''): err(r, 'unexpected noindex')
    url = f2u(r)
    if p.canon != [url]: err(r, f'canonical {p.canon} should be {url}')
    for k, v in (('title', p.title), ('description', p.meta.get('description', '')), ('canonical', (p.canon or [''])[0]), ('h1', h1[0] if h1 else '')):
        if not v: err(r, f'missing {k}')
        seen[k][v].append(r)
    if len(p.title) > 65: warn(r, f'title {len(p.title)} characters')
    if not 70 <= len(p.meta.get('description', '')) <= 165: warn(r, f'description {len(p.meta.get("description", ""))} characters')
    for k in ('og:title', 'og:description', 'og:image', 'og:url', 'og:locale', 'twitter:card', 'twitter:image', 'viewport'):
        if not p.meta.get(k): err(r, f'missing {k}')
    if not (ROOT / u2f(p.meta.get('og:image', ''))).is_file(): err(r, 'og:image file missing')
    al = dict(p.alt)
    if set(al) != {'ar', 'fr', 'en', 'x-default'} or len(p.alt) != 4: err(r, f'hreflang set {sorted(al)}')
    elif al[lang] != url: err(r, 'hreflang does not include the page itself')
    for l, h in p.alt:
        t = real.get(u2f(h))
        if not t: err(r, f'hreflang {l} -> missing page {h}')
        elif sorted(t.alt) != sorted(p.alt): err(r, f'hreflang {l} is not reciprocal')
    if not p.ld: err(r, 'no structured data')
    for j in p.ld:
        try: g = json.loads(j)['@graph']
        except (ValueError, KeyError, TypeError) as x: err(r, f'invalid JSON-LD: {x}'); continue
        idset = {n.get('@id') for n in g}
        for n in g:
            if '@type' not in n: err(r, 'JSON-LD node without @type')
            if n.get('@type') == 'Article' and not all(n.get(k) for k in ('headline', 'datePublished', 'dateModified', 'author', 'image', 'publisher')): err(r, 'incomplete Article')
            if n.get('@type') == 'BreadcrumbList':
                for it in n['itemListElement']:
                    if u2f(it['item']) not in real: err(r, f'breadcrumb to missing page {it["item"]}')
            if any(k in n for k in ('aggregateRating', 'review', 'offers')): err(r, 'rating, review or price markup')
        for ref in re.findall(r'\{"@id":"([^"]+)"\}', j):
            if ref not in idset: err(r, f'JSON-LD reference to undefined {ref}')
    if r not in smf: err(r, 'indexable page missing from sitemap')
for k, d in seen.items():
    for v, fs in d.items():
        if len(fs) > 1 and v: err(fs[0], f'duplicate {k}: also {fs[1:]}')
for f in smf:
    if f not in real: err('sitemap.xml', f'{f} is not an indexable page')
if len(smf) != len(set(smf)): err('sitemap.xml', 'duplicate URLs')
if sm.count('<lastmod>') != len(locs): err('sitemap.xml', 'missing lastmod')
import xml.dom.minidom as X
for f in ('sitemap.xml', 'feed.xml', 'fr/feed.xml', 'en/feed.xml'):
    try: X.parse(str(ROOT / f))
    except Exception as x: err(f, f'invalid XML: {x}')
for r in real:
    if r not in ('index.html', 'fr/index.html', 'en/index.html') and inlinks[r] < 1: err(r, 'orphan page')
rb = (ROOT / 'robots.txt').read_text()
if 'Sitemap: ' + BASE + '/sitemap.xml' not in rb: err('robots.txt', 'sitemap not referenced')
if re.search(r'^Disallow:\s*/\s*$', rb, re.M): err('robots.txt', 'whole site blocked')
if 'pub-6369463662612526, DIRECT' not in (ROOT / 'ads.txt').read_text(): err('ads.txt', 'publisher line missing')
for f in ('app.js', 'consent.js', 'sw.js'):
    for b in BANNED:
        if b in (ROOT / f).read_text(encoding='utf-8'): err(f, f'forbidden third-party code: {b}')
json.loads((ROOT / 'manifest.webmanifest').read_text(encoding='utf-8'))
# near-duplicate text inside one language (6-word shingles, main content only)
def main_text(r):
    s = (ROOT / r).read_text(encoding='utf-8'); s = s[s.find('<main'):s.find('</main>')]
    s = re.sub(r'<(aside|nav|script|svg|button)\b.*?</\1>|<section class="(related|sources)".*?</section>', ' ', s, flags=re.S)
    return re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', s).lower())
sh = {}
for r in real:
    w = main_text(r); sh[r] = ({' '.join(w[i:i + 6]) for i in range(len(w) - 5)}, len(w))
top = []
for a in real:
    for b in real:
        if a < b and a[:3] == b[:3] or a < b and '/' not in a + b:
            n = min(len(sh[a][0]), len(sh[b][0])) or 1; top.append((len(sh[a][0] & sh[b][0]) / n, a, b))
top.sort(reverse=True)
for v, a, b in top:
    if v > .45: warn(a, f'{v:.0%} of its text is shared with {b}')
if '--live' in sys.argv:
    for u in locs + [BASE + '/robots.txt', BASE + '/sitemap.xml', BASE + '/ads.txt']:
        try: c = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'radiomaroc-validate'}), timeout=20).status
        except Exception as x: c = x
        if c != 200: err('live', f'{u} -> {c}')
if '--stats' in sys.argv:
    for r in sorted(real): print(f'{r:52s} words {sh[r][1]:5d}')
    print('most similar:', [(f'{v:.0%}', a, b) for v, a, b in top[:4]])
print(f'{len(real)} pages, {len(stubs)} redirects, {len(locs)} sitemap URLs: {len(E)} errors, {len(W)} warnings; highest text overlap {top[0][0]:.0%} ({top[0][1]} / {top[0][2]})')
for m in E[:60]: print('ERROR', m)
for m in W[:60]: print('WARN ', m)
sys.exit(1 if E else 0)
