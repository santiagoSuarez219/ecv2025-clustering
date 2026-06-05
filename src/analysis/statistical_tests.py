"""
Hypothesis tests for comparing TIC features across socioeducational groups.
Includes Welch's t-test, one-way ANOVA, Tukey HSD post-hoc, and Fisher ratio.
"""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd


def ttest_two_groups(df, feature_col, group_col, group_a, group_b):
    """Compare two groups on a numeric feature using Welch's t-test.

    Uses Welch's version (equal_var=False) which doesn't assume equal variances.
    Also computes Cohen's d as a measure of effect size.

    Args:
        df: DataFrame with feature_col and group_col.
        feature_col: Numeric column to compare between groups.
        group_col: Categorical column that defines which group each row belongs to.
        group_a: Label for the first group.
        group_b: Label for the second group.

    Returns:
        Dict with keys: feature, group_a, group_b, n_a, n_b, mean_a, mean_b,
        t_stat, p_value, significant (bool at alpha=0.05), effect_size_d.
    """
    a = df.loc[df[group_col] == group_a, feature_col].dropna().to_numpy()
    b = df.loc[df[group_col] == group_b, feature_col].dropna().to_numpy()

    t_stat, p_value = stats.ttest_ind(a, b, equal_var=False)

    pooled_std = np.sqrt((a.std(ddof=1) ** 2 + b.std(ddof=1) ** 2) / 2)
    cohen_d = (a.mean() - b.mean()) / pooled_std if pooled_std > 0 else 0.0

    return {
        "feature":      feature_col,
        "group_a":      group_a,
        "group_b":      group_b,
        "n_a":          len(a),
        "n_b":          len(b),
        "mean_a":       round(float(a.mean()), 4),
        "mean_b":       round(float(b.mean()), 4),
        "t_stat":       round(float(t_stat), 4),
        "p_value":      round(float(p_value), 6),
        "significant":  bool(p_value < 0.05),
        "effect_size_d": round(float(cohen_d), 4),
    }


def anova_one_way(df, feature_col, group_col):
    """One-way ANOVA to test whether group means differ on a numeric feature.

    Also computes eta squared as an effect size (proportion of variance explained
    by group membership).

    Args:
        df: DataFrame with feature_col and group_col.
        feature_col: Numeric column to compare across groups.
        group_col: Categorical column defining the groups.

    Returns:
        Dict with keys: feature, group_col, groups, n_groups, f_stat, p_value,
        significant (bool at alpha=0.05), eta_squared.
    """
    groups = [
        grp[feature_col].dropna().to_numpy()
        for _, grp in df.groupby(group_col)
        if grp[feature_col].notna().sum() > 1
    ]
    group_labels = [
        name
        for name, grp in df.groupby(group_col)
        if grp[feature_col].notna().sum() > 1
    ]

    f_stat, p_value = stats.f_oneway(*groups)

    grand_mean = np.concatenate(groups).mean()
    ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in groups)
    ss_total   = sum(((v - grand_mean) ** 2) for g in groups for v in g)
    eta_sq = ss_between / ss_total if ss_total > 0 else 0.0

    return {
        "feature":      feature_col,
        "group_col":    group_col,
        "groups":       group_labels,
        "n_groups":     len(groups),
        "f_stat":       round(float(f_stat), 4),
        "p_value":      round(float(p_value), 6),
        "significant":  bool(p_value < 0.05),
        "eta_squared":  round(float(eta_sq), 4),
    }


def tukey_hsd(df, feature_col, group_col):
    """Tukey HSD post-hoc test — run this after a significant ANOVA to find which pairs differ.

    Args:
        df: DataFrame with feature_col and group_col.
        feature_col: Numeric column to compare.
        group_col: Categorical column defining the groups.

    Returns:
        DataFrame with one row per pair: group1, group2, meandiff, p_adj,
        lower_ci, upper_ci, reject (bool at familywise alpha=0.05).
    """
    valid = df[[feature_col, group_col]].dropna()
    result = pairwise_tukeyhsd(
        endog=valid[feature_col].to_numpy(),
        groups=valid[group_col].astype(str).to_numpy(),
        alpha=0.05,
    )

    rows = []
    for row in result.summary().data[1:]:
        rows.append({
            "group1":    row[0],
            "group2":    row[1],
            "meandiff":  round(float(row[2]), 4),
            "p_adj":     round(float(row[3]), 6),
            "lower_ci":  round(float(row[4]), 4),
            "upper_ci":  round(float(row[5]), 4),
            "reject":    bool(row[6]),
        })
    return pd.DataFrame(rows)


def fisher_ratio(df, feature_col, group_col):
    """Compute the Fisher ratio (between-group variance / within-group variance).

    A higher ratio means the feature does a better job separating the groups.
    Defined as SS_between / SS_within.

    Args:
        df: DataFrame with feature_col and group_col.
        feature_col: Numeric column to evaluate.
        group_col: Categorical column defining the groups.

    Returns:
        Dict with keys: feature, group_col, n_groups, ss_between, ss_within,
        fisher_ratio (None if SS_within is zero).
    """
    valid = df[[feature_col, group_col]].dropna()
    grand_mean = valid[feature_col].mean()

    groups = [
        grp[feature_col].to_numpy()
        for _, grp in valid.groupby(group_col)
    ]

    ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2 for g in groups)
    ss_within  = sum(((v - g.mean()) ** 2) for g in groups for v in g)

    ratio = (ss_between / ss_within) if ss_within > 0 else None

    return {
        "feature":     feature_col,
        "group_col":   group_col,
        "n_groups":    len(groups),
        "ss_between":  round(float(ss_between), 4),
        "ss_within":   round(float(ss_within), 4),
        "fisher_ratio": round(float(ratio), 4) if ratio is not None else None,
    }


def run_feature_comparison(df, feature_cols, group_col):
    """Run ANOVA and Fisher ratio for a list of features against one grouping variable.

    Useful for quickly seeing which features differ most across groups.

    Args:
        df: DataFrame with all feature_cols and group_col.
        feature_cols: Numeric columns to compare.
        group_col: Categorical column defining the groups.

    Returns:
        DataFrame with columns feature, f_stat, p_value, significant,
        eta_squared, fisher_ratio — sorted by fisher_ratio descending.
    """
    rows = []
    for col in feature_cols:
        anova  = anova_one_way(df, col, group_col)
        fisher = fisher_ratio(df, col, group_col)
        rows.append({
            "feature":      col,
            "f_stat":       anova["f_stat"],
            "p_value":      anova["p_value"],
            "significant":  anova["significant"],
            "eta_squared":  anova["eta_squared"],
            "fisher_ratio": fisher["fisher_ratio"],
        })
    return (
        pd.DataFrame(rows)
        .sort_values("fisher_ratio", ascending=False)
        .reset_index(drop=True)
    )
