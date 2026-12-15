"""Wealdmere, Dec 2026. Python 3.11+, pandas 2.2, numpy. Run in the extracted directory."""

from pathlib import Path
import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
pd.set_option("display.precision", 3)
root = Path(__file__).resolve().parent
out = root / "results"
out.mkdir(exist_ok=True)


def read(t):
    f = root / "data" / (t + ".csv")
    return pd.read_csv(f if f.exists() else root / f.name)


def dump(t, x):
    print("\n", t)
    print(x.to_string())
    x.to_csv(out / (t + ".csv"), encoding="utf-8-sig")


dt, l, e, j, g, h, r, a, s = map(
    read,
    [
        "dim_date",
        "dim_location",
        "dim_employee",
        "dim_job",
        "dim_grade",
        "fact_headcount_monthly",
        "fact_recruitment",
        "fact_absence",
        "fact_engagement_survey",
    ],
)
for table in [dt, l, e, j, g, h, r, a, s]:
    assert table.iloc[:, 0].is_unique
assert not h.duplicated(["employee_id", "month_end_date"]).any()
loc = l[
    ["location_id", "site_type", "site_name", "site_code", "region", "store_format"]
]
h = (
    h.merge(loc, validate="m:1")
    .merge(
        e[
            [
                "employee_id",
                "hire_date",
                "termination_date",
                "leaver_type",
                "leaver_reason",
                "recruitment_source",
                "gender",
                "contract_type",
                "employment_type",
            ]
        ],
        validate="m:1",
    )
    .merge(j, validate="m:1")
    .merge(g[["grade_id", "grade_code"]], validate="m:1")
    .merge(
        dt[dt.is_month_end][
            [
                "month_end_date",
                "reset_period",
                "quarter_label",
                "quarter_of_year",
                "year_month",
            ]
        ],
        validate="m:1",
    )
)
assert len(h) == 94223
h["exit"] = h.year_month.eq(h.termination_date.str[:7])
h["vol"] = h.exit & h.leaver_type.eq("Voluntary")
h["hc"] = h.headcount_flag.astype(int)
assert (
    h.exit.sum() == e.termination_date.notna().sum()
    and h.vol.sum() == e.leaver_type.eq("Voluntary").sum()
)
assert h.loc[h.exit, "employee_id"].is_unique
print(
    "exits, vol, exits at month end, employee-months",
    h.exit.sum(),
    h.vol.sum(),
    (h.exit & h.headcount_flag).sum(),
    h.hc.sum(),
)
h["group"] = h.site_type.replace(
    {"Distribution Centre": "Control", "Contact Centre": "Control"}
)
pre, post = "Pre-Reset", "Post-Reset"
z = h[h.reset_period.isin([pre, post])]


def rate(x, cols):
    m = x.groupby(cols)[["vol", "hc"]].sum()
    m["annual_pct"] = 1200 * m.vol / m.hc
    return m


st = h[h.group == "Store"].sort_values("month_end_date")
after = st[st.reset_period == post]


def save(name, t):
    t.to_csv(out / (name + ".csv"))
    print(name, t.head(8))


groups = rate(z, ["group", "reset_period"])
save("periods", groups)


def contrast(df, period):
    t = rate(df, ["group", period])
    ix = [("Store", 1), ("Store", 0), ("Control", 1), ("Control", 0)]
    v = t.loc[ix, "vol"].to_numpy()
    y = t.loc[ix, "annual_pct"].to_numpy()
    from math import erfc, log, sqrt, exp

    ratio = y[0] * y[3] / y[1] / y[2]
    se = sqrt(sum(1 / v))
    return [
        ratio,
        ratio * exp(-1.96 * se),
        ratio * exp(1.96 * se),
        erfc(abs(log(ratio)) / se / sqrt(2)),
    ]


tests = {"Reset": contrast(z, z.reset_period.eq(post).astype(int))}
before = z[z.reset_period == pre]
for date in ["2024-06", "2024-09", "2024-12"]:
    tests[date] = contrast(before, (before.year_month >= date).astype(int))
