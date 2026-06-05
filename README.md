# ECV 2025 — Digital Clustering Pipeline

Unsupervised clustering of digital behaviour typologies among Colombians using the
**Encuesta Nacional de Calidad de Vida (ECV) 2025** produced by DANE.

**Course:** Scientific Computing — Lab 3  
**Algorithm:** K-Means  
**Dataset:** ~221 000 persons · 5 ICT features · Colombia 2025

---

## Theoretical Background

### Digital Divide in Colombia

The digital divide refers to the gap between people who have access to technology and the skills to use it, and those who don't. In Colombia, DANE has documented clear differences in technology access between urban and rural areas and between people with different levels of education. The ECV 2025 survey is the main tool used by DANE to measure these gaps at the national level (DANE, 2025). The goal of this project is to go beyond simple access metrics and find natural groups based on how people actually use the internet.

### K-Means Clustering

K-Means is one of the most common clustering methods. It groups n data points into k clusters by minimizing the total within-cluster distance, known as inertia. The algorithm repeats two steps until it converges: assign each point to the nearest centroid, then update each centroid as the average of its points. The time complexity is O(k · i · n · d), where i is the number of iterations, n is the number of samples, and d is the number of features. To select the right k, we used the elbow method (plotting inertia vs. k) together with the Silhouette Score.

### Silhouette Score

The Silhouette Score measures how well each data point fits in its assigned cluster compared to neighboring clusters. For a point i:

```
s(i) = (b(i) − a(i)) / max(a(i), b(i))
```

where a(i) is the average distance to other points in the same cluster and b(i) is the average distance to points in the nearest other cluster. The score goes from -1 to +1, where higher values indicate better-defined clusters. Computing this for all pairs is O(n²·d), which was too slow for 166k rows, so we used a sample of 10,000 points.

### Adjusted Rand Index (ARI)

The ARI measures how much two different groupings of the same data agree, correcting for random chance. An ARI of 1 means perfect agreement and 0 means agreement no better than random. In this project we use it to check how much the cluster assignments match external variables like education level or urban/rural zone — essentially asking whether the clusters reflect real social differences.

---

## Methodology

```
data/raw/ (CSV)
    │
    ▼ src/preprocessing/loader.py
Merged DataFrame (221 043 persons × 239 vars)
    │
    ▼ src/preprocessing/cleaner.py
Recoded + scaled DataFrame
    │
    ▼ src/preprocessing/features.py
Feature Matrix (221 043 × 24 cols: hh_ + edu_ + tic_)
    │
    ▼ src/analysis/clustering.select_clustering_features()
Clustering universe (166 000 frequent internet users × 5 TIC features)
    │
    ├─▶ notebooks/exploration/01_eda_ecv2025.ipynb  (EDA)
    │
    ▼ src/analysis/clustering.run_kmeans_sweep()
K-Means sweep k ∈ {2..8} → select k_opt via Silhouette + elbow
    │
    └─▶ src/analysis/clustering.fit_kmeans()           (K-Means final)
    │
    ▼ src/analysis/clustering.compute_cluster_profile()
Socioeducational profiles + ARI validation
    │
    ▼ src/visualization/cluster_plots.py
PCA 2D · boxplots by cluster · scatterplots
    │
    ▼ src/*/complexity_analysis.ipynb
Complexity O(n) analysis per module
```

---

## Results Summary

The pipeline identifies **k = 3 natural typologies** of digital behaviour among 166 015 Colombian frequent internet users (Silhouette = 0.4368, DBI = 0.9306):

| Cluster | Label | Digital skills (centroid) | Devices (centroid) | Internet uses (centroid) |
|---|---|---|---|---|
| 0 | Usuarios avanzados | 8.27 | 2.45 | 7.99 |
| 1 | Usuarios funcionales | 1.47 | 1.16 | 3.35 |
| 2 | Usuarios básicos | 1.28 | 1.25 | 2.45 |

**Socioeducational composition:**

| Cluster | % superior education | % urban |
|---|---|---|
| 0 — Avanzados | 72.2% | 94.9% |
| 1 — Funcionales | 15.6% | 84.8% |
| 2 — Básicos | 8.2% | 73.2% |

**ARI validation** (sorted by alignment):

