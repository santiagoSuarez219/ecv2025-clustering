"""
Loads the three ECV 2025 CSV modules and merges them into a single person-level table.
No data transformations happen here — that's cleaner.py's job.
"""

import pandas as pd
from pathlib import Path

# These four columns are the person identifier across all three ECV modules
MERGE_KEYS = ["DIRECTORIO", "SECUENCIA_ENCUESTA", "SECUENCIA_P", "ORDEN"]


def load_hogar(path):
    """Load the Household module (Cap. D) from its CSV file.

    Args:
        path: Path to the household CSV.

    Returns:
        DataFrame with all household columns and FEX_C already as float.
    """
    path = Path(path)
    df = pd.read_csv(path)
    print(f"load_hogar  — {df.shape[0]:,} rows, {df.shape[1]} cols")
    return df


def load_educacion(path):
    """Load the Education module (Cap. G) from its CSV file.

    Args:
        path: Path to the education CSV.

    Returns:
        DataFrame with all education columns.
    """
    path = Path(path)
    df = pd.read_csv(path)
    print(f"load_educacion — {df.shape[0]:,} rows, {df.shape[1]} cols")
    return df


def load_tic(path):
    """Load the ICT module (Cap. I) from its CSV file.

    Args:
        path: Path to the ICT CSV.

    Returns:
        DataFrame with all ICT columns.
    """
    path = Path(path)
    df = pd.read_csv(path)
    print(f"load_tic    — {df.shape[0]:,} rows, {df.shape[1]} cols")
    return df


def merge_modules(df_hog, df_edu, df_tic):
    """Inner-join the three ECV modules into one person-level DataFrame.

    Args:
        df_hog: Household module DataFrame.
        df_edu: Education module DataFrame.
        df_tic: ICT module DataFrame.

    Returns:
        Merged DataFrame, one row per person, columns from all three modules.
    """
    # Drop FEX_C from the other two modules before merging
    df_edu_clean = df_edu.drop(columns=["FEX_C"], errors="ignore")
    df_tic_clean = df_tic.drop(columns=["FEX_C"], errors="ignore")

    df_merged = (
        df_hog
        .merge(df_edu_clean, on=MERGE_KEYS, how="inner")
        .merge(df_tic_clean, on=MERGE_KEYS, how="inner")
    )

    print(f"merge_modules — {df_merged.shape[0]:,} rows, {df_merged.shape[1]} cols")
    return df_merged


def load_selective(hogar_path, edu_path, tic_path,
                   hogar_cols, edu_cols, tic_cols):
    """Load only the needed columns from each CSV and merge them.

    Useful when you only need a subset of variables and want to save memory.

    Args:
        hogar_path: Path to the Household CSV.
        edu_path: Path to the Education CSV.
        tic_path: Path to the ICT CSV.
        hogar_cols: Columns to load from the household file.
        edu_cols: Columns to load from the education file.
        tic_cols: Columns to load from the ICT file.

    Returns:
        Merged DataFrame with only the requested columns.
    """
    df_hog = pd.read_csv(Path(hogar_path), usecols=hogar_cols)
    df_edu = pd.read_csv(Path(edu_path),   usecols=edu_cols)
    df_tic = pd.read_csv(Path(tic_path),   usecols=tic_cols)

    df_edu = df_edu.drop(columns=["FEX_C"], errors="ignore")
    df_tic = df_tic.drop(columns=["FEX_C"], errors="ignore")

    df_merged = (
        df_hog
        .merge(df_edu, on=MERGE_KEYS, how="inner")
        .merge(df_tic, on=MERGE_KEYS, how="inner")
    )
    print(f"load_selective — {df_merged.shape[0]:,} rows, {df_merged.shape[1]} cols")
    return df_merged


def load_merged_parquet(hogar_path, edu_path, tic_path, cache_path):
    """Load the merged dataset from a Parquet cache; build it from CSVs if the cache doesn't exist yet.

    Parquet is much faster to read than CSV on subsequent runs (no text parsing),
    so this is worth using for large files like the ECV.

    Args:
        hogar_path: Path to the Household CSV.
        edu_path: Path to the Education CSV.
        tic_path: Path to the ICT CSV.
        cache_path: Where to store (or read) the Parquet cache file.

    Returns:
        Merged DataFrame with one row per person.
    """
    cache = Path(cache_path)
    if cache.exists():
        df = pd.read_parquet(cache)
        print(f"load_merged_parquet — cache hit: {df.shape[0]:,} rows, {df.shape[1]} cols")
        return df

    # First run: build from CSVs and save the cache
    df_hog = load_hogar(hogar_path)
    df_edu = load_educacion(edu_path)
    df_tic = load_tic(tic_path)
    df = merge_modules(df_hog, df_edu, df_tic)
    cache.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache, index=False)
    print(f"load_merged_parquet — saved cache to {cache}")
    return df