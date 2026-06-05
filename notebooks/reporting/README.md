# `notebooks/reporting/` — Final Reports and Analysis

This folder contains the deliverable notebooks for the Scientific Computing Lab 3 project.
Notebooks here document results; they import all logic from `src/`.

---

## Notebooks

| Notebook | Description |
|---|---|
| `02_clustering_results.ipynb` | Full K-Means pipeline — sweep k ∈ {2..8}, optimal k selection, PCA 2D, cluster profiles, ARI validation. Exports figures and tables to `results/`. |
| `03_complexity_optimization.ipynb` | Timing benchmark comparing `run_kmeans_sweep_unoptimized`, `run_kmeans_sweep`, and `run_kmeans_sweep_optimized` (Lab 3 — Item 4). |

---

## `02_clustering_results.ipynb` — Sections

| Section | Content |
|---|---|
| 1. Data Pipeline | Load, merge, recode and scale the three ECV modules |
| 2. Clustering Universe | Filter to frequent internet users (~166 000); StandardScaler applied |
| 3. K-Means Sweep | Inertia, Silhouette, DBI for k ∈ {2..8}; optimal k=3 |
| 4. Final Model | Fit K-Means k=3; cluster sizes (sample and population-weighted) |
| 5. PCA 2D Projection | 2-component PCA; PC1+PC2 explain 74.7% of variance |
| 6. Feature Distribution | Boxplots per cluster for the 5 TIC features |
| 7. Cluster Centroids | Centroids in original (unscaled) units |
| 8. Socioeducational Profiles | Weighted distributions by education, zone, sex, ethnicity, age |
| 9. ARI Validation | ARI vs. 5 external labels; strongest: `nivel_educativo_grupo` (0.14) |
| 10. Summary | Key metrics and cluster labels |

### Key results

| Metric | Value |
|---|---|
| Optimal k | 3 |
| Silhouette Score | 0.4368 |
| Davies-Bouldin Index | 0.9306 |
| Strongest ARI label | `nivel_educativo_grupo` (0.1397) |

### Cluster labels

| Cluster | Label | Size (sample) |
|---|---|---|
| 0 | Usuarios avanzados | 38 975 (23.5%) |
| 1 | Usuarios funcionales | 96 686 (58.2%) |
| 2 | Usuarios básicos | 30 354 (18.3%) |

### Exported files

| File | Type |
|---|---|
| `results/figures/elbow_curve.png` | Elbow curve |
| `results/figures/silhouette_curve.png` | Silhouette Score vs. k |
| `results/figures/dbi_curve.png` | Davies-Bouldin Index vs. k |
| `results/figures/pca_clusters.png` | PCA 2D projection |
| `results/figures/cluster_boxplots.png` | Feature distribution by cluster |
| `results/tables/sweep_metrics.csv` | Inertia, Silhouette, DBI per k |
| `results/tables/cluster_sizes.csv` | Sample and population counts |
| `results/tables/centroids_original_scale.csv` | Centroids in original units |
| `results/tables/ari_matrix.csv` | ARI vs. external labels |

---

Complexity analysis notebooks are located alongside their respective modules in `src/`:

| Notebook | Location | Description |
|---|---|---|
| `complexity_analysis.ipynb` | `src/preprocessing/` | O(n) analysis for loader, cleaner, features |
| `complexity_analysis.ipynb` | `src/analysis/` | O(n) analysis for clustering, statistical tests |
| `complexity_analysis.ipynb` | `src/visualization/` | O(n) analysis for eda_plots, cluster_plots |
