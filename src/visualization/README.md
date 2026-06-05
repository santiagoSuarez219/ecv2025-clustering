# `src/visualization/` — Visualization Functions

This module provides display functions for EDA and clustering results.
Every function returns a matplotlib `Figure` (and `Axes` or `PairGrid`);
the caller is responsible for saving or displaying the figure.

---

## Module files

| File | Responsibility |
|---|---|
| `eda_plots.py` | EDA: boxplots by group, correlation heatmap, scatterplot |
| `cluster_plots.py` | Clustering: elbow/silhouette/DBI curves, PCA 2D, boxplots |
| `complexity_analysis.ipynb` | O(n) complexity analysis |

---

## `eda_plots.py` — Function catalogue

### `plot_boxplot_by_group(df, col, group_col, title="")` → (fig, ax)
Boxplot of a continuous variable grouped by a categorical column.
Respects `Categorical` ordering on the x-axis.  
**Complexity:** O(n log n) — per-group sort.

### `plot_correlation_heatmap(df, cols, title="")` → (fig, ax)
Pearson correlation heatmap for selected columns, annotated with r values.  
**Complexity:** O(n·d²) — full correlation matrix.

### `plot_scatterplot(df, x, y, hue=None, title="")` → (fig, ax)
Scatterplot of two numeric variables, optionally coloured by group.  
**Complexity:** O(n).

---

## `cluster_plots.py` — Function catalogue

### `plot_elbow_curve(k_range, inertia, title="")` → (fig, ax)
Inertia vs. k (elbow curve). Input: lists/arrays from `run_kmeans_sweep`.  
**Complexity:** O(k).

### `plot_silhouette_curve(k_range, scores, title="")` → (fig, ax)
Silhouette Score vs. k. Adds a vertical line at the optimal k.  
**Complexity:** O(k).

### `plot_dbi_curve(k_range, dbi_scores, title="")` → (fig, ax)
Davies-Bouldin Index vs. k. Adds a vertical line at the minimum DBI.  
**Complexity:** O(k).

### `plot_pca_clusters(X_scaled, labels, title="")` → (fig, ax)
Projects the data onto the first two PCA components and colours by cluster.
PCA is computed internally; axes are labelled with % variance explained.  
**Complexity:** O(n·d) — randomised PCA.

### `plot_cluster_boxplots(df, feature_cols, cluster_col, title="")` → (fig, axes)
One boxplot per feature showing its distribution across clusters.
Layout: max 3 columns, extra subplots hidden automatically.  
**Complexity:** O(f·n log n).

---

## Usage example

```python
from src.visualization.eda_plots import plot_boxplot_by_group, plot_correlation_heatmap
from src.visualization.cluster_plots import plot_pca_clusters, plot_cluster_boxplots

# EDA
fig, ax = plot_correlation_heatmap(df, cols=tic_cols,
                                   title='TIC feature correlations')
fig.savefig('results/figures/heatmap_tic_correlation.png', dpi=150)

# Clustering
fig, ax = plot_pca_clusters(X_scaled, km_labels, title=f'K-Means k={k_opt}')
fig.savefig('results/figures/pca_clusters.png', dpi=150)
```

---

## Complexity summary

| Function | Time |
|---|---|
| `plot_boxplot_by_group` | O(n log n) | 
| `plot_correlation_heatmap` | O(n·d²) | 
| `plot_scatterplot` | O(n) | 
| `plot_elbow/silhouette/dbi_curve` | O(k) | 
| `plot_pca_clusters` | O(n·d) | 
| `plot_cluster_boxplots` | O(f·n log n) | 

Full line-by-line analysis: `complexity_analysis.ipynb` in this folder.
