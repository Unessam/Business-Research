"""Demand-over-time analysis.

Inputs (data/raw/dfs, fetched through the DataForSEO MCP on 2026-12-02):
  trends_b01..b10.json  Google Trends Explore, United Kingdom, web search, 2021-12-01..2026-11-30, weekly,
                        every batch shares the reference term "oven cleaning".
  ads_gm_all.json       Google Ads Keyword Planner search volume, geo = Greater Manchester (County 9041112),
                        English, Google search only (no partners), monthly 2023-01..2026-10.
Outputs:
  data/trends_summary.csv, data/trends_monthly.csv, data/kw_gm.csv, data/kw_service_summary.csv, data/demand.json
"""
import csv, json, glob, pathlib, statistics as st
from collections import defaultdict
from services import S, BY_ID, keyword_rows

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'raw' / 'dfs'
ANCHOR = 'oven cleaning'
TERM_SERVICE = {  # Trends term -> service id
 'oven cleaning': 'oven', 'carpet cleaning': 'carpet', 'end of tenancy cleaning': 'eot', 'window cleaner': 'window', 'gutter cleaning': 'gutter',
 'domestic cleaner': 'domestic', 'handyman': 'handyman', 'gardener': 'garden', 'dog walker': 'dog',
 'office cleaning': 'office', 'deep cleaning': 'deep', 'upholstery cleaning': 'carpet', 'mould removal': 'mould',
 'flat pack assembly': 'flatpack', 'tv wall mounting': 'tv', 'blind fitter': 'blinds', 'regrouting': 'reseal',
 'epc certificate': 'epc', 'pat testing': 'pat', 'inventory clerk': 'inventory', 'airbnb cleaning': 'shortlet',
 'pressure washing': 'pressure', 'driveway cleaning': 'pressure', 'bin cleaning': 'bin', 'car valeting': 'valet',
 'photo booth hire': 'events', 'house clearance': 'clearance', 'rubbish removal': 'clearance', 'ironing service': 'ironing',
 'communal cleaning': 'communal', 'bath resealing': 'reseal', 'commercial cleaning': 'office', 'furniture assembly': 'flatpack',
 'oven cleaning near me': 'oven', 'carpet cleaning near me': 'carpet', 'end of tenancy cleaning near me': 'eot', 'handyman near me': 'handyman',
 'media wall': 'installs', 'wall panelling': 'installs', 'fitted wardrobes': 'installs', 'loft boarding': 'installs',
 'tv wall mounting near me': 'tv', 'flat pack assembly near me': 'flatpack', 'cleaners near me': 'domestic', 'gutter cleaning near me': 'gutter',
}
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def trends():
    rows, monthly = [], []
    for f in sorted(glob.glob(str(RAW / 'trends_b[0-9]*.json'))):
        t = json.load(open(f))['tasks'][0]
        res = t['result'][0]; item = res['items'][0]; kws = item['keywords']
        ai = kws.index(ANCHOR)
        data = item['data']
        anchor_mean = st.mean((d['values'][ai] or 0) for d in data)
        for i, kw in enumerate(kws):
            if kw == ANCHOR and t['data']['tag'] != 'b01':
                continue
            raw = [(d['date_from'], d['values'][i]) for d in data]
            vals = [(d, (v or 0)) for d, v in raw]
            nulls = sum(1 for _, v in raw if v is None or v == 0)
            rel = [(d, 100 * v / anchor_mean) for d, v in vals]   # 100 = average weekly interest in "oven cleaning"
            # month buckets (week assigned to month of its start date)
            bym = defaultdict(list)
            for d, v in rel:
                bym[d[:7]].append(v)
            mser = {m: st.mean(v) for m, v in bym.items()}
            # 12-month windows ending Nov 2026 (Dec..Nov)
            def window(end_year):
                ms = [f'{end_year-1}-12'] + [f'{end_year}-{m:02d}' for m in range(1, 12)]
                return st.mean(mser[m] for m in ms if m in mser)
            w = {y: window(y) for y in (2022, 2023, 2024, 2025, 2026)}
            overall = st.mean(v for _, v in rel)
            # seasonality: average of each calendar month relative to that window's mean, across 5 windows
            seas = []
            for mi in range(1, 13):
                r = []
                for y in (2022, 2023, 2024, 2025, 2026):
                    key = f'{y-1}-12' if mi == 12 else f'{y}-{mi:02d}'
                    if key in mser and w[y] > 0:
                        r.append(mser[key] / w[y])
                seas.append(st.mean(r) if r else 0)
            pk, tr = max(range(12), key=lambda k: seas[k]), min(range(12), key=lambda k: seas[k])
            # same-month consistency: in how many of the 5 years was the peak month in the top 3 months
            cons = 0
            for y in (2022, 2023, 2024, 2025, 2026):
                keys = [(f'{y-1}-12' if mi == 12 else f'{y}-{mi:02d}') for mi in range(1, 13)]
                ranked = sorted(range(12), key=lambda k: -mser.get(keys[k], 0))[:3]
                cons += pk in ranked
            wk = [v for _, v in rel]
            med = st.median(wk) or 0.01
            spike = max(wk) / med
            spike_week = max(rel, key=lambda x: x[1])[0]
            cagr = (w[2026] / w[2022]) ** 0.25 - 1 if w[2022] > 0 and w[2026] > 0 else None
            yoy = w[2026] / w[2025] - 1 if w[2025] > 0 else None
            sparse = nulls / len(raw)
            if sparse > 0.5: pattern = 'too sparse to read (index mostly 0)'
            elif spike > 4 and seas[pk] < 1.6: pattern = 'spike'
            elif seas[pk] / max(seas[tr], 0.01) >= 1.8 and cons >= 4: pattern = 'strongly seasonal'
            elif seas[pk] / max(seas[tr], 0.01) >= 1.35 and cons >= 3: pattern = 'seasonal'
            else: pattern = 'steady'
            if cagr is not None and sparse <= 0.5:
                pattern += ', growing' if cagr > 0.05 else (', declining' if cagr < -0.05 else ', flat')
            rows.append(dict(batch=t['data']['tag'], term=kw, service_id=TERM_SERVICE[kw], rel_to_anchor=round(overall, 1),
                             y2022=round(w[2022], 1), y2023=round(w[2023], 1), y2024=round(w[2024], 1), y2025=round(w[2025], 1), y2026=round(w[2026], 1),
                             yoy_latest=None if yoy is None else round(yoy, 3), cagr_4y=None if cagr is None else round(cagr, 3),
                             peak_month=MON[pk], peak_idx=round(seas[pk], 2), trough_month=MON[tr], trough_idx=round(seas[tr], 2),
                             peak_consistency=f'{cons}/5', max_week_over_median=round(spike, 1), max_week=spike_week,
                             share_zero_weeks=round(sparse, 2), pattern=pattern,
                             seasonality=';'.join(f'{x:.2f}' for x in seas), check_url=res['check_url']))
            for m, v in sorted(mser.items()):
                monthly.append((kw, m, round(v, 1)))
    return rows, monthly


