# A reason to join. A reason to stay.

What 33 months of workforce data reveal about recruitment, retention and career progression at Wealdmere.

**Wealdmere Group · 2027 people plan**

**Minjeong Kong · December 2026 DataDNA challenge**

[Read the five-page report](Wealdmere_Report.pdf) · [View the one-page summary](Wealdmere_2027.png) · [Official challenge and dataset](https://datadna.onyxdata.co.uk/challenges/december-2026-datadna-wealdmere-group-people-analytics-challenge/)

Download the repository and open `index.html` for the interactive report. The Reset tab lets readers compare pre- and post-rollout turnover for any of the 60 stores. It works offline.

## Decision

Keep the store rota and pay reset. Test realistic job previews within recruitment channels and early career guidance in matched stores. Store turnover fell from 41.8% to 24.4%, but career progression was the leading reason among new G1 hires who resigned within 120 days (41 of 104).

![One-page summary of the policy comparison, new hire outcomes and two pilots](Wealdmere_2027.png)

## Trace the headline numbers

| Question | What to inspect | Method |
|---|---|---|
| How far did turnover fall? | [Policy estimates](results/policy_models.csv) | Poisson model with site and month effects, log staff-month exposure and site-clustered uncertainty. Includes three placebo splits and separate comparison groups. |
| What could this mean for hiring? | [Workload](results/workload.csv) | Divide 551 exits by the model rate ratio and subtract 551. Apply replacement shares of 50%, 75% and 100% and observed external hiring volumes. |
| When are new G1 hires most likely to resign? | [Monthly check](results/service_months.csv) | Sensitivity check using 30-day intervals. Include hires still at risk at the start with enough potential follow-up to observe the entire window. |
| How precise are channel rates? | [Wilson intervals](results/channel_intervals.csv) | First-year exits per eligible hire with 95% binomial intervals. Applicant selection can differ by channel. |
| How does career confidence relate to turnover? | [Retention checks](results/retention_checks.csv) | Store-level Pearson correlation with confidence limits and the annualised number of moves per G1 staff-year. |

The analysis uses [evidence.py](evidence.py) for these calculations. Only three comparison sites were available. Confidence limits are approximate and placebo tests cannot establish parallel trends. The pay and hours share is a descriptive decomposition of the change in store rates.

## Reproduce the analysis

Use Python 3.12. Download the nine original CSVs from Onyx Data and place them directly in `data/`. The raw files are excluded. The submission PNG is a fixed artwork preserved independently from the report build. The static report and aggregate tables can be read without them.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python analysis.py
python -m unittest -v
python build.py
python render.py
```

- `analysis.py` validates keys, reconciles departures against employee records, exports grouped CSVs and checks the fixed challenge cohort sizes.
- `results/` contains aggregate tables. The rate ratio divides the store after/before ratio by the comparison after/before ratio. Independent Poisson standard errors are diagnostic only. Site clustering and time dependence may affect precision. Placebo dates split the pre-period at the first of the named month.
- `build.py` combines aggregate charts with editorial text and fixed labels for this dataset. Review all labels and assertions before using a different release.
- `render.py` exports the PDF and tests navigation and the store selector at two widths. Set CHROMIUM to override the Playwright executable.
- `fonts/` includes Sofia Sans and Sofia Sans Condensed and their licences.

Run the tests directly on the published CSVs without the original dataset. To verify the calculations against raw data, regenerate the tables first.

The report uses monthly job and location records for historical analysis. Annualised turnover counts voluntary departures per staff-year. The 120-day cohort uses G1 at hire. The wider 365-day cohort includes all store grades. Survey associations are ecological. Observational comparisons do not establish causal effects.

The poster shows a site and month fixed-effects Poisson estimate (0.620, site-clustered 95% interval 0.52–0.74). The report and contrasts CSV use a simpler aggregate comparison (0.617). Both round to 0.62. The implied hiring workload is a scenario assuming one replacement per avoided exit.

The Onyx Data logo identifies the challenge organiser. This is an independent entry by Minjeong Kong.

Python analysis and presentation prepared with AI assistance. This is a fictional training scenario and provides no evidence about real employers or the UK labour market.

Synthetic data, DataDNA December 2026 challenge.
