"""Monthly 36-month model (month 1 = January 2027) for each candidate in params.py, low/base/high.
Profit = company profit after operating costs and wages actually paid, before Corporation Tax (and before founder pay unless stated).
Outputs data/model_results.json and data/model_monthly.csv. Run: python scripts/model.py"""
import copy, csv, json, math, pathlib
from params import RULES as R, GM, COMMON, CANDIDATES, CASES

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEAS = {s['service_id']: [float(x) for x in s['seasonality'].split(';')] for s in json.load(open(ROOT / 'data' / 'demand.json'))['services']}


def pick(v, case):
    return v[case] if isinstance(v, dict) and set(v) == set(CASES) else v


def corp_tax(p, assoc=1):
    if p <= 0: return 0.0
    lo, up = R['ct_lower'] / assoc, R['ct_upper'] / assoc
    if p <= lo: return p * R['ct_small']
    if p >= up: return p * R['ct_main']
    return p * R['ct_main'] - (up - p) * R['ct_mr_fraction']


def takehome(dividend, salary=R['personal_allowance']):
    """Personal take-home from a salary at the personal allowance plus dividends (2026-27 rates, no other income)."""
    taxable = max(0, dividend - R['div_allowance'])
    basic = min(taxable, R['basic_band'] - min(R['div_allowance'], dividend))
    higher = taxable - basic
    return salary + dividend - basic * R['div_basic'] - higher * R['div_higher']


def founder_pay_from_profit(annual_profit_before_pay, founders=1, retain=0.0, assoc=1):
    """Company profit (before founder pay) -> take-home per founder paid salary at PA + equal dividends of (1-retain) of post-tax profit."""
    sal = R['personal_allowance'] * founders
    ni = R['er_ni_rate'] * (R['personal_allowance'] - R['er_ni_threshold']) * founders
    pre = annual_profit_before_pay - sal - ni
    post = pre - corp_tax(pre, assoc)
    div = max(0, post) * (1 - retain) / founders
    return dict(pre_tax_profit=pre, ct=corp_tax(pre, assoc), dividends_each=div, takehome_each=takehome(div), retained=max(0, post) * retain)


