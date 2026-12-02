"""All candidate assumptions for the financial model (scripts/model.py). Every number is tagged in the report as
observed (O), estimated from a proxy (P) or assumed for scenarios (A); sources are listed in scripts/evidence.py.
Cases are (low, base, high)."""

# ---------------- UK rules checked on gov.uk on 2026-12-02 (tax year 2026-27 / FY2026) ----------------
RULES = dict(
    vat_threshold=90_000, vat_rate=0.20,
    ct_small=0.19, ct_main=0.25, ct_lower=50_000, ct_upper=250_000, ct_mr_fraction=3 / 200,
    aia=1_000_000,
    nlw_apr_2026=12.71, nlw_apr_2027=13.21,
    er_ni_rate=0.15, er_ni_threshold=5_000, employment_allowance=10_500,
    pension_er=0.03, pension_lower=6_240,
    personal_allowance=12_570, basic_band=37_700, div_allowance=500, div_basic=0.1075, div_higher=0.3575,
    holiday_weeks=5.6,
)

GM = dict(households=1_178_265, owner=690_547, private_rented=244_336, social=243_382,
          near_households=652_307, near_prs=151_717,           # Manchester, Salford, Stockport, Tameside, Trafford
          reach_evening=0.45, reach_weekend=0.68, reach_blend=0.55)

COMMON = dict(
    months=36, capital=20_000, founder_hours_week=40, weeks_per_month=52 / 12,
    overhead_share=0.20,            # share of founder hours on enquiries, quoting, marketing, admin, slack (not job-specific)
    tech_hours_week=37.5, tech_wage=14.50, tech_wage_growth=0.04, tech_util=0.80, tech_sick=0.02,
    recruit_cost=550, tech_kit=600, supervise_hours_week=2.0, tech_ramp=0.5,
    hire_cash_floor=6_000, hire_util_trigger=0.90, first_hire_month=10,
    exit_notice_months=3, ft_founder_hours_week=40, founder_salary=12_570,
    share_cap=0.08,                 # ceiling on share of the reachable annual market
    organic_growth=0.012,           # monthly growth of organic/referral flow after the ramp (reviews compound)
    daytime_uplift=0.60,            # paid/local channel caps scale by (1 + uplift x daytime units) once daytime slots exist
    vat_passthrough=0.5, vat_cost_share=0.6, price_elasticity=-0.5,
    b2b_terms_months=1, associated_companies=1,
)

CASES = ('low', 'base', 'high')

def c3(lo, ba, hi):
    return dict(low=lo, base=ba, high=hi)

