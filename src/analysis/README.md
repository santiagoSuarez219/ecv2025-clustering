# `src/analysis/` — Clustering Pipeline

This module implements the core unsupervised learning pipeline: feature selection,
K-Means clustering, metric computation, cluster profiling, and ARI validation
against external socioeducational labels.

---

## Module files

| File | Responsibility |
|---|---|
| `statistical_tests.py` | t-test, ANOVA, Tukey HSD, Fisher ratio |
| `clustering.py` | K-Means pipeline: feature selection, sweep, fit, profiling, ARI |
| `complexity_analysis.ipynb` | O(n) complexity analysis  |

---

## Pipeline overview

```
FeatureMatrix (221k × 24)
        │
        ▼ select_clustering_features()
Clustering universe (166k × 5 TIC features, scaled)
        │
        ├──▶ run_kmeans_sweep(k_range={2..8})
        │         └── inertia · silhouette · DBI per k
        │
        └──▶ fit_kmeans(k_opt)
                  ├── compute_centroids_original_scale()
                  ├── compute_cluster_profile()
                  └── compute_ari_matrix()
```

---

## `statistical_tests.py` — Functions

### `ttest_two_groups(df, feature_col, group_col, group_a, group_b)` → dict
Welch's independent-samples t-test between two named groups. Returns t-stat, p-value,
group means, sample sizes, and Cohen's d effect size.

### `anova_one_way(df, feature_col, group_col)` → dict
One-way ANOVA for equality of means across all categories of group_col. Returns
F-stat, p-value, significance flag, and eta-squared effect size.

### `tukey_hsd(df, feature_col, group_col)` → DataFrame
Pairwise Tukey HSD post-hoc comparisons (familywise alpha = 0.05). Returns one row
per pair with mean difference, adjusted p-value, 95% CI, and reject flag.

### `fisher_ratio(df, feature_col, group_col)` → dict
Computes SS_between / SS_within for a feature across groups. Higher ratio indicates
better group separability on that feature.

### `run_feature_comparison(df, feature_cols, group_col)` → DataFrame
Convenience wrapper: runs ANOVA and Fisher ratio for every feature in feature_cols
against group_col. Returns a summary DataFrame sorted by Fisher ratio descending.

---

## `clustering.py` — Functions

### `select_clustering_features(df)` → DataFrame
Filters to frequent internet users (`P1084 ∈ {1, 2, 3}`, ~166k persons), inverts
frequency columns so ↑ = more usage, and imputes residual NaN with the column median.
Returns `FEX_C` + 5 clustering features.

**5 features:** `tic_indice_habilidades_digitales` · `tic_diversidad_dispositivos` ·
`tic_diversidad_usos_internet` · `tic_frecuencia_uso_internet_inv` · `tic_frecuencia_uso_celular_inv`

### `run_kmeans_sweep(X_scaled, k_range)` → DataFrame
Trains K-Means for each k and returns a DataFrame with columns
`k`, `inertia`, `silhouette`, `dbi`. Silhouette is computed on a subsample of
10 000 rows for speed (O(n²) → O(n)).

### `run_kmeans_sweep_unoptimized(X_scaled, k_range)` → DataFrame
Baseline version for performance comparison: `n_init=1`, `init='random'`.
Single random restart per k — worst-case convergence. Use only for benchmarking.

### `run_kmeans_sweep_optimized(X_scaled, k_range)` → DataFrame
Optimised version: uses `MiniBatchKMeans` for n > 100 000 (batch_size=10 000,
early stopping tol=1e-3). For n ≤ 100k uses standard KMeans with `k-means++`.
5–15× faster than the unoptimised version at n = 166k.

### `fit_kmeans(X_scaled, k)` → (KMeans, ndarray)
Trains the final K-Means model with the chosen optimal k. Returns the fitted model
and an integer label array of length n.

### `compute_centroids_original_scale(kmeans_model, scaler, feature_cols)` → DataFrame
Inverts `StandardScaler` on the cluster centroids for human-readable interpretation.
Returns a (k × d) DataFrame indexed by cluster id.

### `compute_cluster_profile(df, cluster_col, feature_cols, external_labels)` → dict
Computes the socioeducational profile of each cluster:
- `"feature_means"`: mean TIC feature values per cluster.
- `"label_distributions"`: FEX_C-weighted category proportions per cluster for each
  external label (edu, zona, sexo, etnia, grupo_etario).

### `compute_ari_matrix(cluster_labels, external_label_dict)` → DataFrame
Computes the Adjusted Rand Index between cluster assignments and each external label.
Returns a DataFrame with columns `label`, `n_valid`, `n_categories`, `ari`,
sorted by ARI descending.

---

## Configurable parameters

| Parameter | Location | Default | Effect |
|---|---|---|---|
| `_RANDOM_STATE` | `clustering.py` | 42 | Reproducibility seed |
| `_N_INIT` | `clustering.py` | 10 | K-Means restarts |
| `_SILHOUETTE_SAMPLE` | `clustering.py` | 10 000 | Silhouette sample size |
| `k_range` | caller | `range(2, 9)` | K values to sweep |

---

## Complexity summary

| Function | Time | 
|---|---|---|
| `select_clustering_features` | O(n log n) |
| `run_kmeans_sweep` | O(K·k·i·n·d) | 
| `run_kmeans_sweep_optimized` (n>100k) | O(K·k·i'·B·d) | 
| `fit_kmeans` | O(k·i·n·d) |
| `compute_centroids_original_scale` | O(k·d) | 
| `compute_cluster_profile` | O(L·k·g·n) | 
| `compute_ari_matrix` | O(L·n) | 

Full line-by-line analysis and optimisation benchmarks: `complexity_analysis.ipynb`.
