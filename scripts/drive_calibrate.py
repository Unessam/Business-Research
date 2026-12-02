"""Compare Google Maps 'Depart at' typical ranges (data/drive_time_checks.csv, read in the browser on 2026-12-02)
with OSRM free-flow durations for the same destinations, and derive traffic uplift factors by time slot.
Writes data/drive_calibration.json and prints household reach under each slot."""
import csv, json, pathlib, statistics as st, time
import requests
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = (53.469759, -2.208511)
PC = {'Stockport SK1 3XE': 'SK1 3XE', 'Didsbury Library M20': 'M20 6DN', 'Chorlton Library M21': 'M21 9PN', 'Sale Town Hall M33': 'M33 7ZF',
      'Altrincham Interchange WA14': 'WA14 1BL', 'Cheadle Hulme station SK8': 'SK8 5AE', 'Prestwich tram stop M25': 'M25 1BP',
      'MediaCityUK M50': 'M50 2EQ', 'Bury Interchange BL9': 'BL9 0BL', 'Ashton-under-Lyne Interchange OL6': 'OL6 6DU',
      'Oldham Mumps OL1': 'OL4 1DE', 'Rochdale Town Hall OL16': 'OL16 1AE', 'Bolton Interchange BL1': 'BL1 1LF',
      'Wigan North Western WN1': 'WN1 1BJ', 'Eccles Interchange M30': 'M30 0BW', 'Urmston station M41': 'M41 5AW',
      'Hyde Bus Station SK14': 'SK14 2EL', 'Bramhall station SK7': 'SK7 2DU'}
rows = list(csv.DictReader(open(ROOT / 'data' / 'drive_time_checks.csv')))
r = requests.post('https://api.postcodes.io/postcodes', json={'postcodes': list(PC.values())}, timeout=60).json()
geo = {x['query']: (x['result']['latitude'], x['result']['longitude']) for x in r['result'] if x['result']}
missing = [p for p in PC.values() if p not in geo]
assert not missing, missing
dests = list(PC)
coords = f'{BASE[1]},{BASE[0]};' + ';'.join(f'{geo[PC[d]][1]},{geo[PC[d]][0]}' for d in dests)
t = requests.get(f'https://router.project-osrm.org/table/v1/driving/{coords}', params={'sources': 0, 'annotations': 'duration'}, timeout=60).json()
osrm = {d: v / 60 for d, v in zip(dests, t['durations'][0][1:])}
out = {'osrm_min': {d: round(v, 1) for d, v in osrm.items()}, 'slots': {}}
for slot in ('weekday_18', 'weekday_20', 'saturday_11'):
    sel = [x for x in rows if x['slot'] == slot]
    lo = [float(x['best_route_typical_min_low']) / osrm[x['destination']] for x in sel]
    hi = [float(x['best_route_typical_min_high']) / osrm[x['destination']] for x in sel]
    mid = [(float(x['best_route_typical_min_low']) + float(x['best_route_typical_min_high'])) / 2 / osrm[x['destination']] for x in sel]
    out['slots'][slot] = dict(n=len(sel), low_factor=round(st.median(lo), 2), mid_factor=round(st.median(mid), 2), high_factor=round(st.median(hi), 2))
    print(slot, out['slots'][slot])
    for x in sel:
        print(f"   {x['destination']:36} osrm {osrm[x['destination']]:5.1f}  google {x['best_route_typical_min_low']}-{x['best_route_typical_min_high']}")
lsoa = list(csv.DictReader(open(ROOT / 'data' / 'gm_lsoa_geo.csv')))
tot = sum(int(l['households']) for l in lsoa)
out['reach'] = {}
for slot, f in out['slots'].items():
    for k in ('mid_factor', 'high_factor'):
        lim = 40 / f[k]
        hh = sum(int(l['households']) for l in lsoa if float(l['osrm_min']) <= lim)
        out['reach'][f'{slot}:{k}'] = dict(osrm_limit_min=round(lim, 1), households=hh, share=round(hh / tot, 2))
        print(f'{slot} {k}: 40-minute limit = OSRM <= {lim:.1f} min -> {hh:,} households ({hh/tot:.0%})')
json.dump(out, open(ROOT / 'data' / 'drive_calibration.json', 'w'), indent=1)
