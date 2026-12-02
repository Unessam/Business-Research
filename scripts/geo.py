"""Geography: Census 2021 households/tenure per LSOA + free-flow drive time from M12 5QQ (OSRM).

Inputs : data/raw/gm_lsoa.csv (Census 2021 TS001 usual residents + ONS LSOA 2021 population-weighted centroids, built in the
         sibling Food-Trailer repo), data/raw/ts054.zip (tenure), data/raw/ts044.zip (accommodation type) from Nomis bulk downloads.
Outputs: data/gm_lsoa_geo.csv, data/geo_summary.json
OSRM public demo server = free-flow car profile (no live traffic); traffic uplift is calibrated separately in data/drive_time_checks.csv.
"""
import csv, io, json, pathlib, zipfile, time
import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'raw'
BASE = (53.469759, -2.208511)  # M12 5QQ (postcodes.io)
CACHE = RAW / 'osrm_cache.json'


def census(zipname, member):
    z = zipfile.ZipFile(RAW / zipname)
    rd = csv.reader(io.TextIOWrapper(z.open(member), encoding='utf-8-sig'))
    head = next(rd)
    return head, {r[2]: r for r in rd}


def main():
    lsoa = list(csv.DictReader(open(RAW / 'gm_lsoa.csv')))
    h54, t54 = census('ts054.zip', 'census2021-ts054-lsoa.csv')
    h44, t44 = census('ts044.zip', 'census2021-ts044-lsoa.csv')
    cache = json.load(open(CACHE)) if CACHE.exists() else {}
    todo = [l for l in lsoa if l['lsoa'] not in cache]
    S = requests.Session()
    for i in range(0, len(todo), 100):
        ch = todo[i:i + 100]
        coords = f'{BASE[1]},{BASE[0]};' + ';'.join(f"{float(l['lon']):.5f},{float(l['lat']):.5f}" for l in ch)
        r = S.get(f'https://router.project-osrm.org/table/v1/driving/{coords}', params={'sources': 0, 'annotations': 'duration,distance'}, timeout=120).json()
        assert r['code'] == 'Ok', r
        for l, d, m in zip(ch, r['durations'][0][1:], r['distances'][0][1:]):
            cache[l['lsoa']] = [round(d / 60, 1), round(m / 1609.34, 1)]
        json.dump(cache, open(CACHE, 'w'))
        time.sleep(1)
    rows = []
    for l in lsoa:
        a, b = t54[l['lsoa']], t44[l['lsoa']]
        hh = int(a[3]); own = int(a[4]) + int(a[7]); soc = int(a[9]); prs = int(a[12]) + int(a[15])
        houses = int(b[4]) + int(b[5]) + int(b[6]); flats = int(b[3]) - houses
        mins, miles = cache[l['lsoa']]
        rows.append(dict(lsoa=l['lsoa'], name=l['name'], district=l['district'], lon=l['lon'], lat=l['lat'], pop=int(l['pop']),
                         households=hh, owner=own, social=soc, private_rented=prs, houses=houses, flats=flats,
                         osrm_min=mins, miles=miles))
    with open(ROOT / 'data' / 'gm_lsoa_geo.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    def agg(sel):
        k = ['pop', 'households', 'owner', 'social', 'private_rented', 'houses', 'flats']
        return {x: sum(r[x] for r in sel) for x in k}
    out = {'gm': agg(rows), 'district': {}, 'bands_freeflow': {}}
    for d in sorted({r['district'] for r in rows}):
        sel = [r for r in rows if r['district'] == d]
        a = agg(sel); a['median_osrm_min'] = sorted(r['osrm_min'] for r in sel)[len(sel) // 2]
        a['share_hh_within_25_freeflow'] = round(sum(r['households'] for r in sel if r['osrm_min'] <= 25) / a['households'], 2)
        out['district'][d] = a
    for b in (10, 15, 20, 25, 30, 35, 40, 50):
        out['bands_freeflow'][b] = agg([r for r in rows if r['osrm_min'] <= b])
    json.dump(out, open(ROOT / 'data' / 'geo_summary.json', 'w'), indent=1)
    g = out['gm']
    print('GM', g)
    for d, a in out['district'].items():
        print(f"{d:12} hh {a['households']:7} own {a['owner']/a['households']:.0%} prs {a['private_rented']/a['households']:.0%} soc {a['social']/a['households']:.0%} flats {a['flats']/a['households']:.0%} median {a['median_osrm_min']:5.1f} min  <=25min {a['share_hh_within_25_freeflow']:.0%}")
    for b, a in out['bands_freeflow'].items():
        print(f"<= {b} min free-flow: hh {a['households']:8} ({a['households']/g['households']:.0%}) owner {a['owner']:7} prs {a['private_rented']:7}")

if __name__ == '__main__':
    main()
