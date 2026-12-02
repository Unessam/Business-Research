"""Longlist of candidate services and their keyword groups.

Each service has:
  heads    - service-name terms (commercial intent when combined with a local/booking modifier)
  price    - price / cost / quote terms (booking intent)
  problem  - problem-led terms (need exists, provider not yet chosen)
  info     - general information / DIY terms (NOT buyers)
  jobs     - job-seeker terms (NOT buyers)
`optin` records the founders' answer of 2026-12-02: they opted in to in-home cleaning-type work and
light assembly/fitting; they did not opt in to outdoor/exterior or pets/people work.
"""

# 'sale' (ambiguous with discounts), 'trafford', 'tameside' and 'didsbury' were dropped to keep one request <= 1,000 keywords.
LOCAL = ['manchester', 'stockport', 'salford', 'altrincham', 'bolton', 'bury', 'oldham', 'rochdale', 'wigan']

S = [
 # ---------- in-home cleaning-type (opted in) ----------
 dict(id='oven', name='Oven cleaning', group='In-home cleaning', buyer='Households (owner-occupiers, tenants at move-out), small landlords', optin=True,
      heads=['oven cleaning', 'oven cleaner service', 'professional oven cleaning'],
      price=['oven cleaning prices', 'oven cleaning cost', 'how much is oven cleaning'],
      problem=['oven needs cleaning', 'aga cleaning', 'range cooker cleaning'],
      info=['how to clean an oven', 'best oven cleaner', 'oven pride'],
      jobs=['oven cleaning franchise', 'oven cleaning jobs']),
 dict(id='carpet', name='Carpet & upholstery cleaning', group='In-home cleaning', buyer='Households, landlords, small offices', optin=True,
      heads=['carpet cleaning', 'carpet cleaners', 'upholstery cleaning', 'sofa cleaning', 'mattress cleaning', 'rug cleaning'],
      price=['carpet cleaning prices', 'carpet cleaning cost', 'sofa cleaning prices'],
      problem=['carpet stain removal', 'pet urine carpet cleaning'],
      info=['how to clean carpet', 'carpet cleaner hire', 'rug doctor hire', 'best carpet cleaner'],
      jobs=['carpet cleaning jobs']),
 dict(id='eot', name='End-of-tenancy cleaning', group='In-home cleaning', buyer='Tenants, landlords, letting agents', optin=True,
      heads=['end of tenancy cleaning', 'end of tenancy cleaners', 'move out cleaning', 'deposit back cleaning'],
      price=['end of tenancy cleaning prices', 'end of tenancy cleaning cost'],
      problem=['professional cleaning end of tenancy required'],
      info=['end of tenancy cleaning checklist'],
      jobs=['end of tenancy cleaning jobs']),
 dict(id='domestic', name='Regular domestic cleaning', group='In-home cleaning', buyer='Households', optin=True,
      heads=['house cleaning', 'domestic cleaning', 'domestic cleaner', 'cleaner', 'cleaners', 'house cleaners'],
      price=['cleaner prices', 'house cleaning prices', 'how much is a cleaner'],
      problem=['weekly cleaner', 'find a cleaner'],
      info=['house cleaning tips'],
      jobs=['cleaning jobs', 'cleaner jobs', 'domestic cleaning jobs']),
 dict(id='deep', name='One-off deep / after-builders cleaning', group='In-home cleaning', buyer='Households, landlords, small builders', optin=True,
      heads=['deep cleaning', 'deep clean house', 'one off cleaning', 'after builders cleaning', 'builders clean'],
      price=['deep cleaning prices', 'deep clean cost'],
      problem=['spring cleaning service'],
      info=['deep cleaning checklist'],
      jobs=[]),
 dict(id='shortlet', name='Short-let (Airbnb) turnover cleaning', group='In-home cleaning', buyer='Short-let hosts and managers', optin=True,
      heads=['airbnb cleaning', 'airbnb cleaners', 'airbnb cleaning service', 'holiday let cleaning', 'serviced apartment cleaning'],
      price=['airbnb cleaning prices'],
      problem=['airbnb turnover service', 'airbnb management'],
      info=[], jobs=['airbnb cleaning jobs']),
 # ---------- commercial cleaning (cleaning-type, opted in) ----------
 dict(id='office', name='Evening office / commercial contract cleaning', group='Commercial cleaning', buyer='Small offices, clinics, studios, nurseries (local units <50 staff)', optin=True,
      heads=['office cleaning', 'office cleaners', 'commercial cleaning', 'commercial cleaners', 'contract cleaning', 'cleaning company'],
      price=['office cleaning prices', 'office cleaning cost', 'commercial cleaning quote'],
      problem=['office cleaning services', 'evening office cleaning'],
      info=[], jobs=['office cleaning jobs', 'evening cleaning jobs']),
 dict(id='communal', name='Communal-area cleaning (blocks, HMOs)', group='Commercial cleaning', buyer='Block managing agents, HMO landlords, RTM companies', optin=True,
      heads=['communal cleaning', 'communal area cleaning', 'block cleaning', 'hmo cleaning', 'student accommodation cleaning'],
      price=['communal cleaning cost'],
      problem=['cleaning for landlords'],
      info=[], jobs=[]),
 # ---------- light assembly / fitting (opted in) ----------
 dict(id='flatpack', name='Flat-pack furniture assembly', group='Light assembly/fitting', buyer='Households, landlords, small offices', optin=True,
      heads=['flat pack assembly', 'flat pack assembly service', 'furniture assembly', 'flat pack builder', 'ikea assembly', 'ikea assembly service', 'wardrobe assembly'],
      price=['flat pack assembly prices', 'furniture assembly cost'],
      problem=['someone to build flat pack furniture', 'bed assembly service'],
      info=['ikea assembly instructions'],
      jobs=['flat pack assembly jobs']),
 dict(id='tv', name='TV wall mounting', group='Light assembly/fitting', buyer='Households, landlords, small businesses', optin=True,
      heads=['tv wall mounting', 'tv mounting service', 'tv wall mounting service', 'tv installation', 'tv fitter', 'tv wall mount installation'],
      price=['tv wall mounting cost', 'tv mounting prices'],
      problem=['hide tv cables in wall', 'mount tv on plasterboard wall'],
      info=['how to wall mount a tv', 'tv wall bracket'],
      jobs=[]),
 dict(id='blinds', name='Blind, curtain-pole & shutter fitting', group='Light assembly/fitting', buyer='Households, landlords', optin=True,
      heads=['blind fitter', 'blind fitting service', 'blinds fitting', 'curtain pole fitting', 'curtain fitter', 'made to measure blinds', 'shutters'],
      price=['blind fitting cost', 'curtain pole fitting cost'],
      problem=['someone to fit blinds', 'fit my own blinds service'],
      info=['how to fit blinds', 'how to measure for blinds'],
      jobs=['blind fitter jobs']),
 dict(id='handyman', name='General handyman (small jobs)', group='Light assembly/fitting', buyer='Households, landlords, letting agents', optin=True,
      heads=['handyman', 'handyman services', 'odd job man', 'local handyman', 'property maintenance'],
      price=['handyman prices', 'handyman hourly rate'],
      problem=['hang pictures service', 'shelf fitting', 'door hanging service'],
      info=[], jobs=['handyman jobs']),
 dict(id='reseal', name='Bath/shower resealing & regrouting', group='Light assembly/fitting', buyer='Households, landlords, letting agents', optin=True,
      heads=['bath resealing', 'bath resealing service', 'shower resealing', 'silicone sealant replacement', 'regrouting', 'regrouting service', 'tile regrouting', 'grout cleaning service'],
      price=['bath resealing cost', 'regrouting cost'],
      problem=['mouldy sealant', 'leaking shower seal', 'black mould in shower'],
      info=['how to reseal a bath', 'how to regrout tiles'],
      jobs=[]),
 # ---------- property compliance / landlord services (light, written output) ----------
 dict(id='inventory', name='Property inventory & check-out reports', group='Landlord services', buyer='Letting agents, landlords, build-to-rent operators', optin=True,
      heads=['inventory clerk', 'property inventory', 'inventory services', 'inventory report', 'check out report', 'property inventory services'],
      price=['inventory report cost', 'inventory clerk prices'],
      problem=['landlord inventory', 'tenancy check in inventory', 'mid term property inspection'],
      info=['inventory template', 'landlord inventory template'],
      jobs=['inventory clerk jobs', 'inventory clerk training']),
 dict(id='epc', name='Domestic EPC assessment', group='Landlord services', buyer='Landlords, home sellers, letting/estate agents', optin=True,
      heads=['epc', 'epc certificate', 'epc assessor', 'energy performance certificate', 'domestic energy assessor', 'epc assessment'],
      price=['epc cost', 'epc certificate cost', 'cheap epc'],
      problem=['epc for landlords', 'epc for selling house', 'book epc'],
      info=['epc register', 'epc rating', 'check epc'],
      jobs=['epc assessor training', 'domestic energy assessor course', 'epc assessor jobs']),
 dict(id='pat', name='PAT testing', group='Landlord services', buyer='Small businesses, landlords, schools, salons', optin=True,
      heads=['pat testing', 'pat tester', 'pat testing service', 'portable appliance testing', 'pat testing company'],
      price=['pat testing cost', 'pat testing prices'],
      problem=['landlord pat testing', 'pat testing for landlords'],
      info=['pat testing course', 'pat tester machine', 'is pat testing a legal requirement'],
      jobs=['pat testing jobs']),
 dict(id='mould', name='Damp & mould treatment / cleaning', group='In-home cleaning', buyer='Households, landlords, social landlords', optin=True,
      heads=['mould removal', 'mould removal service', 'mould cleaning service', 'mould treatment', 'damp and mould specialist', 'mould specialist', 'black mould removal'],
      price=['mould removal cost'],
      problem=['mould on walls', 'mould in bedroom', 'condensation mould', 'awaabs law'],
      info=['how to get rid of mould', 'mould spray', 'best mould remover'],
      jobs=[]),
 dict(id='ironing', name='Ironing / laundry collection service', group='In-home cleaning', buyer='Households', optin=True,
      heads=['ironing service', 'ironing services', 'laundry service', 'laundry collection', 'wash and fold'],
      price=['ironing service prices'],
      problem=['ironing collection and delivery', 'laundry pick up and delivery'],
      info=[], jobs=['ironing jobs']),
 # ---------- outdoor / exterior (founders did not opt in) ----------
 dict(id='gutter', name='Gutter cleaning', group='Outdoor/exterior', buyer='Households, landlords, small commercial', optin=False,
      heads=['gutter cleaning', 'gutter cleaners', 'gutter clearance', 'gutter cleaning service'],
      price=['gutter cleaning cost', 'gutter cleaning prices'],
      problem=['blocked gutter', 'overflowing gutter'],
      info=['gutter vacuum', 'how to clean gutters'],
      jobs=[]),
 dict(id='window', name='Window cleaning', group='Outdoor/exterior', buyer='Households, small commercial', optin=False,
      heads=['window cleaning', 'window cleaner', 'window cleaners', 'window cleaning service'],
      price=['window cleaning prices', 'window cleaner cost'],
      problem=['conservatory cleaning'],
      info=['window cleaning equipment'],
      jobs=['window cleaning jobs', 'window cleaning round for sale']),
 dict(id='pressure', name='Pressure washing / driveway & patio cleaning', group='Outdoor/exterior', buyer='Households', optin=False,
      heads=['pressure washing', 'driveway cleaning', 'patio cleaning', 'jet washing', 'jet washing service', 'pressure washing service'],
      price=['driveway cleaning cost', 'patio cleaning prices'],
      problem=['block paving cleaning', 'decking cleaning'],
      info=['pressure washer', 'best patio cleaner'],
      jobs=[]),
 dict(id='bin', name='Wheelie-bin cleaning', group='Outdoor/exterior', buyer='Households', optin=False,
      heads=['wheelie bin cleaning', 'bin cleaning', 'bin cleaning service', 'bin cleaners'],
      price=['bin cleaning prices'],
      problem=['smelly wheelie bin', 'maggots in bin'],
      info=[], jobs=['bin cleaning franchise']),
 dict(id='valet', name='Mobile car valeting', group='Outdoor/exterior', buyer='Households, small fleets', optin=False,
      heads=['mobile car valeting', 'mobile valeting', 'car valeting', 'mobile car wash', 'car detailing', 'mobile valet'],
      price=['car valeting prices', 'mobile valeting prices'],
      problem=['car interior cleaning', 'car seat cleaning'],
      info=[], jobs=['car valeting jobs']),
 dict(id='garden', name='Garden maintenance', group='Outdoor/exterior', buyer='Households, landlords', optin=False,
      heads=['gardener', 'gardeners', 'garden maintenance', 'gardening services', 'lawn mowing service', 'hedge trimming', 'garden clearance'],
      price=['gardener prices', 'gardener hourly rate'],
      problem=['overgrown garden clearance', 'lawn care service'],
      info=[], jobs=['gardening jobs']),
 # ---------- pets / people / events (founders did not opt in) ----------
 dict(id='dog', name='Dog walking & pet sitting', group='Pets/people', buyer='Households', optin=False,
      heads=['dog walker', 'dog walkers', 'dog walking', 'dog walking service', 'pet sitter', 'dog sitter', 'cat sitter', 'dog boarding'],
      price=['dog walker prices', 'dog walking prices'],
      problem=['doggy day care'],
      info=[], jobs=['dog walking jobs']),
 dict(id='events', name='Event hire (photo booth, party equipment)', group='Pets/people', buyer='Households, venues, corporate organisers', optin=False,
      heads=['photo booth hire', 'photobooth hire', '360 photo booth hire', 'bouncy castle hire', 'party hire', 'soft play hire', 'balloon decoration'],
      price=['photo booth hire prices', 'bouncy castle hire prices'],
      problem=['wedding photo booth', 'kids party entertainment'],
      info=[], jobs=[]),
 # ---------- heavy work (excluded by brief; kept to show what is given up) ----------
 dict(id='clearance', name='Rubbish removal / house clearance', group='Heavy (excluded)', buyer='Households, landlords, probate', optin=False,
      heads=['rubbish removal', 'house clearance', 'waste removal', 'man and van', 'man with a van', 'junk removal', 'sofa removal'],
      price=['house clearance cost', 'rubbish removal prices'],
      problem=['bulky waste collection', 'fridge disposal'],
      info=['skip hire', 'tip near me'],
      jobs=[]),
]