def run(cid, case='base', ov=None, exit_enabled=True):
    P = dict(COMMON); P.update({k: pick(v, case) for k, v in CANDIDATES[cid].items()}); P.update(ov or {})
    n, wpm = P['months'], P['weeks_per_month']
    season = SEAS[P['season_id']] if not P.get('contract_model') else [1.0] * 12
    reach = P.get('reach', GM['reach_blend'])
    market_month = P['market_jobs_year'] / 12 * reach
    job_h = P['onsite_h'] + P['travel_h'] + P['admin_h']
    tech_job_h = P['onsite_h'] + P['travel_h'] + (P['admin_h'] if P.get('tech_does_admin') else 0)
    capex0 = sum(P['capex'].values()); setup0 = sum(P['setup_expense'].values())
    tech_capex = sum(v for k, v in P['capex'].items() if k != 'used_van') if P['tech_vehicle'] else 0
    fixed = sum(P['fixed'].values())
    dep_items = [(v, P['dep_months'][k], 1) for k, v in P['capex'].items()]     # (cost, life, start month)
    out = {k: [] for k in ('jobs', 'revenue', 'profit', 'profit_after_fp', 'cash', 'staff', 'capacity', 'potential', 'marketing', 'staff_cost', 'vat_reg', 'founder_hours', 'dividends', 'ct_paid', 'new_customers', 'accounts')}
    cash = P['capital']; staff = []; accounts = 0.0; newcust = []; rev_hist = []; b2b_prev = 0.0
    ft = 0; exit_month = [None, None]; pending_exit = None; last_hire = -99; vat = False
    year_profit = year_dep = year_capex = 0.0; loss_cf = 0.0; ct_due = {}; ct_years = []
    ea_pool = {}
    events = []; tech_inc = []
    for t in range(1, n + 1):
        cal = (t - 1) % 12
        ty = (t + 8) // 12            # tax-year bucket: months 4-15 -> 1, 16-27 -> 2 ...
        wage = P['tech_wage'] * (1 + P['tech_wage_growth']) ** max(0, (t - 4) // 12)
        m = t - P['first_sale_month'] + 1
        # founders
        if pending_exit and t >= pending_exit:
            ft += 1; exit_month[ft - 1] = t; pending_exit = None; events.append((t, f'founder {ft} full-time'))
        fh = (2 - ft) * (P['founder_hours_week'] / 2) + ft * P['ft_founder_hours_week']
        active = [s for s in staff if s <= t]
        day_units = len(active) + ft
        f_deliv = max(0.0, fh * wpm * (1 - P['overhead_share']) - len(active) * P['supervise_hours_week'] * wpm)
        cap = f_deliv / job_h
        for s in active:
            cap += P['tech_hours_week'] * wpm * ((52 - R['holiday_weeks']) / 52) * (1 - P['tech_sick']) * P['tech_util'] / tech_job_h * (P['tech_ramp'] if s == t else 1)
        if m < 1: cap = 0
        # VAT status from trailing 12 months
        if not vat and sum(rev_hist[-12:]) > R['vat_threshold']:
            vat = True; events.append((t, 'VAT registration'))
        b2c = 1 - P['b2b_share']
        price = P['price'] * (P['b2b_share'] + b2c * (1 + P['vat_passthrough'] * R['vat_rate']) / (1 + R['vat_rate'])) if vat else P['price']
        dem_adj = 1 + P['price_elasticity'] * P['vat_passthrough'] * R['vat_rate'] * b2c if vat else 1
        cost_adj = 1 - P['vat_cost_share'] / 6 if vat else 1
        # demand potential
        if m >= 1:
            if accounts < P['b2b_max_accounts'] * (1 + day_units): accounts += P['b2b_new_accounts'] * (1 + 0.5 * day_units)
            org = P['organic_max'] * min(1, m / P['organic_ramp']) * (1 + P['organic_growth']) ** max(0, m - P['organic_ramp']) * (1.25 if day_units else 1)
            rep = P['repeat_annual'] / 12 * sum(newcust[:max(0, t - 7)])
            base_pot = (org * dem_adj + accounts * P['b2b_jobs_per_account'] + rep) * season[cal]
            up = 1 + P['daytime_uplift'] * day_units
            loc_cap = P['local_cap'] * min(1, m / 3) * up * season[cal] * dem_adj
            paid_cap = P['paid_cap'] * up * season[cal] * dem_adj
        else:
            base_pot = loc_cap = paid_cap = rep = 0
        share_lim = P['share_cap'] * market_month
        j_base = min(cap, base_pot, share_lim)
        free = max(0, min(cap, share_lim) - j_base)
        j_loc = min(free, loc_cap); free -= j_loc
        j_paid = min(free, paid_cap)
        jobs = j_base + j_loc + j_paid
        pot = base_pot + loc_cap + paid_cap
        rev = jobs * price
        var = jobs * (P['materials'] + P['fuel']) * cost_adj + rev * (P['card_pct'] + P['rework_pct'])
        mkt = (j_loc * P['cpa_local'] + j_paid * P['cpa_paid']) * cost_adj
        fx = (fixed + 20 * len(active)) * cost_adj
        # staff
        gross = wage * P['tech_hours_week'] * 52 / 12
        ni = max(0, R['er_ni_rate'] * (gross * 12 - R['er_ni_threshold']) / 12) * len(active)
        pool = ea_pool.setdefault(ty, R['employment_allowance']); use = min(pool, ni); ea_pool[ty] = pool - use; ni -= use
        pen = max(0, R['pension_er'] * (gross * 12 - R['pension_lower']) / 12)
        sc = len(active) * (gross + pen + P['tech_vehicle']) + ni
        dep = sum(c / life for c, life, st in dep_items if st <= t < st + life)
        one = setup0 if t == 1 else 0
        capex = capex0 if t == 1 else 0
        # hiring decision (starts next month)
        hire_cost = 0
        util = jobs / cap if cap else 0
        prev_util = out['jobs'][-1] / out['capacity'][-1] if out['capacity'] and out['capacity'][-1] else 0
        # hire only if a technician is expected to add >= GBP 500 a month after VAT, acquisition cost, vehicle and supervision
        t_jobs = P['tech_hours_week'] * wpm * ((52 - R['holiday_weeks']) / 52) * (1 - P['tech_sick']) * P['tech_util'] / tech_job_h
        will_vat = vat or (rev + t_jobs * P['price']) * 12 > R['vat_threshold']
        p_v = P['price'] * (P['b2b_share'] + b2c * (1 + P['vat_passthrough'] * R['vat_rate']) / (1 + R['vat_rate'])) if will_vat else P['price']
        cac_inc = (P['cpa_local'] + P['cpa_paid']) / 2 * (0.5 if P['b2b_share'] >= 0.5 else 1)
        gross_t = wage * P['tech_hours_week'] * 52 / 12
        inc = (t_jobs * (p_v * (1 - P['card_pct'] - P['rework_pct']) - P['materials'] - P['fuel'] - cac_inc) - gross_t - max(0, R['pension_er'] * (gross_t * 12 - R['pension_lower']) / 12)
               - P['tech_vehicle'] - tech_capex / 36 - 20 - P['supervise_hours_week'] * wpm / job_h * (P['price'] - P['materials'] - P['fuel'])
               - (0 if vat else rev * (1 - p_v / P['price'])))
        tech_inc.append(inc)
        if (t >= P['first_hire_month'] and len(staff) < P['max_staff'] and cash >= P['hire_cash_floor'] + tech_capex and inc >= 500
                and util >= P['hire_util_trigger'] and prev_util >= P['hire_util_trigger'] and t - last_hire >= 4 and pot > cap * 1.05):
            staff.append(t + 1); last_hire = t; hire_cost = P['recruit_cost'] + P['tech_kit']
            capex += tech_capex
            if tech_capex: dep_items.append((tech_capex, 36, t + 1))
            events.append((t + 1, f'hire #{len(staff)}'))
        profit = rev - var - mkt - fx - sc - dep - one - hire_cost
        fp = ft * (P['founder_salary'] / 12 + R['er_ni_rate'] * (P['founder_salary'] - R['er_ni_threshold']) / 12)
        profit_fp = profit - fp
        # dividends to full-time founders: half of post-tax trailing 3-month profit after salary
        div = 0.0
        if ft:
            tr = (sum(out['profit_after_fp'][-2:]) + profit_fp) / 3
            div = max(0.0, tr * (1 - R['ct_small']) * 0.5)
        # cash
        b2b_rev = rev * P['b2b_share']
        receipts = rev - b2b_rev + b2b_prev; b2b_prev = b2b_rev
        ctp = ct_due.pop(t, 0.0)
        cash += receipts - (var + mkt + fx + sc + one + hire_cost + fp) - capex - ctp - div
        year_profit += profit_fp; year_dep += dep; year_capex += capex
        if t % 12 == 0:
            taxable = year_profit + year_dep - year_capex - loss_cf
            if taxable < 0: loss_cf, tax = -taxable, 0.0
            else: loss_cf, tax = 0.0, corp_tax(taxable, P['associated_companies'])
            ct_due[t + 10] = tax; ct_years.append(round(tax))
            year_profit = year_dep = year_capex = 0.0
        newcust.append((j_base + j_loc + j_paid) * b2c * (1 - min(0.9, rep / max(jobs, 1e-9))) if jobs else 0)
        rev_hist.append(rev)
        for k, v in (('jobs', jobs), ('revenue', rev), ('profit', profit), ('profit_after_fp', profit_fp), ('cash', cash), ('staff', len(active)), ('capacity', cap),
                     ('potential', pot), ('marketing', mkt + P['fixed'].get('base_marketing', 0)), ('staff_cost', sc), ('vat_reg', vat), ('founder_hours', fh),
                     ('dividends', div), ('ct_paid', ctp), ('new_customers', newcust[-1]), ('accounts', accounts)):
            out[k].append(v)
        # exit milestones (trailing six months, profit before founder pay)
        if exit_enabled and not pending_exit and t >= 6:
            avg6 = sum(out['profit'][-6:]) / 6
            if ft == 0 and avg6 >= 4000: pending_exit = t + P['exit_notice_months']
            elif ft == 1 and avg6 >= 10000 and t > exit_month[0] + 5: pending_exit = t + P['exit_notice_months']
    pr = out['profit']
    def first6(th):
        for t in range(6, n + 1):
            if sum(pr[t - 6:t]) / 6 >= th: return t
        return None
    contrib = P['price'] * (1 - P['card_pct'] - P['rework_pct']) - P['materials'] - P['fuel']
    fixed_all = fixed + sum(c / life for c, life, st in dep_items[:len(P['capex'])])
    res = dict(cid=cid, case=case, name=P['name'], monthly=out, events=events, ct_years=ct_years,
               upfront=capex0 + setup0, peak_funding=round(P['capital'] - min(out['cash'])), min_cash=round(min(out['cash'])), min_cash_month=out['cash'].index(min(out['cash'])) + 1,
               payback_month=next((t + 1 for t in range(n) if out['cash'][t] >= P['capital'] and t > 0 and all(c >= P['capital'] for c in out['cash'][t:t + 3])), None),
               m6=round(pr[5]), m9=round(pr[8]), m12=round(pr[11]), trough_y2=round(min(pr[12:24])), trough_y2_month=12 + pr[12:24].index(min(pr[12:24])) + 1,
               first_3k=next((t + 1 for t in range(n) if pr[t] >= 3000), None),
               y1_avg=round(sum(pr[:12]) / 12), y2_avg=round(sum(pr[12:24]) / 12), y3_avg=round(sum(pr[24:36]) / 12),
               y2_avg_after_fp=round(sum(out['profit_after_fp'][12:24]) / 12), y3_avg_after_fp=round(sum(out['profit_after_fp'][24:36]) / 12),
               exit1=first6(4000), exit2=first6(10000), exit_months=exit_month, staff_end=out['staff'][-1], vat_month=next((t + 1 for t in range(n) if out['vat_reg'][t]), None),
               jobs_m12=round(out['jobs'][11], 1), jobs_y3=round(sum(out['jobs'][24:36]) / 12, 1), share_m12=out['jobs'][11] / market_month, share_y3=sum(out['jobs'][24:36]) / 12 / market_month,
               contribution_per_job=round(contrib, 2), fixed_monthly=round(fixed_all), job_hours=round(job_h, 2), market_month=round(market_month),
               breakeven_jobs=math.ceil(fixed_all / contrib), jobs_for={str(k): math.ceil((fixed_all + k) / contrib) for k in (3000, 4000, 7000, 10000)},
               founder_capacity_jobs=round(P['founder_hours_week'] * wpm * (1 - P['overhead_share']) / job_h, 1),
               tech_increment_m12=round(tech_inc[11]), tech_jobs=round(P['tech_hours_week'] * wpm * ((52 - R['holiday_weeks']) / 52) * (1 - P['tech_sick']) * P['tech_util'] / tech_job_h, 1),
               founder_hour_value=round((sum(pr[9:12]) / 3) / (P['founder_hours_week'] * wpm), 2), cash_end=round(out['cash'][-1]))
    return res


STRESS = {
    'acquisition cost +50%': lambda P: dict(cpa_paid=P['cpa_paid'] * 1.5, cpa_local=P['cpa_local'] * 1.5),
    'founder hours 30/week': lambda P: dict(founder_hours_week=30),
    'founder hours 50/week': lambda P: dict(founder_hours_week=50),
    'lead flow and conversion -25%': lambda P: dict(organic_max=P['organic_max'] * .75, paid_cap=P['paid_cap'] * .75, local_cap=P['local_cap'] * .75, b2b_new_accounts=P['b2b_new_accounts'] * .75),
    'repeat bookings -50%': lambda P: dict(repeat_annual=P['repeat_annual'] * .5),
    'price -10%': lambda P: dict(price=P['price'] * .9),
    'travel time +50%': lambda P: dict(travel_h=P['travel_h'] * 1.5),
    'staff cost +15%': lambda P: dict(tech_wage=P.get('tech_wage', COMMON['tech_wage']) * 1.15),
    'two associated companies (CT thresholds halved)': lambda P: dict(associated_companies=2),
}


def main():
    results = {}
    rows = []
    for cid in CANDIDATES:
        results[cid] = {}
        for case in CASES:
            r = run(cid, case); results[cid][case] = r
            for t in range(36):
                rows.append([cid, case, t + 1] + [round(r['monthly'][k][t], 1) if not isinstance(r['monthly'][k][t], bool) else int(r['monthly'][k][t])
                                                  for k in ('jobs', 'capacity', 'revenue', 'profit', 'profit_after_fp', 'cash', 'staff', 'founder_hours', 'marketing', 'staff_cost', 'dividends', 'ct_paid', 'vat_reg')])
        results[cid]['base_no_exit'] = run(cid, 'base', exit_enabled=False)
        base_P = {k: (v['base'] if isinstance(v, dict) and set(v) == set(CASES) else v) for k, v in CANDIDATES[cid].items()}
        st = {}
        for name, f in STRESS.items():
            r = run(cid, 'base', f(base_P))
            st[name] = {k: r[k] for k in ('m12', 'y2_avg', 'y3_avg', 'min_cash', 'min_cash_month', 'exit1', 'exit2', 'peak_funding', 'cash_end')}
        results[cid]['stress'] = st
    json.dump(results, open(ROOT / 'data' / 'model_results.json', 'w'))
    with open(ROOT / 'data' / 'model_monthly.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['candidate', 'case', 'month', 'jobs', 'capacity_jobs', 'revenue', 'profit_before_founder_pay', 'profit_after_founder_pay', 'closing_cash', 'staff', 'founder_hours_week', 'marketing', 'staff_cost', 'dividends', 'ct_paid', 'vat_registered'])
        w.writerows(rows)
    print(f"{'candidate':11}{'case':6}{'upfr':>7}{'peak':>7}{'m6':>7}{'m9':>7}{'m12':>7}{'y2':>7}{'y3':>7}{'ex1':>5}{'ex2':>5}{'staff':>6}{'vat':>5}{'jobs12':>7}{'sh12':>6}{'shY3':>6}  need3k/cap  tech+")
    for cid in CANDIDATES:
        for case in CASES + ('base_no_exit',):
            r = results[cid][case]
            print(f"{cid:11}{case[:5]:6}{r['upfront']:7}{r['peak_funding']:7}{r['m6']:7}{r['m9']:7}{r['m12']:7}{r['y2_avg']:7}{r['y3_avg']:7}{str(r['exit1']):>5}{str(r['exit2']):>5}{r['staff_end']:6}{str(r['vat_month']):>5}{r['jobs_m12']:7}{r['share_m12']:6.1%}{r['share_y3']:6.1%}  {r['jobs_for']['3000']}/{r['founder_capacity_jobs']}  {r['tech_increment_m12']}")
    for th in (48_000, 84_000, 120_000, 132_000):
        for f in (1, 2):
            x = founder_pay_from_profit(th, f)
            print(f"profit {th} founders {f}: take-home each {x['takehome_each']:.0f}/yr = {x['takehome_each']/12:.0f}/month; CT {x['ct']:.0f}")

if __name__ == '__main__':
    main()