def ads():
    meta = {r[1]: r for r in keyword_rows()}
    res = json.load(open(RAW / 'ads_gm_all.json'))['tasks'][0]['result']
    out = []
    for r in res:
        m = meta.get(r['keyword'])
        if not m: continue
        ms = {f"{x['year']}-{x['month']:02d}": x['search_volume'] or 0 for x in (r['monthly_searches'] or [])}
        last12 = [ms.get(k, 0) for k in [f'2025-{m_:02d}' for m_ in (11, 12)] + [f'2026-{m_:02d}' for m_ in range(1, 11)]]
        out.append(dict(service_id=m[0], keyword=r['keyword'], kw_type=m[2], geo_modifier=m[3], intent=m[4],
                        avg_monthly_12m=round(sum(last12) / 12) if ms else None, planner_avg=r['search_volume'],
                        competition=r['competition'], competition_index=r['competition_index'],
                        bid_low=r['low_top_of_page_bid'], bid_high=r['high_top_of_page_bid'], cpc=r['cpc'], monthly=ms))
    return out


def service_summary(kw):
    by = defaultdict(list)
    for k in kw: by[k['service_id']].append(k)
    rows = []
    months = sorted({m for k in kw for m in k['monthly']})
    for s in S:
        ks = [k for k in by[s['id']] if k['monthly']]
        # close-variant de-duplication: identical monthly series (>=30/month) inside one service counted once
        seen, uniq = set(), []
        for k in sorted(ks, key=lambda x: -(x['avg_monthly_12m'] or 0)):
            sig = tuple(k['monthly'].get(m, 0) for m in months)
            if (k['avg_monthly_12m'] or 0) >= 30 and sig in seen:
                k['dup'] = True; continue
            seen.add(sig); k['dup'] = False; uniq.append(k)
        def tot(types, m=None):
            sel = [k for k in uniq if k['kw_type'] in types]
            if m: return sum(k['monthly'].get(m, 0) for k in sel)
            return sum(k['avg_monthly_12m'] or 0 for k in sel)
        commercial = ('head', 'near_me', 'local', 'price', 'problem')
        booking = ('near_me', 'local', 'price')
        ser = {m: tot(commercial, m) for m in months}
        def per(y, lo=1, hi=10): return sum(ser.get(f'{y}-{m:02d}', 0) for m in range(lo, hi + 1))
        yoy = {y: per(y) for y in (2023, 2024, 2025, 2026)}        # Jan-Oct, same months each year
        # seasonality from 3 complete Nov-Oct years
        seas = []
        for mi in range(1, 13):
            r = []
            for y in (2024, 2025, 2026):
                yr = [f'{y-1}-11', f'{y-1}-12'] + [f'{y}-{m:02d}' for m in range(1, 11)]
                mean = sum(ser.get(k, 0) for k in yr) / 12
                key = f'{y-1}-{mi:02d}' if mi >= 11 else f'{y}-{mi:02d}'
                if mean: r.append(ser.get(key, 0) / mean)
            seas.append(sum(r) / len(r) if r else 0)
        pk, tr = max(range(12), key=lambda k: seas[k]), min(range(12), key=lambda k: seas[k])
        cp = [k for k in uniq if k['kw_type'] in booking and k['cpc']]
        wcpc = (sum(k['cpc'] * (k['avg_monthly_12m'] or 0) for k in cp) / max(1, sum(k['avg_monthly_12m'] or 0 for k in cp))) if cp else None
        hb = [k['bid_high'] for k in uniq if k['kw_type'] in commercial and k['bid_high']]
        rows.append(dict(service_id=s['id'], service=s['name'], group=s['group'], optin=s['optin'],
                         kw_with_data=len(ks), kw_unique=len(uniq),
                         gm_commercial_12m=tot(commercial), gm_booking_12m=tot(booking), gm_head_12m=tot(('head',)),
                         gm_near_me_12m=tot(('near_me',)), gm_local_12m=tot(('local',)), gm_price_12m=tot(('price',)),
                         gm_problem_12m=tot(('problem',)), gm_info_diy_12m=tot(('info',)), gm_jobs_12m=tot(('jobs',)),
                         jan_oct_2023=yoy[2023], jan_oct_2024=yoy[2024], jan_oct_2025=yoy[2025], jan_oct_2026=yoy[2026],
                         yoy_2026=round(yoy[2026] / yoy[2025] - 1, 3) if yoy[2025] else None,
                         cagr_3y=round((yoy[2026] / yoy[2023]) ** (1 / 3) - 1, 3) if yoy[2023] and yoy[2026] else None,
                         peak_month=MON[pk], peak_idx=round(seas[pk], 2), trough_month=MON[tr], trough_idx=round(seas[tr], 2),
                         seasonality=';'.join(f'{x:.2f}' for x in seas),
                         cpc_booking_weighted=round(wcpc, 2) if wcpc else None, top_bid_high_median=round(st.median(hb), 2) if hb else None,
                         top_keywords=' | '.join(f"{k['keyword']} ({k['avg_monthly_12m']})" for k in uniq[:6])))
    return rows


