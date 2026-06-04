"""
Recodes, imputes, and scales the merged ECV 2025 DataFrame.
All functions return a modified copy of the input — nothing is changed in place.
"""

import pandas as pd
from sklearn.preprocessing import StandardScaler


def report_missing(df):
    """Build a summary table showing how many values are missing per column.

    Args:
        df: Merged ECV 2025 DataFrame.

    Returns:
        DataFrame with columns n_missing and pct_missing, sorted from most
        to least missing. Only columns that have at least one NaN are included.
    """
    n_missing = df.isna().sum()
    pct_missing = (n_missing / len(df) * 100).round(2)
    result = (
        pd.DataFrame({"n_missing": n_missing, "pct_missing": pct_missing})
        .query("n_missing > 0")
        .sort_values("pct_missing", ascending=False)
    )
    return result

def recode_zone(df):
    """Add zona_establecimiento (urban/rural) based on P6223.

    Args:
        df: DataFrame with column P6223.

    Returns:
        DataFrame with new categorical column zona_establecimiento (urbana > rural).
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
    """Create nivel_educativo_grupo (4 levels) from P8587.

    Args:
        df: DataFrame containing column P8587.

    Returns:
        DataFrame with new column nivel_educativo_grupo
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
    """Create grupo_etario (five age groups) from P6040 (age in years).

    Args:
        df: DataFrame containing column P6040.

    Returns:
        DataFrame with new column grupo_etario.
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
    """Create etnia_grupo (collapsed ethnic groups) from P6080.

    Args:
        df: DataFrame containing column P6080.

    Returns:
        DataFrame with new column etnia_grupo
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

def encode_categoricals(df, cols):
    """Replace categorical columns with their integer codes (label encoding).

    Args:
        df: DataFrame with the columns to encode.
        cols: List of column names to convert to integer codes.

    Returns:
        DataFrame with the specified columns replaced by integer codes.
    """
    df = df.copy()
    for col in cols:
        df[col] = df[col].astype("category").cat.codes
    return df


def scale_features(df, cols):
    """Standardize selected columns to zero mean and unit variance (StandardScaler).

    K-Means uses Euclidean distances, so scaling is necessary — without it,
    columns with larger ranges would dominate the distance calculation.

    Args:
        df: DataFrame with the columns to scale.
        cols: List of numeric column names to standardize.

    Returns:
        Tuple (df_scaled, scaler) — the scaled DataFrame and the fitted scaler
        (needed later to convert centroids back to original units).
    """
    df_scaled = df.copy()
    scaler = StandardScaler()
    df_scaled[cols] = scaler.fit_transform(df[cols].to_numpy())
    return df_scaled, scaler
