"""UK Business Counts 2026 (Nomis NM_141_1, IDBR local units) for the ten Greater Manchester districts.
Outputs data/gm_business_units.csv: district x industry x employment size band.
Used for (a) eligible buyers of evening office/commercial cleaning, (b) letting/estate agents as a B2B channel,
(c) supply-side counts of registered cleaning businesses. Counts are rounded by ONS to the nearest 5."""
import csv, io, json, pathlib, requests
ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = '1778385124...1778385133'
S = requests.Session()
ind = S.get('https://www.nomisweb.co.uk/api/v01/dataset/NM_141_1/industry.def.sdmx.json', timeout=120).json()
codes = {c['description']['value']: c['value'] for c in ind['structure']['codelists']['codelist'][0]['code']}
want = [k for k in codes if k == 'Total' or (len(k.split(' : ')[0]) == 2 and k.split(' : ')[0].isdigit())
        or k.split(' : ')[0] in ('81210', '81221', '81222', '81229', '81299', '68310', '68320', '68209', '86230', '86210', '88910', '96020', '93130', '69201', '69102', '71111', '55100')]
print(len(want), 'industry codes')
url = 'https://www.nomisweb.co.uk/api/v01/dataset/NM_141_1.data.csv'
p = dict(geography=GEO, date='latest', industry=','.join(str(codes[k]) for k in want), employment_sizeband='0,1,2,3,4,30,40', legal_status='0', measures='20100',
         select='geography_name,industry_name,employment_sizeband_name,obs_value,date_name')
r = S.get(url, params=p, timeout=300)
r.raise_for_status()
rows = list(csv.DictReader(io.StringIO(r.text)))
print(len(rows), 'rows; period', {x['DATE_NAME'] for x in rows})
(ROOT / 'data' / 'gm_business_units.csv').write_text(r.text)
def tot(ind_pref, bands, dist=None):
    return sum(int(x['OBS_VALUE']) for x in rows if x['INDUSTRY_NAME'].startswith(ind_pref) and x['EMPLOYMENT_SIZEBAND_NAME'] in bands and (dist is None or x['GEOGRAPHY_NAME'] in dist))
ALL = ('Total',)
print('GM local units total', tot('Total', ALL))
# office-type SIC divisions: J 58-63, K 64-66, L 68, M 69-75, N 77-82, P 85, Q 86-88, R 90-93, S 94-96
office = [f'{d} :' for d in list(range(58, 67)) + [68] + list(range(69, 76)) + list(range(77, 83)) + [85, 86, 87, 88] + list(range(90, 97))]
for b in (('0 to 4',), ('5 to 9',), ('10 to 19',), ('20 to 49',), ('Medium-sized (50 to 249)', 'Large (250+)')):
    print(b, 'all', tot('Total', b), 'office-type sections', sum(tot(o, b) for o in office))
near = ('Manchester', 'Salford', 'Stockport', 'Tameside', 'Trafford')
print('office-type 5-49 in near districts', sum(tot(o, ('5 to 9', '10 to 19', '20 to 49'), near) for o in office))
for k in ('81210', '81221', '81222', '81229', '81299', '68310', '68320', '86230', '88910', '96020'):
    print(k, [x for x in codes if x.startswith(k)][0][:60], 'GM', tot(k, ALL), 'near', tot(k, ALL, near))
