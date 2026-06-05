"""
Visualization functions for the K-Means clustering results on ECV 2025.
Each function returns (fig, ax) so the caller can save or display.
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA


def plot_elbow_curve(k_range, inertia, title=""):
    """Elbow curve: inertia vs. number of clusters k.

    Args:
        k_range: k values evaluated in the sweep.
        inertia: Inertia values for each k.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(list(k_range), inertia, marker="o", linewidth=2, color="steelblue")
    ax.set_xlabel("Number of clusters k")
    ax.set_ylabel("Inertia (within-cluster sum of squares)")
    ax.set_title(title or "Elbow Curve")
    ax.set_xticks(list(k_range))
    fig.tight_layout()
    return fig, ax


def plot_silhouette_curve(k_range, scores, title=""):
    """Silhouette Score vs. number of clusters k. Vertical dashed line marks the best k.

    Args:
        k_range: k values evaluated.
        scores: Silhouette scores for each k.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(list(k_range), scores, marker="o", linewidth=2, color="darkorange")
    ax.set_xlabel("Number of clusters k")
    ax.set_ylabel("Silhouette Score")
    ax.set_title(title or "Silhouette Score vs. k")
    ax.set_xticks(list(k_range))
    best_k = list(k_range)[int(np.argmax(scores))]
    ax.axvline(x=best_k, color="gray", linestyle="--", linewidth=1, alpha=0.7)
    fig.tight_layout()
    return fig, ax


def plot_dbi_curve(k_range, dbi_scores, title=""):
    """Davies-Bouldin Index vs. k. Lower DBI means better-separated clusters.

    Args:
        k_range: k values evaluated.
        dbi_scores: DBI values for each k.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(list(k_range), dbi_scores, marker="o", linewidth=2, color="seagreen")
    ax.set_xlabel("Number of clusters k")
    ax.set_ylabel("Davies-Bouldin Index")
    ax.set_title(title or "Davies-Bouldin Index vs. k")
    ax.set_xticks(list(k_range))
    best_k = list(k_range)[int(np.argmin(dbi_scores))]
    ax.axvline(x=best_k, color="gray", linestyle="--", linewidth=1, alpha=0.7)
    fig.tight_layout()
    return fig, ax


def plot_pca_clusters(X_scaled, labels, title=""):
    """2D PCA projection of the scaled data, colored by cluster assignment.

    Args:
        X_scaled: Scaled feature matrix, shape (n_samples, n_features).
        labels: Integer cluster labels, length n_samples.
        title: Optional plot title.

    Returns:
        Tuple (fig, ax).
    """
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_scaled)
    var_explained = pca.explained_variance_ratio_ * 100

    labels = np.asarray(labels)
    unique_labels = np.unique(labels)
    palette = sns.color_palette("tab10", n_colors=len(unique_labels))

    fig, ax = plt.subplots(figsize=(8, 6))
    for label, color in zip(unique_labels, palette):
        mask = labels == label
        ax.scatter(coords[mask, 0], coords[mask, 1],
                   c=[color], label=f"Cluster {label}",
                   alpha=0.4, s=10, linewidths=0)

    ax.set_xlabel(f"PC1 ({var_explained[0]:.1f}% variance)")
    ax.set_ylabel(f"PC2 ({var_explained[1]:.1f}% variance)")
    ax.set_title(title or "PCA 2D Projection — Clusters")
    ax.legend(markerscale=3, title="Cluster")
    fig.tight_layout()
    return fig, ax


def plot_cluster_boxplots(df, feature_cols, cluster_col, title=""):
    """One boxplot per feature showing how its distribution differs across clusters.

    Args:
        df: DataFrame with feature_cols and cluster_col.
        feature_cols: Numeric columns to plot (one subplot each).
        cluster_col: Integer cluster label column.
        title: Optional overall figure title.

    Returns:
        Tuple (fig, axes) — the figure and the array of Axes objects.
    """
    n = len(feature_cols)
    ncols = min(3, n)
    nrows = int(np.ceil(n / ncols))

    fig, axes = plt.subplots(nrows=nrows, ncols=ncols,
                             figsize=(5 * ncols, 4 * nrows), squeeze=False)
    axes = axes.flatten()

    for i, col in enumerate(feature_cols):
        sns.boxplot(data=df, x=cluster_col, y=col,
                    palette="tab10", ax=axes[i])
        axes[i].set_title(col)
        axes[i].set_xlabel("Cluster")
        axes[i].set_ylabel("")

    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)

    fig.suptitle(title or "Feature Distribution by Cluster", y=1.01)
    fig.tight_layout()
    return fig, axes


