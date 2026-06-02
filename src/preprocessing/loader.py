"""
loader.py — ECV 2025 data loading and module merging.

Sole responsibility: read the three ECV 2025 CSV files and produce a single
merged DataFrame at the person level. No transformations are applied here.
"""

import pandas as pd
from pathlib import Path

MERGE_KEYS = ["DIRECTORIO", "SECUENCIA_ENCUESTA", "SECUENCIA_P", "ORDEN"]


def load_hogar(path):
    """Load the Household module (Cap. D) from its CSV file.

    Args:
        path: Path to the CSV file (e.g. ``data/raw/household.csv``).

    Returns:
        DataFrame with 235,350 rows and 78 columns. ``FEX_C`` (expansion
        factor) is already numeric in the source file and is preserved as
        ``float64``.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Hogar CSV not found: {path}")

    df = pd.read_csv(path)
    _validate_keys(df, path)
    print(f"load_hogar  — {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


def load_educacion(path):
    """Load the Education module (Cap. G) from its CSV file.

    Args:
        path: Path to the CSV file (e.g. ``data/raw/education.csv``).

    Returns:
        DataFrame with 221,043 rows and 82 columns. ``FEX_C`` is present and
        numeric; it is dropped during :func:`merge_modules` to avoid
        duplication.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Educacion CSV not found: {path}")

    df = pd.read_csv(path)
    _validate_keys(df, path)
    print(f"load_educacion — {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


def load_tic(path):
    """Load the ICT module (Cap. I) from its CSV file.

    Args:
        path: Path to the CSV file (e.g. ``data/raw/ict.csv``).

    Returns:
        DataFrame with 221,043 rows and 89 columns. ``FEX_C`` is present and
        numeric; it is dropped during :func:`merge_modules` to avoid
        duplication.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"TIC CSV not found: {path}")

    df = pd.read_csv(path)
    _validate_keys(df, path)
    print(f"load_tic    — {df.shape[0]:,} rows × {df.shape[1]} cols")
    return df


def merge_modules(df_hog, df_edu, df_tic):
    """Inner-join the three ECV 2025 modules into a single person-level DataFrame.

    ``FEX_C`` is taken exclusively from the Household module (``df_hog``) and
    dropped from ``df_edu`` and ``df_tic`` before merging to avoid column
    duplication. The inner join retains only persons present in all three
    modules (~221,043 persons).

    Args:
        df_hog: Household module DataFrame returned by :func:`load_hogar`.
        df_edu: Education module DataFrame returned by :func:`load_educacion`.
        df_tic: ICT module DataFrame returned by :func:`load_tic`.

    Returns:
        Merged DataFrame with one row per person and columns from all three
        modules. Merge keys appear once; ``FEX_C`` appears once (from Hogar).
    """
    for df, label in [(df_hog, "hogar"), (df_edu, "educacion"), (df_tic, "tic")]:
        missing = [k for k in MERGE_KEYS if k not in df.columns]
        if missing:
            raise ValueError(f"Merge keys missing from {label}: {missing}")

    df_edu_clean = df_edu.drop(columns=["FEX_C"], errors="ignore")
    df_tic_clean = df_tic.drop(columns=["FEX_C"], errors="ignore")

    df_merged = (
        df_hog
        .merge(df_edu_clean, on=MERGE_KEYS, how="inner")
        .merge(df_tic_clean, on=MERGE_KEYS, how="inner")
    )

    print(
        f"merge_modules — {df_merged.shape[0]:,} rows × {df_merged.shape[1]} cols"
    )
    return df_merged


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _validate_keys(df, path):
    """Raise ValueError if any merge key is missing from df."""
    missing = [k for k in MERGE_KEYS if k not in df.columns]
    if missing:
        raise ValueError(f"Merge keys missing from {path.name}: {missing}")
