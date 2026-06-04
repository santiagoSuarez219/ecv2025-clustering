# `src/preprocessing/` — Data Loading, Cleaning & Feature Extraction

This module is responsible for the first two stages of the pipeline:
loading the raw ECV 2025 CSV files into memory, applying recoding and scaling
transformations, and extracting a structured feature matrix ready for analysis.

---

## Module files

| File | Responsibility |
|---|---|
| `loader.py` | Load and merge the three raw CSV modules |
| `cleaner.py` | Recode categorical variables, impute, scale |
| `features.py` | OOP feature extractors → consolidated feature matrix |
| `complexity_analysis.ipynb` | O(n) complexity analysis (Lab 3 — Item 3) |

---

## Inputs and outputs

| Stage | Input | Output |
|---|---|---|
| `loader` | Three CSV files in `data/raw/` | Single merged DataFrame (~221k rows) |
| `cleaner` | Merged DataFrame | Recoded + scaled DataFrame |
| `features` | Recoded DataFrame | Feature matrix (221k × 24 columns) |

---

## `loader.py` — Functions

### `load_hogar(path)` → DataFrame
Loads the Household module CSV (Cap. D, 235 350 rows × 78 cols).

### `load_educacion(path)` → DataFrame
Loads the Education module CSV (Cap. G, 221 043 rows × 82 cols).

### `load_tic(path)` → DataFrame
Loads the ICT module CSV (Cap. I, 221 043 rows × 89 cols).

### `merge_modules(df_hog, df_edu, df_tic)` → DataFrame
Inner-joins the three modules on `DIRECTORIO + SECUENCIA_ENCUESTA + SECUENCIA_P + ORDEN`.
Returns ~221 043 rows with `FEX_C` appearing once (from Household).

### `load_selective(hogar_path, edu_path, tic_path, hogar_cols, edu_cols, tic_cols)` → DataFrame
Optimised variant: uses `usecols` to load only the requested columns from each CSV,
reducing memory and parse time. Merge keys and `FEX_C` are added automatically.

### `load_merged_parquet(hogar_path, edu_path, tic_path, cache_path)` → DataFrame
Caching variant: loads from `cache_path` (Parquet) if it exists; otherwise runs the
full CSV load + merge and writes the result to `cache_path`. Subsequent runs are
3–8× faster than CSV. See `complexity_analysis.ipynb` for benchmarks.

---

## `cleaner.py` — Functions

### `report_missing(df)` → DataFrame
Returns a table of columns with missing values, sorted by percentage descending.

### `recode_zone(df)` → DataFrame
Creates `zona_establecimiento` (Categorical: `urbana` > `rural`) from P6223.

### `recode_education_level(df)` → DataFrame
Creates `nivel_educativo_grupo` (4 ordered levels) from P8587.
Groups: `ninguno` < `primaria` < `secundaria` < `superior`.

### `recode_age_group(df)` → DataFrame
Creates `grupo_etario` (5 age bands) from P6040 using `pd.cut`.

### `recode_ethnicity(df)` → DataFrame
Creates `etnia_grupo` (collapsed ethnic categories) from P6080.

### `encode_categoricals(df, cols)` → DataFrame
Applies label encoding to selected categorical columns (integer codes).

### `scale_features(df, cols)` → (DataFrame, StandardScaler)
Standardises selected columns to mean 0 and unit variance using `StandardScaler`.
Returns the scaled DataFrame and the fitted scaler (needed to invert centroids).

---

## `features.py` — Classes

### `FeatureExtractor` (abstract base)
Provides `weighted_mean`, `weighted_proportion`, and `estimated_population` using
the `FEX_C` expansion factor. Subclasses must implement `extract()`.

### `HouseholdFeatures(df)` → `extract()` returns 7-column DataFrame
Columns: `hh_edad`, `hh_grupo_etario`, `hh_sexo`, `hh_etnia_grupo`,
`hh_educacion_max_padres_codigo`, `hh_educacion_max_padres_grupo`, `hh_es_campesino`.

### `EducationFeatures(df)` → `extract()` returns 3-column DataFrame
Columns: `edu_alfabetizado`, `edu_asiste_actualmente`, `edu_nivel_grupo`.

### `TICFeatures(df)` → `extract()` returns 9-column DataFrame
Columns: `tic_indice_habilidades_digitales`, `tic_diversidad_dispositivos`,
`tic_diversidad_usos_internet`, `tic_diversidad_lugares_acceso`,
`tic_diversidad_actividades_celular`, `tic_frecuencia_uso_celular`,
`tic_frecuencia_uso_internet`, `tic_tiene_celular_propio`, `tic_tiene_smartphone`.

### `FeatureMatrix(df)` → `build()` returns 24-column DataFrame
Combines the three domain extractors: 5 ID/weight columns + 7 hh_ + 3 edu_ + 9 tic_.

---

## Complexity summary

| Function | Time | 
|---|---|---|
| `load_*/merge_modules` | O(n·d) | 
| `load_selective` | O(n·d') | 
| `load_merged_parquet` (cache hit) | O(n·d) fast constant | 
| `recode_*` | O(n) each | 
| `scale_features` | O(n·c) | 
| `FeatureMatrix.build` | O(n·d) | 

Full line-by-line analysis: `complexity_analysis.ipynb` in this folder.
