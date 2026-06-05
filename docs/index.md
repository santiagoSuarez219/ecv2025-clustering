# ECV 2025 — Digital Clustering Pipeline: Documentation

## Overview

This project implements an unsupervised machine learning pipeline to identify
natural typologies of digital behaviour among Colombians using microdata from
the **Encuesta de Calidad de Vida 2025 (ECV 2025)** published by DANE.

The codebase was developed as the final deliverable for the **Scientific Computing Lab 3**
course (Master in Automation and Industrial Control).

---

## Project structure

```
src/
├── preprocessing/   # Loading, cleaning, feature extraction
├── analysis/        # Clustering, statistical tests
└── visualization/   # EDA and clustering plots

notebooks/
├── exploration/     # Interactive EDA
└── reporting/       # Clustering results, ARI validation, timing benchmark

data/
├── raw/             # Original ECV 2025 CSVs (unchanged)
└── processed/       # Parquet cache of merged and feature-extracted data

results/
├── figures/         # Exported PNG/SVG plots
└── tables/          # Metric CSVs (silhouette, DBI, ARI, centroids)
```

---

## Modules

### `src/preprocessing/`

| File | Responsibility |
|---|---|
| `loader.py` | Load and merge the three ECV 2025 CSV modules |
| `cleaner.py` | Recode categorical variables, impute, scale |
| `features.py` | OOP feature extractors and consolidated feature matrix |

### `src/analysis/`

| File | Responsibility |
|---|---|
| `statistical_tests.py` | t-test, ANOVA, Tukey HSD, Fisher ratio |
| `clustering.py` | K-Means sweep, fit, centroids, cluster profiles, ARI |


### `src/visualization/`

| File | Responsibility |
|---|---|
| `eda_plots.py` | Boxplots by group, correlation heatmap, scatterplot |
| `cluster_plots.py` | Elbow, silhouette, DBI curves, PCA 2D, cluster boxplots |

---

## Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run EDA
jupyter notebook notebooks/exploration/01_eda_ecv2025.ipynb

# 3. Run clustering pipeline
jupyter notebook notebooks/reporting/02_clustering_results.ipynb
```

---

## Key design decisions

- **Clustering restricted to TIC features only:** demographic and educational variables
  serve as external validation labels (ARI), not as clustering inputs. Mixing them would
  create circularity in the validation.
- **Universe: frequent internet users** (`P1084 ∈ {1, 2, 3}`, ~166k persons). Excluding
  non-users prevents the algorithm from trivially separating "has internet / does not".
- **StandardScaler mandatory:** K-Means is distance-based; without scaling,
  `tic_diversidad_usos_internet` (range 0–21) would dominate `tic_diversidad_dispositivos`
  (range 0–8).
- **Parquet caching:** `load_merged_parquet` writes `data/processed/df_merged.parquet`
  on first run; subsequent loads are 3–8× faster than CSV parsing.