| External label | ARI |
|---|---|
| `nivel_educativo_grupo` | **0.1397** |
| `grupo_etario` | 0.0618 |
| `zona_establecimiento` | 0.0211 |
| `etnia_grupo` | 0.0203 |
| `sexo` | 0.0001 |

Education level is the dominant correlate of cluster membership. Sex has effectively zero ARI, confirming that gender is not a driver of digital stratification in Colombia.

---

## Discussion

The three clusters seem to reflect what we already know about digital access in Colombia. Cluster 0 (advanced users) is mostly made up of people with university education (72.2%) and urban residents (94.9%). On the other side, Cluster 2 (basic users) has a noticeably higher share of people with only primary education and a higher proportion living in rural areas (26.8%). This pattern is consistent with the general idea that education and urban infrastructure tend to go together and both affect how people use technology.

The Silhouette Score of 0.44 is moderate, which means the clusters are somewhat well-defined but with considerable overlap between them. This is not surprising for social survey data, where the differences between groups are gradual rather than sharp.

Looking at the ARI values, education level shows the strongest alignment with cluster membership (ARI = 0.14), considerably higher than urban/rural zone (0.02) or gender (≈0). This suggests that digital behavior patterns are more strongly linked to education than to geography. The near-zero ARI for gender was an interesting finding — it indicates that the digital divide in Colombia does not appear to follow gender lines, at least in terms of internet usage patterns.

Age group also showed some alignment (ARI = 0.06), which might indicate that younger people engage with technology differently from older people even at similar education levels. This would be an interesting angle to explore further.

On the computational side, the empirical benchmark shows that the crossover between the unoptimized and optimized variants occurs between n = 100,000 and n = 250,000 rows. At the actual dataset size of 166k, the speedup is marginal. The optimization becomes clearly beneficial beyond that threshold — at n = 1,000,000 the optimized variant is 2× faster — with almost no change in the metric values. This confirms that switching to MiniBatchKMeans is worth applying for datasets substantially larger than 166k rows.

---

## Conclusions

1. The pipeline identified three groups of internet users with clearly different digital profiles. The first group has strong digital skills, uses multiple devices, and does a wide variety of things online. The second uses the internet regularly but with more limited skills and fewer activities. The third group barely uses the internet and shows very low digital engagement overall.
2. Education level appears to be the strongest predictor of cluster membership (ARI = 0.14). The share of university-educated people goes from 8.2% in the basic cluster up to 72.2% in the advanced cluster, which shows a clear relationship between formal education and digital engagement.
3. Urban/rural location is also reflected in the clusters — rural users are more concentrated in the basic cluster — but the overall ARI is low (0.02), which could be partly due to missing values in the location variable after the inner join.
4. Gender showed almost no alignment with cluster membership (ARI ≈ 0), suggesting that digital usage patterns in Colombia are not significantly different between men and women, at least in this dataset.
5. For future work, it would be useful to include household income variables, explore the age effect more carefully, and try running the same pipeline on data from previous years to see if the patterns are changing over time.

---

## Installation

```bash
pip install -r requirements.txt
```

---

## Execution

### 1. Place the raw CSV files

Copy the three ECV 2025 CSV files into `data/raw/`:

```
data/raw/household.csv
data/raw/education.csv
data/raw/ict.csv
```

### 2. Run the EDA notebook

```bash
jupyter notebook notebooks/exploration/01_eda_ecv2025.ipynb
```

### 3. Run the clustering notebook

```bash
jupyter notebook notebooks/reporting/02_clustering_results.ipynb
```

### 4. Use the modules directly

```python
from src.preprocessing.loader import load_hogar, load_educacion, load_tic, merge_modules
from src.preprocessing.cleaner import recode_zone, recode_education_level, scale_features
from src.preprocessing.features import FeatureMatrix
from src.analysis.clustering import select_clustering_features, run_kmeans_sweep, fit_kmeans
```

---

## Repository Structure

```
├── data/           Raw CSVs + processed Parquet files
├── src/
│   ├── preprocessing/   loader · cleaner · features
│   ├── analysis/        clustering · statistical_tests
│   └── visualization/   eda_plots · cluster_plots
├── notebooks/
│   ├── exploration/     01_eda_ecv2025.ipynb
│   └── reporting/       02_clustering_results.ipynb
├── results/        Exported figures and metric tables
├── tests/          Unit tests
└── requirements.txt
```

