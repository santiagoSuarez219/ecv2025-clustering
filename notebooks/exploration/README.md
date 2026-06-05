# `notebooks/exploration/` — Exploratory Data Analysis

This folder contains interactive notebooks for exploratory analysis of the ECV 2025 dataset.
Notebooks here are used to understand the data before modelling, not to run production code.

---

## Notebooks

### `01_eda_ecv2025.ipynb`

End-to-end EDA of the three ECV 2025 modules (Household, Education, ICT).
All cells are executed with real ECV 2025 data (~221 000 persons).

**Contents:**

| Section | Description |
|---|---|
| 0. Environment setup | Imports, path resolution, data paths |
| 1. Dataset description | Source, modules, merge keys, guiding research question |
| 2. Data loading & preprocessing | `load_hogar` / `load_educacion` / `load_tic` → `merge_modules` → recoding → `FeatureMatrix` |
| 3. Dataset overview | Shape (221 043 × 239), variable types, descriptive statistics for the 5 TIC clustering features |
| 4. Visualisations | Four boxplots/heatmap: digital skills by zone, by education level, Pearson correlation heatmap, digital skills by sex |
| 5. Outlier analysis | IQR-based counts per TIC feature; boxplots of the full universe |
| 6. Summary and conclusions | Key findings: education strongest stratifier, urban/rural gap, negligible sex effect |

**Key numeric findings (Section 3 — descriptive statistics):**

| Feature | Mean | Median | Std | Range |
|---|---|---|---|---|
| `tic_indice_habilidades_digitales` | 3.02 | 1 | 3.68 | 0–12 |
| `tic_diversidad_dispositivos` | 1.48 | 1 | 0.79 | 1–7 |
| `tic_diversidad_usos_internet` | 4.27 | 3 | 3.09 | 1–20 |
| `tic_frecuencia_uso_internet` | 2.21 | 1 | 1.66 | 1–5 |
| `tic_frecuencia_uso_celular` | 1.27 | 1 | 0.51 | 1–4 |

**Key numeric findings (Section 4 — group comparisons):**

- Urban vs rural: median digital skills 3 vs 1 (IQR ~0–7 vs ~0–4).
- Education gradient: medians ~0 (*ninguno*), ~1 (*primaria*, *secundaria*), ~7 (*superior*).
- Sex: both groups median ~1, IQR ~0–5 — negligible gap.
- Correlations: count features r = 0.54–0.62; frequency ↔ count r ≈ −0.24 to −0.30; frequency ↔ frequency r = 0.58.

**Imports from `src/`:**

```python
from src.preprocessing.loader import load_hogar, load_educacion, load_tic, merge_modules
from src.preprocessing.cleaner import (
    report_missing, recode_zone, recode_education_level,
    recode_age_group, recode_ethnicity
)
from src.preprocessing.features import FeatureMatrix
from src.analysis.clustering import select_clustering_features, _CLUSTERING_FEATURES
from src.visualization.eda_plots import (
    plot_boxplot_by_group, plot_correlation_heatmap, plot_missing_values
)
from src.visualization.cluster_plots import plot_cluster_boxplots
```

---

## How to run

```bash
# From the project root
jupyter notebook notebooks/exploration/01_eda_ecv2025.ipynb
```

Run from the repository root so that `src/` is importable.
Raw CSVs must be present in `data/raw/` before executing.