BY_ID = {s['id']: s for s in S}


def keyword_rows():
    """Yield (service_id, keyword, kw_type, geo_modifier, intent)."""
    seen = set()
    def emit(sid, kw, typ, geo, intent):
        kw = ' '.join(kw.lower().split())
        if kw in seen or len(kw) > 80 or len(kw.split()) > 10:
            return None
        seen.add(kw)
        return (sid, kw, typ, geo, intent)
    for s in S:
        for h in s['heads']:
            for row in (emit(s['id'], h, 'head', '', 'mixed'),
                        emit(s['id'], h + ' near me', 'near_me', 'near me', 'booking')):
                if row: yield row
        for h in s['heads'][:2]:                  # local modifiers on the two main heads
            for loc in LOCAL:
                row = emit(s['id'], f'{h} {loc}', 'local', loc, 'booking')
                if row: yield row
        for k in s['price']:
            row = emit(s['id'], k, 'price', '', 'booking')
            if row: yield row
        for k in s['problem']:
            row = emit(s['id'], k, 'problem', '', 'problem')
            if row: yield row
        for k in s['info']:
            row = emit(s['id'], k, 'info', '', 'info_diy')
            if row: yield row
        for k in s['jobs']:
            row = emit(s['id'], k, 'jobs', '', 'jobs')
            if row: yield row


if __name__ == '__main__':
    import csv, json, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    rows = list(keyword_rows())
    with open(root / 'data' / 'keywords.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['service_id', 'keyword', 'kw_type', 'geo_modifier', 'intent']); w.writerows(rows)
    from collections import Counter
    print(len(S), 'services;', len(rows), 'keywords;', Counter(r[2] for r in rows))
    json.dump([r[1] for r in rows], open(root / 'data' / 'raw' / 'dfs' / 'kw_list.json', 'w'))