CANDIDATES = {
 'fitting': dict(
    name='Fixed-price home fitting (evenings & weekends)', short='Home fitting',
    offer='TV wall-mounting, flat-pack/PAX assembly, blinds & curtain poles, shelves/mirrors, bath & shower resealing - fixed menu prices, online slot booking',
    buyer='Working households (owners and renters), landlords furnishing lets', kw_ids=['handyman', 'tv', 'flatpack', 'blinds', 'reseal'], season_id='handyman',
    area='Manchester (M14-M21), Salford Quays, Stretford/Sale, Heatons/Stockport north, Denton - <=15 min free-flow', drive='18-45 min at 18:00, 12-28 min at 20:00, 12-35 min Sat 11:00',
    vehicle='Existing crossover (no van)', b2b_share=0.10,
    price=c3(68, 78, 88), onsite_h=c3(1.7, 1.55, 1.45), travel_h=c3(0.65, 0.55, 0.45), admin_h=0.25,
    materials=4.0, fuel=3.0, card_pct=0.014, rework_pct=0.02,
    fixed=dict(insurance=22, software=45, phone=15, accountancy=75, vehicle=45, base_marketing=120),
    setup_expense=dict(company_formation_and_insurance_deposit=250, branding_website_booking=600, launch_marketing=500, uniforms_ppe=120),
    capex=dict(tools_fixings_stock=1_400), dep_months=dict(tools_fixings_stock=36),
    first_sale_month=1,
    organic_max=c3(14, 22, 30), organic_ramp=12, paid_cap=c3(5, 9, 13), cpa_paid=c3(75, 55, 42),
    local_cap=c3(12, 18, 24), cpa_local=c3(16, 13, 11),      # TaskRabbit/Airtasker/Bark + local groups; cost = platform fees and lead credits
    b2b_new_accounts=c3(0.2, 0.4, 0.6), b2b_jobs_per_account=1.2, b2b_max_accounts=10, repeat_annual=c3(0.25, 0.35, 0.45),
    market_jobs_year=c3(61_000, 107_000, 153_000),           # GM: households x 4/7/10% x 1.3 jobs
    tech_vehicle=300, max_staff=c3(1, 3, 4),
 ),
 'installs': dict(
    name='Weekend feature installs (media walls, alcove units, panelling) + evening small fitting jobs', short='Weekend installs + fitting',
    offer='Two-person weekend builds of media walls, alcove cupboards/shelving and wall panelling at package prices, with weekday-evening quotes, TV mounting and small fitting jobs',
    buyer='Owner-occupier households improving living rooms and bedrooms', kw_ids=['handyman', 'tv', 'flatpack'], season_id='tv',
    area='As home fitting; houses rather than flats', drive='18-45 min at 18:00, 12-35 min Sat 11:00',
    vehicle='Crossover + roof bars; weekend van hire or merchant delivery for sheet materials', b2b_share=0.05,
    # blended job = 4.3 installs (GBP 1,050/1,250/1,450; 20 person-hours; materials 36%) + 29 small jobs (as home fitting) per month at capacity
    price=c3(200, 230, 262), onsite_h=c3(4.3, 3.95, 3.6), travel_h=c3(0.85, 0.76, 0.66), admin_h=0.48,
    materials=62.0, fuel=12.8, card_pct=0.014, rework_pct=0.03,
    fixed=dict(insurance=30, software=45, phone=15, accountancy=75, vehicle=45, base_marketing=140),
    setup_expense=dict(company_formation_and_insurance_deposit=250, branding_website_booking=700, two_portfolio_builds_for_photos=900, launch_marketing=600, uniforms_ppe=120),
    capex=dict(tools_fixings_stock=2_800), dep_months=dict(tools_fixings_stock=36),
    first_sale_month=2,
    organic_max=c3(7, 12, 17), organic_ramp=12, paid_cap=c3(4, 6, 9), cpa_paid=c3(85, 62, 48),
    local_cap=c3(6, 10, 14), cpa_local=c3(18, 15, 12),
    b2b_new_accounts=c3(0.1, 0.2, 0.3), b2b_jobs_per_account=1.0, b2b_max_accounts=6, repeat_annual=c3(0.20, 0.30, 0.40),
    market_jobs_year=c3(64_000, 113_000, 161_000),           # home-fitting market + ~6k GM feature installs a year (local-intent searches ~1,500/month)
    tech_vehicle=440, max_staff=c3(1, 2, 3), tech_wage=17.0,
 ),
 'oven': dict(
    name='Oven cleaning (evenings & weekends)', short='Oven cleaning',
    offer='Single/double/range oven, hob and extractor deep clean with van-mounted dip tank; fixed prices, online booking, landlord/agent move-out slots',
    buyer='Owner-occupier households; tenants and landlords at move-out', kw_ids=['oven'], season_id='oven',
    area='South/central Manchester, Stockport north, Trafford north, Tameside west - <=15-20 min free-flow', drive='18-45 min at 18:00, 12-35 min at 20:00, 12-40 min Sat 11:00',
    vehicle='Used small van required (dip tank)', b2b_share=0.10,
    price=c3(70, 78, 86), onsite_h=c3(2.0, 1.9, 1.8), travel_h=c3(0.65, 0.55, 0.45), admin_h=0.2,
    materials=3.5, fuel=3.5, card_pct=0.014, rework_pct=0.02,
    fixed=dict(insurance=14, software=45, phone=15, accountancy=75, vehicle=150, base_marketing=180),
    setup_expense=dict(company_formation_and_insurance_deposit=250, training_week_incl_travel=2_100, branding_website_booking=600, van_signwriting=450, launch_marketing=700, uniforms_ppe=150),
    capex=dict(used_van=8_500, dip_tank_tools_chemicals=1_900), dep_months=dict(used_van=48, dip_tank_tools_chemicals=36),
    first_sale_month=2,
    organic_max=c3(14, 22, 30), organic_ramp=12, paid_cap=c3(3, 5, 7), cpa_paid=c3(60, 46, 36),
    local_cap=c3(5, 8, 12), cpa_local=c3(32, 25, 20),
    b2b_new_accounts=c3(0.3, 0.5, 0.8), b2b_jobs_per_account=1.5, b2b_max_accounts=10, repeat_annual=c3(0.30, 0.40, 0.50),
    market_jobs_year=c3(26_000, 45_000, 65_000),             # GM: households x 2/3.5/5% x 1.1
    tech_vehicle=440, max_staff=c3(1, 2, 3),
 ),
 'carpet': dict(
    name='Carpet & upholstery cleaning', short='Carpet & upholstery',
    offer='Hot-water-extraction carpet, rug, sofa and mattress cleaning; per-room menu prices, online booking',
    buyer='Households (pets, children, move-in/out), landlords', kw_ids=['carpet'], season_id='carpet',
    area='As oven cleaning; houses with parking preferred', drive='18-45 min at 18:00, 12-35 min at 20:00, 12-40 min Sat 11:00',
    vehicle='Used small van (machine 40 kg+, hoses, wet waste)', b2b_share=0.15,
    price=c3(88, 100, 112), onsite_h=c3(1.9, 1.75, 1.6), travel_h=c3(0.65, 0.55, 0.45), admin_h=0.25,
    materials=5.0, fuel=3.5, card_pct=0.014, rework_pct=0.03,
    fixed=dict(insurance=20, software=45, phone=15, accountancy=75, vehicle=150, base_marketing=180),
    setup_expense=dict(company_formation_and_insurance_deposit=250, training_course=650, branding_website_booking=600, van_signwriting=450, launch_marketing=700, uniforms_ppe=150),
    capex=dict(used_van=8_500, extraction_machine_tools_air_movers=3_600), dep_months=dict(used_van=48, extraction_machine_tools_air_movers=36),
    first_sale_month=2,
    organic_max=c3(12, 20, 28), organic_ramp=14, paid_cap=c3(4, 7, 10), cpa_paid=c3(90, 70, 55),
    local_cap=c3(4, 7, 10), cpa_local=c3(38, 30, 24),
    b2b_new_accounts=c3(0.3, 0.5, 0.8), b2b_jobs_per_account=1.5, b2b_max_accounts=10, repeat_annual=c3(0.20, 0.30, 0.40),
    market_jobs_year=c3(39_000, 65_000, 91_000),             # GM: households x 3/5/7% x 1.1
    tech_vehicle=440, max_staff=c3(1, 2, 3),
 ),
 'inventory': dict(
    name='Property inventory, check-in & check-out reports', short='Inventory reports',
    offer='Photo-rich inventory, check-in, mid-term and check-out reports for letting agents and landlords; written quotes, 24-48 h turnaround, evening/weekend/bank-holiday visits at no surcharge',
    buyer='Independent letting agents (835 estate-agency local units in the five near districts), portfolio and self-managing landlords', kw_ids=['inventory'], season_id='eot',
    area='Manchester, Salford, Trafford, Stockport, Tameside (62% of GM private renting)', drive='18-45 min at 18:00; weekend 12-40 min',
    vehicle='Existing crossover', b2b_share=0.60,
    price=c3(92, 105, 118), onsite_h=c3(1.4, 1.25, 1.15), travel_h=c3(0.7, 0.6, 0.5), admin_h=0.85,   # admin_h = report write-up
    materials=1.0, fuel=3.5, card_pct=0.006, rework_pct=0.01,
    fixed=dict(insurance=38, software=65, phone=15, accountancy=75, vehicle=45, base_marketing=90),
    setup_expense=dict(company_formation_and_insurance_deposit=300, training_course_and_membership=700, branding_website=500, launch_outreach=300),
    capex=dict(tablet_camera_meters=900), dep_months=dict(tablet_camera_meters=36),
    first_sale_month=2,
    organic_max=c3(3, 6, 9), organic_ramp=12, paid_cap=c3(1, 2, 3), cpa_paid=c3(120, 90, 70),
    local_cap=c3(3, 6, 9), cpa_local=c3(22, 18, 15),        # clerk marketplaces / national panels paying reduced fees
    b2b_new_accounts=c3(0.25, 0.5, 0.8), b2b_jobs_per_account=4.0, b2b_max_accounts=30, repeat_annual=c3(0.5, 0.6, 0.7),
    market_jobs_year=c3(6_800, 13_700, 20_500),              # GM: 42.8k PRS turnovers x 1.6 reports x 10/20/30% done by independent clerks
    tech_vehicle=250, max_staff=c3(1, 3, 4), tech_wage=13.75, reach=0.62, daylight_limited=True, tech_does_admin=True,
 ),
 'reseal': dict(
    name='Bath & shower resealing / regrouting specialist', short='Bathroom resealing',
    offer='Strip-out and replacement of mouldy silicone, regrout and grout refresh; fixed price from photos',
    buyer='Households, landlords and agents (mould complaints, check-out repairs)', kw_ids=['reseal'], season_id='reseal',
    area='As home fitting', drive='18-45 min at 18:00', vehicle='Existing crossover', b2b_share=0.25,
    price=c3(115, 130, 145), onsite_h=c3(2.0, 1.8, 1.6), travel_h=c3(0.65, 0.55, 0.45), admin_h=0.25,
    materials=9.0, fuel=3.0, card_pct=0.014, rework_pct=0.03,
    fixed=dict(insurance=22, software=45, phone=15, accountancy=75, vehicle=45, base_marketing=100),
    setup_expense=dict(company_formation_and_insurance_deposit=250, branding_website_booking=600, launch_marketing=400, uniforms_ppe=100),
    capex=dict(tools_stock=600), dep_months=dict(tools_stock=36),
    first_sale_month=1,
    organic_max=c3(4, 7, 11), organic_ramp=12, paid_cap=c3(3, 5, 8), cpa_paid=c3(40, 31, 25),
    local_cap=c3(2, 4, 6), cpa_local=c3(25, 20, 16),
    b2b_new_accounts=c3(0.2, 0.4, 0.6), b2b_jobs_per_account=1.0, b2b_max_accounts=12, repeat_annual=c3(0.05, 0.08, 0.12),
    market_jobs_year=c3(4_700, 9_400, 17_700),               # GM: households x 0.4/0.8/1.5%
    tech_vehicle=300, max_staff=c3(0, 1, 2),
 ),
 'eot': dict(
    name='End-of-tenancy cleaning (with oven & carpet add-ons)', short='End-of-tenancy cleaning',
    offer='Checklist move-out clean for tenants, landlords and agents; two-person weekend/evening visits in empty properties',
    buyer='Tenants, landlords, letting agents', kw_ids=['eot'], season_id='eot',
    area='Manchester city centre, Salford, south Manchester student/young-professional lets', drive='18-45 min at 18:00',
    vehicle='Existing crossover (van not essential)', b2b_share=0.30,
    price=c3(205, 230, 255), onsite_h=c3(10.0, 9.0, 8.0), travel_h=c3(1.3, 1.1, 0.9), admin_h=0.5,     # person-hours (two people)
    materials=12.0, fuel=5.0, card_pct=0.014, rework_pct=0.04,
    fixed=dict(insurance=28, software=45, phone=15, accountancy=75, vehicle=45, base_marketing=150),
    setup_expense=dict(company_formation_and_insurance_deposit=250, branding_website_booking=600, launch_marketing=600, uniforms_ppe=150),
    capex=dict(equipment_steamers_vacuums=1_500), dep_months=dict(equipment_steamers_vacuums=36),
    first_sale_month=1,
    organic_max=c3(4, 7, 10), organic_ramp=12, paid_cap=c3(2, 3, 5), cpa_paid=c3(140, 112, 90),
    local_cap=c3(2, 3, 5), cpa_local=c3(45, 35, 28),
    b2b_new_accounts=c3(0.2, 0.4, 0.6), b2b_jobs_per_account=1.0, b2b_max_accounts=10, repeat_annual=c3(0.05, 0.10, 0.15),
    market_jobs_year=c3(8_600, 15_000, 21_400),              # GM: 42.8k PRS turnovers x 20/35/50%
    tech_vehicle=250, max_staff=c3(1, 2, 4), tech_wage=13.50, reach=0.62,
 ),
 'office': dict(
    name='Evening office & small-site contract cleaning', short='Office cleaning',
    offer='2-5 evening visits a week for offices, clinics, studios and nurseries with 5-49 staff; written fixed monthly price',
    buyer='Small local business units (9,860 office-type units with 5-49 staff in the five near districts)', kw_ids=['office', 'communal'], season_id='office',
    area='City centre fringe, Salford Quays, Trafford Park, Stockport, Didsbury/Cheadle business parks', drive='18-45 min at 18:00',
    vehicle='Existing crossover', b2b_share=1.0,
    price=c3(36, 40, 44), onsite_h=c3(2.0, 2.0, 2.0), travel_h=c3(0.5, 0.4, 0.3), admin_h=0.05,          # "job" = one 2-hour visit at GBP 18-22/h
    materials=1.5, fuel=1.5, card_pct=0.0, rework_pct=0.01,
    fixed=dict(insurance=45, software=45, phone=15, accountancy=75, vehicle=45, base_marketing=150),
    setup_expense=dict(company_formation_and_insurance_deposit=350, branding_website=500, launch_outreach=400, uniforms_ppe=150),
    capex=dict(equipment=900), dep_months=dict(equipment=36),
    first_sale_month=3,
    organic_max=c3(0, 0, 0), organic_ramp=12, paid_cap=c3(0, 0, 0), cpa_paid=c3(0, 0, 0), local_cap=c3(0, 0, 0), cpa_local=c3(0, 0, 0),
    b2b_new_accounts=c3(0.3, 0.6, 1.0), b2b_jobs_per_account=10.8, b2b_max_accounts=60, repeat_annual=c3(0, 0, 0),   # 2.5 visits/week per contract
    market_jobs_year=c3(380_000, 770_000, 1_150_000),        # visits: 9,860 units x 60% outsourced x 2.5 visits x 52, low/high +-50%
    tech_vehicle=0, max_staff=c3(2, 6, 12), tech_wage=13.21, tech_hours_week=15, tech_util=0.9, reach=1.0, contract_model=True,
 ),
}
