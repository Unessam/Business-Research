# Business-Research repo

Research for the brief in `greater-manchester-service-business-research-proposal.md`: which service business two founders in Greater Manchester (base M12 5QQ) can start on evenings and weekends with GBP 20,000.

## Deliverable
- `REPORT.md` - the full report (generated; do not hand-edit, edit `scripts/build_report.py`, `scripts/evidence.py` or `scripts/params.py`).

## Rebuild
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd scripts
../.venv/bin/python services.py          # longlist + keyword groups -> data/keywords.csv
../.venv/bin/python demand.py            # Google Trends + Keyword Planner analysis (reads data/raw/dfs) -> data/demand.json, trends_summary.csv, kw_*.csv
../.venv/bin/python geo.py               # Census tenure + OSRM free-flow drive times -> data/gm_lsoa_geo.csv (cached in data/raw/osrm_cache.json)
../.venv/bin/python drive_calibrate.py   # Google 'Depart at' checks vs OSRM -> data/drive_calibration.json
../.venv/bin/python nomis_business.py    # UK Business Counts 2026 local units -> data/gm_business_units.csv
../.venv/bin/python maps_parse.py        # Google Maps list dumps (data/raw/maps) -> data/maps_listings.csv
../.venv/bin/python model.py             # 36-month low/base/high model -> data/model_results.json, model_monthly.csv
../.venv/bin/python build_report.py      # -> REPORT.md
```
Run `model.py` before `build_report.py` (the report reads the stress tests from `data/model_results.json`).

## Notes
- All model assumptions live in `scripts/params.py` (`RULES`, `COMMON`, `CANDIDATES`, cases low/base/high). Comparables, screening verdicts, scores and the source log live in `scripts/evidence.py`; score rationales contain `{placeholders}` that `build_report.py` fills from the model, so do not hard-code model numbers in text.
- DataForSEO (Google Trends and Keyword Planner) is reached only through the user-scope MCP server; there are no API credentials in this repo. Raw responses are saved in `data/raw/dfs` with task ids in `trends_tasks.json` / `ads_tasks.json`. Calls are pay-as-you-go (Trends task about $0.0027, Keyword Planner task $0.06 for up to 1,000 keywords); check `GET /v3/appendix/user_data` for the balance and tell the user the expected cost first. Total spent on 2026-12-02: $0.21.
- DataForSEO Google Trends offers only UK or nation geography; Greater Manchester detail comes from Keyword Planner (Google Ads county geo 9041112). Fetch results with `noAiMode: true` or the response is cut to ten items.
- Google Maps competitor lists and 'Depart at' drive times were read in the Devin browser tab. `scripts/save_server.py` is a local sink (127.0.0.1:8765) the page posts listing text to; start it before sampling. Use the depart-at URL form `.../maps/dir/M12+5QQ/<dest>/data=!4m6!4m5!2m3!6e0!7e2!8j<epoch-as-local-time>!3e0`.
- `scripts/fetch_sites.py <maps query> <n> <keyword>` downloads competitor sites into `data/raw/web` and prints price/hours snippets for manual coding into `evidence.py`. The GitHub repo is public, so full site copies are git-ignored; only `_snip_*` excerpts and gov.uk extracts are committed.
- The founders opted into in-home cleaning-type work and light assembly/fitting; they have an urban crossover and would buy a van only if a service needs one. Do not contact agents, landlords or platforms or create accounts on their behalf without being asked.
- Month 1 of the model is January 2027; tax rules are the 2026-27 figures checked on gov.uk on 2026-12-02 (re-check before reuse).
