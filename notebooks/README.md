# `notebooks/` — Jupyter Notebooks

This directory contains the Jupyter notebooks for the ECV 2025 Digital Clustering project.
Notebooks are intended to **explain and visualise results**; all algorithm logic lives in `src/`.

---

## Structure

| Folder | Purpose |
|---|---|
| `exploration/` | Interactive EDA — data profiling, distributions, correlations |
| `reporting/` | Final deliverables — clustering results, ARI validation, timing benchmark |

---

## Notebooks at a glance

| Notebook | Folder | Description |
|---|---|---|
| `01_eda_ecv2025.ipynb` | `exploration/` | Exploratory data analysis of the ECV 2025 dataset |
| `02_clustering_results.ipynb` | `reporting/` | K-Means pipeline — sweep k ∈ {2..8}, optimal k=3, PCA 2D, cluster profiles, ARI validation |
| `03_complexity_optimization.ipynb` | `reporting/` | Timing benchmark — unoptimized vs. standard vs. optimized K-Means sweep (Lab 3 — Item 4) |

---

## `exploration/01_eda_ecv2025.ipynb` — Sections

| Section | Content |
|---|---|
| 0. Environment Setup | Imports from `src/`, path resolution |
| 1. Dataset Description | Source, modules, merge keys, guiding research question |
| 2. Data Loading & Preprocessing | Load, merge, recode, build feature matrix |
| 3. Dataset Overview | Variable types, descriptive statistics for the 5 TIC features |
| 4. Visualisations | 4 plots with interpretation: urban/rural gap, education level, correlation heatmap, sex |
| 5. Outlier Analysis | IQR-based counts per feature; no winsorisation applied |
| 6. Summary and Conclusions | Key EDA findings informing the clustering strategy |

---

## `reporting/02_clustering_results.ipynb` — Sections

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
| 10. Summary | Key metrics, cluster labels, exported files |

---

## How to run

```bash
# Install dependencies first
pip install -r requirements.txt

# Launch Jupyter from the project root so src/ is importable
jupyter notebook
```

All notebooks import from `src/` using relative paths from the project root.
Run them from the repository root, not from within the `notebooks/` directory.
