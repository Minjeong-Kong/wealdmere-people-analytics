# A reason to join. A reason to stay.

What 33 months of workforce data reveal about recruitment, retention and career progression at Wealdmere.

**Wealdmere Group · 2027 people plan**

**Minjeong Kong · December 2026 DataDNA challenge**

[Read the five-page report](Wealdmere_Report.pdf) · [View the one-page summary](Wealdmere_2027.png) · [Official challenge and dataset](https://datadna.onyxdata.co.uk/challenges/december-2026-datadna-wealdmere-group-people-analytics-challenge/)

Download the repository and open `index.html` for the interactive report. The Reset tab lets readers compare pre- and post-rollout turnover for any of the 60 stores. It works offline.

## Decision

Keep the store rota and pay reset. Test realistic job previews within recruitment channels and early career guidance in matched stores. Store turnover fell from 41.8% to 24.4%, but career progression was the leading reason among new G1 hires who resigned within 120 days (41 of 104).

![One-page summary of the policy comparison, new hire outcomes and two pilots](Wealdmere_2027.png)

## Reproduce the analysis

Use Python 3.12. Download the nine original CSVs from Onyx Data and place them directly in `data/`. The raw files are excluded. The submission PNG is a fixed artwork preserved independently from the report build. The static report and aggregate tables can be read without them.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python analysis.py
python build.py
python render.py
```

- `analysis.py` validates keys, reconciles departures against employee records, exports grouped CSVs and checks the fixed challenge cohort sizes.
- `results/` contains aggregate tables. The rate ratio divides the store after/before ratio by the comparison after/before ratio. Independent Poisson standard errors are diagnostic only. Site clustering and time dependence may affect precision. Placebo dates split the pre-period at the first of the named month.
- `build.py` combines aggregate charts with editorial text and fixed labels for this dataset. Review all labels and assertions before using a different release.
- `render.py` exports the PDF and tests navigation and the store selector at two widths. Set CHROMIUM to override the Playwright executable.
- `fonts/` includes Sofia Sans and Sofia Sans Condensed and their licences.

The report uses monthly job and location records for historical analysis. Annualised turnover counts voluntary departures per staff-year. The 120-day cohort uses G1 at hire. The wider 365-day cohort includes all store grades. Survey associations are ecological. Observational comparisons do not establish causal effects.

The poster shows a site and month fixed-effects Poisson estimate (0.620, site-clustered 95% interval 0.52–0.74). The report and contrasts CSV use a simpler aggregate comparison (0.617). Both round to 0.62. The implied hiring workload is a scenario assuming one replacement per avoided exit.

The Onyx Data logo identifies the challenge organiser. This is an independent entry by Minjeong Kong.

Python analysis and presentation prepared with AI assistance. This is a fictional training scenario and provides no evidence about real employers or the UK labour market.

Synthetic data, DataDNA December 2026 challenge.