def main():
    tr, tm = trends()
    with open(ROOT / 'data' / 'trends_summary.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(tr[0])); w.writeheader(); w.writerows(tr)
    with open(ROOT / 'data' / 'trends_monthly.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['term', 'month', 'index_vs_oven_cleaning_mean_100']); w.writerows(tm)
    kw = ads()
    ss = service_summary(kw)
    months = sorted({m for k in kw for m in k['monthly']})
    with open(ROOT / 'data' / 'kw_gm.csv', 'w', newline='') as f:
        cols = ['service_id', 'keyword', 'kw_type', 'geo_modifier', 'intent', 'avg_monthly_12m', 'planner_avg', 'competition', 'competition_index', 'bid_low', 'bid_high', 'cpc', 'dup']
        w = csv.writer(f); w.writerow(cols + months)
        for k in kw: w.writerow([k.get(c, '') for c in cols] + [k['monthly'].get(m, '') for m in months])
    with open(ROOT / 'data' / 'kw_service_summary.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(ss[0])); w.writeheader(); w.writerows(ss)
    json.dump({'trends': tr, 'services': ss}, open(ROOT / 'data' / 'demand.json', 'w'), indent=1)
    print(f"{'term':34}{'rel':>6}{'y22':>6}{'y26':>6}{'yoy':>7}{'cagr':>7}  peak/trough        pattern")
    for r in tr:
        print(f"{r['term']:34}{r['rel_to_anchor']:6.0f}{r['y2022']:6.0f}{r['y2026']:6.0f}{(r['yoy_latest'] or 0)*100:6.0f}%{(r['cagr_4y'] or 0)*100:6.0f}%  {r['peak_month']} {r['peak_idx']:.2f}/{r['trough_month']} {r['trough_idx']:.2f} {r['peak_consistency']}  {r['pattern']}")
    print()
    print(f"{'service':44}{'comm':>7}{'book':>6}{'info':>6}{'jobs':>6}{'yoy26':>7}{'cagr':>6}  seas          cpc")
    for r in sorted(ss, key=lambda x: -x['gm_commercial_12m']):
        print(f"{r['service'][:43]:44}{r['gm_commercial_12m']:7}{r['gm_booking_12m']:6}{r['gm_info_diy_12m']:6}{r['gm_jobs_12m']:6}{(r['yoy_2026'] or 0)*100:6.0f}%{(r['cagr_3y'] or 0)*100:5.0f}%  {r['peak_month']} {r['peak_idx']:.2f}/{r['trough_month']} {r['trough_idx']:.2f}  {r['cpc_booking_weighted']}")

if __name__ == '__main__':
    main()
