"""
cleaner.py — ECV 2025 data transformation and preparation.

Applies recoding, imputation, and scaling to the merged DataFrame produced by
loader.py. All functions return a new or modified DataFrame; none modify the
input in place (except scale_features, which returns a separate scaled copy).
"""

import pandas as pd
from sklearn.preprocessing import StandardScaler


# ---------------------------------------------------------------------------
# Missing values
# ---------------------------------------------------------------------------

def report_missing(df):
    """Build a summary table of missing values per column.

    Args:
        df: Merged ECV 2025 DataFrame.

    Returns:
        DataFrame sorted by missing percentage (descending) with columns:
        ``n_missing`` and ``pct_missing``. Only columns with at least one
        missing value are included.
    """
    n_missing = df.isna().sum()
    pct_missing = (n_missing / len(df) * 100).round(2)
    result = (
        pd.DataFrame({"n_missing": n_missing, "pct_missing": pct_missing})
        .query("n_missing > 0")
        .sort_values("pct_missing", ascending=False)
    )
    return result


# ---------------------------------------------------------------------------
# Recoding helpers
# ---------------------------------------------------------------------------

def recode_zone(df):
    """Create ``zona_establecimiento`` (urban/rural) from P6223.

    P6223 codes:
        1 = Cabecera municipal (urban)
        2 = Centro poblado (rural concentrated)
        3 = Rural disperso (rural scattered)

    Urban/rural dichotomy is standard for digital-divide analysis in Colombia.

    Args:
        df: DataFrame containing column ``P6223``.

    Returns:
        DataFrame with new column ``zona_establecimiento``
        (Categorical: ``urbana`` < ``rural``).
    """
    mapping = {1: "urbana", 2: "rural", 3: "rural"}
    df = df.copy()
    df["zona_establecimiento"] = pd.Categorical(
        df["P6223"].map(mapping),
        categories=["urbana", "rural"],
        ordered=True,
    )
    return df


def recode_education_level(df):
    """Create ``nivel_educativo_grupo`` (4 levels) from P8587.

    Collapse DANE education codes into four analytical groups:
        ninguno    → codes 1 (none) and 2 (preschool)
        primaria   → code  3 (primary grades 1–5)
        secundaria → codes 4 (lower secondary), 5 (upper secondary / media)
        superior   → codes 6–13 (technical, technological, professional, postgrad)

    Args:
        df: DataFrame containing column ``P8587``.

    Returns:
        DataFrame with new column ``nivel_educativo_grupo``
        (Categorical ordered: ninguno < primaria < secundaria < superior).
    """
    mapping = {
        1: "ninguno",   2: "ninguno",
        3: "primaria",
        4: "secundaria", 5: "secundaria",
        6: "superior",  7: "superior",  8: "superior",  9: "superior",
        10: "superior", 11: "superior", 12: "superior", 13: "superior",
    }
    df = df.copy()
    df["nivel_educativo_grupo"] = pd.Categorical(
        df["P8587"].map(mapping),
        categories=["ninguno", "primaria", "secundaria", "superior"],
        ordered=True,
    )
    return df


def recode_age_group(df):
    """Create ``grupo_etario`` (five age groups) from P6040 (age in years).

    Groups follow DANE and digital-divide literature conventions:
        niñez (5-11)         — primary school, first contact with devices
        adolescencia (12-17) — secondary school, high social-media usage
        adultez joven (18-34)— higher education, early labor market
        adultez (35-59)      — consolidated labor market
        adultez mayor (60+)  — higher digital divide, policy focus

    Args:
        df: DataFrame containing column ``P6040``.

    Returns:
        DataFrame with new column ``grupo_etario`` (Categorical ordered).
    """
    df = df.copy()
    df["grupo_etario"] = pd.cut(
        df["P6040"],
        bins=[4, 11, 17, 34, 59, 200],
        labels=[
            "niñez (5-11)",
            "adolescencia (12-17)",
            "adultez joven (18-34)",
            "adultez (35-59)",
            "adultez mayor (60+)",
        ],
    )
    return df


def recode_ethnicity(df):
    """Create ``etnia_grupo`` (collapsed ethnic groups) from P6080.

    P6080 codes (self-reported ethnicity):
        1 → indígena
        2 → otro grupo étnico  (Romani/gitano)
        3, 4, 5 → afrodescendiente  (includes raizal and palenquero)
        6 → ninguno  (majority reference group)

    Args:
        df: DataFrame containing column ``P6080``.

    Returns:
        DataFrame with new column ``etnia_grupo``
        (Categorical ordered: indígena < afrodescendiente <
        otro grupo étnico < ninguno).
    """
    mapping = {
        1: "indígena",
        2: "otro grupo étnico",
        3: "afrodescendiente",
        4: "afrodescendiente",
        5: "afrodescendiente",
        6: "ninguno",
    }
    df = df.copy()
    df["etnia_grupo"] = pd.Categorical(
        df["P6080"].map(mapping),
        categories=["indígena", "afrodescendiente", "otro grupo étnico", "ninguno"],
        ordered=True,
    )
    return df


# ---------------------------------------------------------------------------
# Encoding and scaling
# ---------------------------------------------------------------------------

def encode_categoricals(df, cols):
    """Apply label encoding to selected categorical columns.

    Replaces each category with its integer code (0-based). Useful for
    algorithms that require numeric inputs (e.g. DBSCAN distance matrix).
    NaN values are preserved as -1 by pandas Categorical.codes.

    Args:
        df: DataFrame containing the columns listed in ``cols``.
        cols: List of column names to encode.

    Returns:
        DataFrame with the specified columns replaced by their integer codes.
    """
    df = df.copy()
    for col in cols:
        df[col] = df[col].astype("category").cat.codes
    return df


def scale_features(df, cols):
    """Standardize selected columns with zero mean and unit variance.

    Uses sklearn's StandardScaler. Required before K-Means because the
    algorithm depends on Euclidean distances: without scaling,
    ``tic_diversidad_usos_internet`` (range 0–21) would dominate
    ``tic_diversidad_dispositivos`` (range 0–8).

    NaN values must be imputed before calling this function; StandardScaler
    does not accept missing values.

    Args:
        df: DataFrame containing the columns listed in ``cols``.
        cols: List of numeric column names to scale.

    Returns:
        Tuple ``(df_scaled, scaler)`` where ``df_scaled`` is a copy of ``df``
        with the specified columns replaced by their standardized values, and
        ``scaler`` is the fitted StandardScaler instance (needed to invert the
        transformation for centroid interpretation).
    """
    df_scaled = df.copy()
    scaler = StandardScaler()
    df_scaled[cols] = scaler.fit_transform(df[cols].to_numpy())
    return df_scaled, scaler
