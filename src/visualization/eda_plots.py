"""
Visualization functions for exploratory data analysis of the ECV 2025 dataset.
Each function returns (fig, ax) so the caller can save or display as needed.
"""

import matplotlib.pyplot as plt
import seaborn as sns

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


