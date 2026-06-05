"""
Visualization functions for exploratory data analysis of the ECV 2025 dataset.
Each function returns (fig, ax) so the caller can save or display as needed.
"""

import matplotlib.pyplot as plt
import seaborn as sns

def plot_distribution(df, col, title=""):
    """Histogram with KDE overlay for a numeric column.

    Args:
        df: DataFrame with the column to plot.
        col: Numeric column name.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(data=df, x=col, kde=True, ax=ax)
    ax.set_xlabel(col)
    ax.set_ylabel("Count")
    ax.set_title(title or f"Distribution of {col}")
    fig.tight_layout()
    return fig, ax


def plot_boxplot_by_group(df, col, group_col, title=""):
    """Boxplot of a numeric column, split by a categorical grouping variable.

    Args:
        df: DataFrame with both columns.
        col: Numeric column for the y-axis.
        group_col: Categorical column for the x-axis grouping.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(9, 5))

    order = None
    if hasattr(df[group_col], "cat"):
        order = list(df[group_col].cat.categories)

    sns.boxplot(data=df, x=group_col, y=col, order=order,
                palette="tab10", ax=ax)
    ax.set_xlabel(group_col)
    ax.set_ylabel(col)
    ax.set_title(title or f"{col} by {group_col}")
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    return fig, ax


def plot_correlation_heatmap(df, cols, title=""):
    """Pearson correlation heatmap for a set of numeric columns.

    Args:
        df: DataFrame with all columns in cols.
        cols: List of numeric column names to include.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(max(6, len(cols)), max(5, len(cols) - 1)))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
        ax=ax,
    )
    ax.set_title(title or "Correlation Heatmap")
    fig.tight_layout()
    return fig, ax


def plot_pairplot(df, cols, hue=None):
    """Scatterplot matrix for a set of columns, with optional color grouping.

    Args:
        df: DataFrame with the columns to plot (plus hue if given).
        cols: Numeric columns to include.
        hue: Optional grouping column for color coding.

    Returns:
        seaborn PairGrid object.
    """
    if hue is None:
        subset = df[cols].dropna()
    else:
        subset = df[cols + [hue]].dropna()
    grid = sns.pairplot(subset, hue=hue, vars=cols,
                        palette="tab10", diag_kind="kde",
                        plot_kws={"alpha": 0.4, "s": 10})
    return grid


def plot_missing_values(df, top_n=20, title=""):
    """Horizontal bar chart of the top-N columns with the most missing values.

    Args:
        df: DataFrame to check for missing values.
        top_n: How many columns to show (ranked by % missing).
        title: Optional plot title.

    Returns:
        Tuple (fig, ax), or (None, None) if no missing values exist.
    """
    missing_pct = (df.isna().mean() * 100).sort_values(ascending=False)
    missing_pct = missing_pct[missing_pct > 0].head(top_n)

    if missing_pct.empty:
        return None, None

    fig, ax = plt.subplots(figsize=(8, max(4, len(missing_pct) * 0.35)))
    missing_pct.sort_values().plot(kind="barh", ax=ax, color="steelblue")
    ax.set_xlabel("Missing (%)")
    ax.set_ylabel("Column")
    ax.set_title(title or f"Missing Values — Top {len(missing_pct)} columns")
    ax.axvline(x=5, color="red", linestyle="--", linewidth=0.8, alpha=0.7)
    fig.tight_layout()
    return fig, ax


def plot_scatterplot(df, x, y, hue=None, title=""):
    """Scatterplot between two numeric variables, with optional color grouping.

    Args:
        df: DataFrame with columns x, y, and optionally hue.
        x: Column name for the x-axis.
        y: Column name for the y-axis.
        hue: Optional column for color coding by group.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=df, x=x, y=y, hue=hue, palette="tab10",
                    alpha=0.4, s=15, linewidth=0, ax=ax)
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title(title or f"{x} vs {y}")
    if hue is not None:
        ax.legend(title=hue, markerscale=2)
    fig.tight_layout()
    return fig, ax


def plot_countplot(df, col, hue=None, title=""):
    """Bar chart of value counts for a categorical column.

    Args:
        df: DataFrame with col (and optionally hue).
        col: Categorical column to count on the x-axis.
        hue: Optional column to split the bars by group.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(9, 5))

    order = None
    if hasattr(df[col], "cat"):
        order = list(df[col].cat.categories)

    sns.countplot(data=df, x=col, hue=hue, order=order,
                  palette="tab10", ax=ax)
    ax.set_xlabel(col)
    ax.set_ylabel("Count")
    ax.set_title(title or f"Count of {col}")
    ax.tick_params(axis="x", rotation=30)
    if hue is not None:
        ax.legend(title=hue)
    fig.tight_layout()
    return fig, ax
