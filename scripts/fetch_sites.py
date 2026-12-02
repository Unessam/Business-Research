"""Fetch competitor websites found in the Google Maps samples and pull out price / hours / booking evidence.
Usage: fetch_sites.py <query_name> [n]   (query_name = stem of a file in data/raw/maps)
Saves page text to data/raw/web/<domain>.txt and prints compact snippets for manual coding into scripts/comparables.py."""
import csv, pathlib, re, sys, html
import requests
ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB = ROOT / 'data' / 'raw' / 'web'
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36', 'Accept-Language': 'en-GB,en;q=0.9'}
SKIP = ('facebook.com', 'instagram.com', 'checkatrade.com', 'yell.com', 'wixsite.com', 'godaddysites.com', 'business.site', 'linktr.ee', 'bark.com', 'google.com')
LINK_RE = re.compile(r'pric|cost|book|quote|rates|fees|faq|oven|carpet|tenancy|office|commercial|tv-|mount|flat|assembl|blind|seal|grout|inventor|epc|pat-|mould|service', re.I)


def text_of(h):
    h = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', h)
    h = re.sub(r'(?i)<br\s*/?>|</(p|div|li|h\d|tr|td|th|section|span|a)>', '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', h))
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t\xa0]+', ' ', t))


def fetch(url):
    try:
        r = requests.get(url, headers=UA, timeout=20, allow_redirects=True)
        return r.status_code, r.text if 'text' in r.headers.get('content-type', 'text') else ''
    except Exception as e:
        return 0, f'ERR {type(e).__name__}'


def grab(domain, start, extra_kw):
    out = WEB / f'{domain}.txt'
    if out.exists():
        return out.read_text()
    code, h = fetch(start)
    if code != 200:
        code, h = fetch('https://' + domain)
    pages = [(start, code, text_of(h) if code == 200 else h[:200])]
    if code == 200:
        links = []
        for m in re.finditer(r'(?is)<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', h):
            href, label = m.group(1), re.sub(r'<[^>]+>', ' ', m.group(2))
            if href.startswith('/'): href = 'https://' + domain + href
            if domain not in href or href.rstrip('/') == start.rstrip('/'): continue
            if re.search(r'\.(jpg|png|pdf|webp)$|tel:|mailto:|blog|privacy|terms|cookie', href, re.I): continue
            score = (3 if re.search(r'pric|cost|rates|fees', href + label, re.I) else 0) + (2 if re.search(extra_kw, href + label, re.I) else 0) + (1 if LINK_RE.search(href + label) else 0)
            if score and href not in [l[1] for l in links]: links.append((score, href))
        for _, href in sorted(links, key=lambda x: -x[0])[:4]:
            c, hh = fetch(href)
            pages.append((href, c, text_of(hh) if c == 200 else hh[:200]))
    body = '\n'.join(f'##### {u} [{c}]\n{t}' for u, c, t in pages)
    out.write_text(body)
    return body


def snippets(body, extra_kw, maxn=14):
    lines = [l.strip() for l in body.split('\n') if l.strip()]
    price, hours = [], []
    for i, l in enumerate(lines):
        if l.startswith('#####'): continue
        if '£' in l and re.search(r'£\s?\d', l):
            ctx = (lines[i - 1][-70:] + ' ¦ ' if i and '£' not in lines[i - 1] and len(l) < 60 else '') + l[:170]
            if ctx not in price: price.append(ctx)
        if re.search(r'evening|weekend|saturday|sunday|7 days|seven days|24/7|opening hours|mon\w*\s*[-–to]+\s*(fri|sat|sun)|same day|book online|online booking|minimum (charge|order|spend)|call.?out|no vat|\+ ?vat|inc\w* vat|lead time|next day|availability', l, re.I) and len(l) < 220:
            if l[:160] not in hours: hours.append(l[:160])
    return price[:maxn], hours[:8]


def main():
    q = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    kw = sys.argv[3] if len(sys.argv) > 3 else q.split('_')[0]
    rows = [r for r in csv.DictReader(open(ROOT / 'data' / 'maps_listings.csv')) if r['query'] == q and r['domain'] and not any(s in r['domain'] for s in SKIP)]
    done = set()
    for r in rows:
        if len(done) >= n: break
        if r['domain'] in done: continue
        done.add(r['domain'])
        body = grab(r['domain'], r['website'], kw)
        p, h = snippets(body, kw)
        print(f"\n=== {r['name']} | {r['rating']} ({r['reviews']}) | maps: {r['hours_today']} | {r['domain']} | pages {body.count('#####')} chars {len(body)}")
        for s in p: print('  £', s)
        for s in h: print('  h', s)

if __name__ == '__main__':
    main()
