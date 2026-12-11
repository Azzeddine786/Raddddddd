#!/usr/bin/env python3
"""Read-only SEO/QA gate for radiomaroc.live (static GitHub Pages site).
Usage: python3 tools/qa_check.py [site_root]   -> exit 1 when a blocking problem is found.
Never writes or modifies files."""
import re, sys, json
from pathlib import Path
from urllib.parse import urlparse, urljoin
from html.parser import HTMLParser

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
HOST = 'radiomaroc.live'
errors, warns = [], []

def u2f(u):
    p = urlparse(u).path
    p = p + 'index.html' if p.endswith('/') else (p + '.html' if not Path(p).suffix else p)
    return p.lstrip('/')

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.t=''; s.in_t=False; s.h1=0; s.meta={}; s.links=[]; s.canon=[]; s.alts=[]; s.ld=[]; s._ld=False; s.refresh=False; s.stack=[]
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'title': s.in_t = True
        if t == 'h1': s.h1 += 1
        if t == 'meta':
            k = a.get('name') or a.get('property') or a.get('http-equiv')
            if k: s.meta.setdefault(k.lower(), a.get('content', ''))
            if (a.get('http-equiv') or '').lower() == 'refresh': s.refresh = True
        if t == 'link':
            r = a.get('rel')
            if r == 'canonical': s.canon.append(a.get('href'))
            if r == 'alternate' and a.get('hreflang'): s.alts.append((a['hreflang'], a.get('href')))
        if t == 'a' and a.get('href'): s.links.append(a['href'])
        if t == 'script' and a.get('type') == 'application/ld+json': s._ld = True; s._b = ''
    def handle_endtag(s, t):
        if t == 'title': s.in_t = False
        if t == 'script' and s._ld: s.ld.append(s._b); s._ld = False
    def handle_data(s, d):
        if s.in_t: s.t += d
        if s._ld: s._b += d

pages = {}
for f in sorted(ROOT.rglob('*.html')):
    rel = f.relative_to(ROOT).as_posix()
    if rel.startswith(('tools/', '.github/', '.git/')): continue
    p = P(); p.feed(f.read_text(encoding='utf-8', errors='replace')); p.title = re.sub(r'\s+', ' ', p.t).strip(); pages[rel] = p

def indexable(rel, p):
    return not p.refresh and 'noindex' not in p.meta.get('robots', '')

sm_text = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
sm = [u2f(u) for u in re.findall(r'<loc>(.*?)</loc>', sm_text)]
for rel, p in pages.items():
    if p.refresh:                                   # redirect stub: canonical must point to a real, non-stub page
        tgt = u2f(p.canon[0]) if p.canon else None
        if not tgt or tgt not in pages or pages[tgt].refresh: errors.append(f'{rel}: stub target invalid')
        continue
    if not p.canon: errors.append(f'{rel}: no canonical'); continue
    c = p.canon[0]
    if urlparse(c).netloc != HOST: errors.append(f'{rel}: canonical host {c}')
    elif u2f(c) not in pages: errors.append(f'{rel}: canonical -> 404 {c}')
    elif u2f(c) != rel and indexable(rel, p): errors.append(f'{rel}: indexable page canonicalised elsewhere')
    if indexable(rel, p):
        if rel not in sm: errors.append(f'{rel}: indexable but missing from sitemap')
        if p.h1 != 1: errors.append(f'{rel}: {p.h1} H1 tags')
        if len(p.title) > 60: warns.append(f'{rel}: title {len(p.title)} chars')
        d = p.meta.get('description', '')
        if not d: errors.append(f'{rel}: no meta description')
        elif len(d) > 160: warns.append(f'{rel}: description {len(d)} chars')
        for l, h in p.alts:
            t = pages.get(u2f(h))
            if not t: errors.append(f'{rel}: hreflang {l} -> missing {h}')
            elif u2f(h) != rel and not any(u2f(hh) == rel for _, hh in t.alts): errors.append(f'{rel}: hreflang {l} not reciprocal')
        for j in p.ld:
            try: json.loads(j)
            except Exception as e: errors.append(f'{rel}: invalid JSON-LD ({e})')
    for l in p.links:
        if l.startswith(('mailto:', 'tel:', 'javascript:', '#')): continue
        u = urljoin(f'https://{HOST}/{rel}', l)
        if urlparse(u).netloc == HOST and not (ROOT / u2f(u)).exists(): errors.append(f'{rel}: broken link {l}')
for s in sm:
    if s not in pages or not indexable(s, pages[s]): errors.append(f'sitemap: {s} not an indexable page')
if len(sm) != len(set(sm)): errors.append('sitemap: duplicate URLs')
print(f'{len(pages)} pages, {len(sm)} sitemap URLs, {len(errors)} errors, {len(warns)} warnings')
for m in errors: print('ERROR', m)
for m in warns[:20]: print('WARN ', m)
sys.exit(1 if errors else 0)
