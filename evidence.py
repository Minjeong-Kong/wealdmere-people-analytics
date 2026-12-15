"""Supplement the headline tables with estimates, sensitivity checks and operational scenarios."""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.api import families
from scipy.stats import norm, pearsonr
from statsmodels.stats.proportion import proportion_confint


def fit_reset(panel, outcome, label):
    """Poisson DiD. Site effects absorb baseline differences, month effects common shocks."""
    if (panel.hc <= 0).any():
        raise ValueError("Exposure must be positive in each observed site-month")
    model = smf.glm(
        f"{outcome} ~ C(location_id) + C(month_end_date) + treated_after",
        data=panel,
        offset=np.log(panel.hc),
        family=families.Poisson(),
    )
    result = model.fit(cov_type="cluster", cov_kwds={"groups": panel.location_id})
    if not result.converged:
        raise RuntimeError(label)
    b = result.params["treated_after"]
    se = result.bse["treated_after"]
    return dict(
        specification=label,
        site_months=len(panel),
        sites=panel.location_id.nunique(),
        rate_ratio=np.exp(b),
        low=np.exp(b - 1.96 * se),
        high=np.exp(b + 1.96 * se),
        p_value=2 * norm.sf(abs(b / se)),
    )


def reset_models(frame):
    """Rollout quarter already excluded by the caller. Exclude head office explicitly."""
    frame = frame.loc[frame.group != "Head Office"].copy()
    frame["pay_hours"] = frame.vol & frame.leaver_reason.isin(
        ["Pay", "Hours and Scheduling"]
    )
    frame["remaining"] = frame.vol & ~frame.pay_hours
    panel = frame.groupby(
        ["location_id", "site_type", "month_end_date"], as_index=False
    )[["vol", "hc", "pay_hours", "remaining"]].sum()
    panel["treated_after"] = (
        (panel.site_type == "Store") & (panel.month_end_date >= "2025-07")
    ).astype(int)
    results = [fit_reset(panel, "vol", "All voluntary exits")]
    for outcome in ["pay_hours", "remaining"]:
        results.append(fit_reset(panel, outcome, outcome))
    for site in ["Contact Centre", "Distribution Centre"]:
        subset = panel[panel.site_type.isin(["Store", site])]
        results.append(fit_reset(subset, "vol", "Comparison only: " + site))
    for cutoff in ["2024-06", "2024-09", "2024-12"]:
        placebo = panel[panel.month_end_date < "2025-04"].copy()
        placebo["treated_after"] = (
            (placebo.site_type == "Store") & (placebo.month_end_date >= cutoff)
        ).astype(int)
        results.append(fit_reset(placebo, "vol", "Placebo " + cutoff))
    return pd.DataFrame(results).set_index("specification")


def workload(stores, vacancies, ratio):
    """Use observed exits and an explicit replacement assumption. No cost savings inferred."""
    s = stores[stores.reset_period.isin(["Pre-Reset", "Post-Reset"])].copy()
    s["pay_hours"] = s.vol & s.leaver_reason.isin(["Pay", "Hours and Scheduling"])
    t = s.groupby("reset_period")[["vol", "pay_hours", "hc"]].sum()
    rates = t[["vol", "pay_hours"]].div(t.hc, axis=0) * 1200
    fall = rates.loc["Pre-Reset"] - rates.loc["Post-Reset"]
    observed = t.loc["Post-Reset", "vol"]
    implied = observed / ratio - observed
    external = vacancies[
        (vacancies.site_type == "Store") & (vacancies.recruitment_source != "Internal")
    ]
    return pd.DataFrame(
        [
            dict(
                replacement_share=share,
                decline_fraction_pay_hours=fall.pay_hours / fall.vol,
                observed_exits=observed,
                model_implied_difference=implied,
                replacements=implied * share,
                interviews=implied * share * external.interviewed.mean(),
                applications=implied * share * external.applications.mean(),
            )
            for share in [0.5, 0.75, 1]
        ]
    ).set_index("replacement_share")


def service_months(starters):
    """Conditional risk by 30-day window for cohorts with sufficient potential follow-up."""
    hires = starters[
        (starters.grade_id == 1) & (starters.hire_date >= "2024-01-01")
    ].copy()
    observed = (
        pd.to_datetime(hires.termination_date.fillna("2026-09-30"))
        - pd.to_datetime(hires.hire_date)
    ).dt.days
    rows = []
    for month in range(1, 19):
        start, end = 30 * (month - 1), 30 * month
        follow_up = (
            pd.Timestamp("2026-09-30") - pd.to_datetime(hires.hire_date)
        ).dt.days
        eligible = (observed >= start) & (follow_up >= end - 1)
        exits = eligible & (observed < end) & hires.leaver_type.eq("Voluntary")
        rows.append(
            [month, int(eligible.sum()), int(exits.sum()), exits.sum() / eligible.sum()]
        )
    return pd.DataFrame(
        rows, columns=["month", "eligible", "resignations", "conditional_rate"]
    ).set_index("month")


def retention_checks(stores, cohort, survey):
    """Use one row per hire for the channel comparison and one row per eligible store for correlation."""
    channels = cohort.groupby("recruitment_source").left.agg(["sum", "size", "mean"])
    channels["low"], channels["high"] = proportion_confint(
        channels["sum"], channels["size"], method="wilson"
    )
    moves = (
        (stores.groupby("employee_id").grade_id.shift() == 1)
        & stores.job_title.eq("Store Team Leader")
    ).sum()
    exposure = stores.loc[stores.grade_id == 1, "hc"].sum()
    corr = pearsonr(survey["mean"], survey.turnover)
    return channels, pd.Series(
        dict(
            stores=len(survey),
            pearson_r=corr.statistic,
            correlation_low=corr.confidence_interval().low,
            correlation_high=corr.confidence_interval().high,
            moves=moves,
            g1_staff_months=exposure,
            annualised_move_rate=12 * moves / exposure,
        ),
        name="value",
    )