save("contrasts", pd.DataFrame(tests, index=["ratio", "low", "high", "p"]).T)
save("quarters", rate(h, ["quarter_label", "group"]).annual_pct.unstack())
site = rate(z[z.group == "Store"], ["site_code", "reset_period"]).annual_pct.unstack()
site["change"] = site[post] - site[pre]
save("stores", site.sort_values("change"))
print((site.change < 0).sum())
save("age", rate(after, "age_band"))
save(
    "junior",
    after.groupby((after.grade_id == 1) & (after.tenure_months < 12))[
        ["vol", "hc"]
    ].sum(),
)
save("reasons", st[st.vol].groupby(["leaver_reason", "reset_period"]).size().unstack())
first = st.drop_duplicates("employee_id").copy()
first["days"] = (
    pd.to_datetime(first.termination_date) - pd.to_datetime(first.hire_date)
).dt.days
co = first[first.hire_date.between("2024-01-01", "2025-09-30")].copy()
co["left"] = co.days.lt(365) & co.leaver_type.eq("Voluntary")
save("channels", co.groupby("recruitment_source").left.agg(["sum", "size", "mean"]))
new = first[first.hire_date.between("2025-07-01", "2026-06-02") & first.grade_id.eq(1)]
early = new[new.days.le(120) & new.leaver_type.eq("Voluntary")]
print("cohort", len(new), len(early), sum(early.days == 120))
save("early", early.leaver_reason.value_counts())
print(
    "moves",
    sum(
        (st.groupby("employee_id").grade_id.shift() == 1)
        & (st.job_title == "Store Team Leader")
    ),
)
r = r[r.status.isin(["Filled", "Offer Accepted"])].merge(loc).merge(j)
save("fill", r.groupby("job_family").days_to_fill.agg(["median", "size"]))
save(
    "offers",
    r[(r.site_type == "Store") & (r.recruitment_source != "Internal")]
    .groupby("recruitment_source")[["offers", "offers_accepted"]]
    .sum(),
)
u = s.merge(loc).query('site_type=="Store"').copy()
for c in ["q_career", "q_rota_hours"]:
    u[c] = u[c] >= 4
save(
    "survey",
    u.groupby("wave_close_date").agg(
        {"q_career": "mean", "q_rota_hours": "mean", "response_id": "size"}
    ),
)
w = (
    u[u.wave_close_date == "2025-10-31"]
    .groupby("site_code")
    .q_career.agg(["mean", "size"])
    .query("size>=10")
)
w["turnover"] = rate(st[st.month_end_date > "2025-10-31"], "site_code").annual_pct
save("association", w)
print("correlation", len(w), w["mean"].corr(w.turnover))
a = a.merge(loc)
a["season"] = pd.to_datetime(a.start_date).dt.quarter
h["season"] = pd.to_datetime(h.month_end_date).dt.quarter
for key in [["site_type", "shift"], "season"]:
    t = pd.concat(
        [
            a.groupby(key).working_days_lost.sum(),
            h.groupby(key).available_working_days.sum(),
        ],
        axis=1,
    )
    t["pct"] = 100 * t.working_days_lost / t.available_working_days
    save("absence" if type(key) == list else "season", t)
pay = h[(h.month_end_date == "2026-04-30") & h.headcount_flag].copy()
for key in ["grade_code", "shift", "company"]:
    pay["company"] = "All"
    save(
        key, pay.groupby([key, "gender"]).hourly_rate.agg(["median", "size"]).unstack()
    )
g1 = pay[(pay.grade_id == 1) & (pay.group == "Store")]
save(
    "tenure",
    g1.groupby(
        pd.cut(g1.tenure_months, [-1, 11, 35, 59, 9999]), observed=True
    ).hourly_rate.agg(["median", "size"]),
)
assert (len(new), len(early), len(co), len(w), len(g1)) == (456, 104, 1407, 55, 1388)
assert (site.change < 0).sum() == 50 and early.leaver_reason.eq(
    "Career Progression"
).sum() == 41
assert (
    sum(
        (st.groupby("employee_id").grade_id.shift() == 1)
        & (st.job_title == "Store Team Leader")
    )
    == 46
)
assert round(tests["Reset"][0], 3) == 0.617
assert after.vol.sum() == 551 and after.hc.sum() == 27068


def export_evidence():
    """Produce the model and diagnostic tables alongside the descriptive exports."""
    from evidence import reset_models, workload, service_months, retention_checks

    models = reset_models(z)
    save("policy_models", models)
    save("workload", workload(st, r, models.loc["All voluntary exits", "rate_ratio"]))
    save("service_months", service_months(first))
    intervals, checks = retention_checks(st, co, w)
    save("channel_intervals", intervals)
    save("retention_checks", checks)


if __name__ == "__main__":
    export_evidence()
