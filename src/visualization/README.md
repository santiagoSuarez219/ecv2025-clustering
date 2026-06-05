# `src/visualization/` — Visualization Functions

This module provides display functions for EDA and clustering results.
Every function returns a matplotlib `Figure` (and `Axes` or `PairGrid`);
the caller is responsible for saving or displaying the figure.

---

## Module files

| File | Responsibility |
|---|---|
| `eda_plots.py` | EDA: distributions, boxplots, heatmap, KDE, pairplot, missing values |
| `cluster_plots.py` | Clustering: elbow/silhouette/DBI curves, PCA 2D, boxplots |
| `complexity_analysis.ipynb` | O(n) complexity analysis |

---

## `eda_plots.py` — Function catalogue

### `plot_distribution(df, col, title="")` → (fig, ax)
Histogram with KDE overlay for a numeric column.  
**Complexity:** O(n log n) — KDE via FFT.

### `plot_boxplot_by_group(df, col, group_col, title="")` → (fig, ax)
Boxplot of a continuous variable grouped by a categorical column.
Respects `Categorical` ordering on the x-axis.  
**Complexity:** O(n log n) — per-group sort.

### `plot_correlation_heatmap(df, cols, title="")` → (fig, ax)
Pearson correlation heatmap for selected columns, annotated with r values.  
**Complexity:** O(n·d²) — full correlation matrix.

### `plot_pairplot(df, cols, hue=None)` → PairGrid
Scatterplot matrix for selected columns, with optional group colouring.
Subsampling recommended for n > 10 000.  
**Complexity:** O(n·d²).

### `plot_missing_values(df, top_n=20, title="")` → (fig, ax) or (None, None)
Horizontal bar chart of the top-N columns by missing percentage.
Returns `(None, None)` if no missing values are found.  
Red dashed line marks the 5% threshold.  
**Complexity:** O(n·d).

### `plot_scatterplot(df, x, y, hue=None, title="")` → (fig, ax)
Scatterplot of two numeric variables, optionally coloured by group.  
**Complexity:** O(n).

### `plot_countplot(df, col, hue=None, title="")` → (fig, ax)
Bar chart of value counts for a categorical column.
Respects `Categorical` ordering. Supports a `hue` split.  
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
| `plot_distribution` | O(n log n) | 
| `plot_boxplot_by_group` | O(n log n) | 
| `plot_correlation_heatmap` | O(n·d²) | 
| `plot_pairplot` | O(n·d²) | 
| `plot_missing_values` | O(n·d) | 
| `plot_scatterplot` | O(n) | 
| `plot_countplot` | O(n) | 
| `plot_elbow/silhouette/dbi_curve` | O(k) | 
| `plot_pca_clusters` | O(n·d) | 
| `plot_cluster_boxplots` | O(f·n log n) | 

Full line-by-line analysis: `complexity_analysis.ipynb` in this folder.
