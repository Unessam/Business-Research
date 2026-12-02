"""Parse Google Maps list dumps in data/raw/maps/*.txt (captured in the browser, see save_server.py) -> data/maps_listings.csv
Each line: '<stars aria> ## <website> ## <name> | <rating(reviews)> | <category · address> | <hours today · phone> ...'
'hours_today' is the weekday closing time Google showed at capture time (Wednesday 2 Dec 2026, early afternoon)."""
import csv, glob, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = []
for f in sorted(glob.glob(str(ROOT / 'data' / 'raw' / 'maps' / '*.txt'))):
    q = pathlib.Path(f).stem
    lines = open(f).read().split('\n')
    saved = lines[0].replace('# saved ', '')
    seen = set()
    for ln in lines[3:]:
        if ' ## ' not in ln: continue
        f4 = ln.split(' ## ')
        if len(f4) == 4: f4 = f4[1:]          # first capture used a 4-field layout with an empty name
        star, site, txt = f4[0], f4[1], ' ## '.join(f4[2:])
        parts = [p.strip() for p in txt.split(' | ')]
        name = parts[0]
        if parts[:1] == ['Sponsored']: name = parts[1]
        sponsored = 'Sponsored' in parts
        m = re.search(r'([\d.]+) stars ([\d,]+) review', star)
        rating, reviews = (float(m.group(1)), int(m.group(2).replace(',', ''))) if m else (None, 0)
        rest = ' | '.join(parts[1:])
        hm = re.search(r'(Open 24 hours|Closes soon[^|·]*|Open · Closes [^|·]+|Closed · Opens [^|·]+|Temporarily closed|Permanently closed|Open now)', rest)
        hours = hm.group(1).replace('\u202f', ' ') if hm else ''
        cm = re.search(r'\|\s*([A-Za-z\-& ]+(?:service|Service|cleaners|Cleaners|Handyman|store|shop|contractor|company|agency|Electrician|consultant|supplier|[A-Za-z]+))\s*(?:·|\|)', ' | ' + rest)
        cat = cm.group(1).strip() if cm else ''
        ph = re.search(r'(0\d{2,4} ?\d{3,4} ?\d{3,4})', rest)
        key = (name.lower(), (ph.group(1) if ph else site))
        if key in seen: continue
        seen.add(key)
        dom = re.sub(r'^https?://(www\.)?', '', site).split('/')[0].split('?')[0]
        rows.append(dict(query=q, captured=saved, name=name, rating=rating, reviews=reviews, category=cat, hours_today=hours,
                         phone=ph.group(1) if ph else '', domain=dom, website=site.split('?')[0], sponsored=sponsored, online_booking='Book online' in rest))
with open(ROOT / 'data' / 'maps_listings.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def close_hour(h):
    if 'Open 24' in h: return 24
    m = re.search(r'Closes (\d{1,2})(?::(\d\d))? ?(am|pm)', h)
    if not m: return None
    hr = int(m.group(1)) % 12 + (12 if m.group(3) == 'pm' else 0)
    return hr + (int(m.group(2)) / 60 if m.group(2) else 0)

from collections import defaultdict
by = defaultdict(list)
for r in rows: by[r['query']].append(r)
print(f"{'query':22}{'n':>4}{'web':>5}{'>=50rev':>8}{'med rev':>8}  closes<=18  18-20  >=20  24h  unknown")
for q, rs in by.items():
    ch = [close_hour(r['hours_today']) for r in rs]
    rev = sorted(r['reviews'] for r in rs)
    print(f"{q:22}{len(rs):4}{sum(1 for r in rs if r['domain']):5}{sum(1 for r in rs if r['reviews']>=50):8}{rev[len(rev)//2]:8}  "
          f"{sum(1 for c in ch if c is not None and c<=18):9}{sum(1 for c in ch if c is not None and 18<c<20):7}{sum(1 for c in ch if c is not None and 20<=c<24):6}{sum(1 for c in ch if c==24):5}{sum(1 for c in ch if c is None):9}")
