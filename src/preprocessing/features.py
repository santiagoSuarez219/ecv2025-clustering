"""
features.py — OOP feature extraction for ECV 2025.

Provides five classes that transform the merged ECV 2025 DataFrame into
domain-specific feature matrices. Requires cleaner.py recoding functions to
have been applied first (zona_establecimiento, nivel_educativo_grupo,
grupo_etario, etnia_grupo, sexo must exist in the DataFrame).
"""

import pandas as pd
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Base class
# ---------------------------------------------------------------------------

class FeatureExtractor(ABC):
    """Abstract base class for all ECV 2025 feature extractors.

    Provides weighted statistics (mean, proportion, estimated population)
    using the FEX_C expansion factor. Subclasses must override
    ``required_columns`` and implement ``extract()``.

    Args:
        df: Merged and recoded ECV 2025 DataFrame.
        expansion_col: Name of the expansion-factor column (default ``FEX_C``).
    """

    required_columns = []

    def __init__(self, df, expansion_col="FEX_C"):
        self.df = df
        self.expansion_col = expansion_col

    # ------------------------------------------------------------------
    # Weighted statistics
    # ------------------------------------------------------------------

    def weighted_mean(self, col, mask=None):
        """Compute the expansion-factor weighted mean of a numeric column.

        Args:
            col: Column name to average.
            mask: Optional boolean Series restricting the universe of rows.

        Returns:
            Float — weighted mean: Σ(value_i · weight_i) / Σ weight_i.
        """
        values, weights = self._values_and_weights(col, mask)
        return float((values * weights).sum() / weights.sum())

    def weighted_proportion(self, bool_series, mask=None):
        """Compute the expansion-factor weighted proportion of True in a boolean Series.

        Args:
            bool_series: Boolean Series aligned with ``self.df``.
            mask: Optional boolean Series restricting the universe of rows.

        Returns:
            Float — estimated population proportion between 0 and 1.
        """
        if mask is None:
            mask = pd.Series(True, index=self.df.index)
        full_mask = mask & bool_series.notna()
        values = bool_series.astype(float).loc[full_mask]
        weights = self.df.loc[full_mask, self.expansion_col]
        return float((values * weights).sum() / weights.sum())

    def estimated_population(self, mask=None):
        """Estimate the number of persons in the population satisfying mask.

        Args:
            mask: Optional boolean Series. If None, returns total population.

        Returns:
            Float — sum of FEX_C over the masked rows.
        """
        if mask is None:
            return float(self.df[self.expansion_col].sum())
        return float(self.df.loc[mask, self.expansion_col].sum())

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------

    @abstractmethod
    def extract(self):
        """Build and return the domain feature DataFrame.

        Returns:
            DataFrame with one row per person (same index as ``self.df``)
            and one column per feature.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _values_and_weights(self, col, mask):
        """Return aligned value and weight Series, dropping NaN rows.

        Args:
            col: Column name to retrieve values from.
            mask: Boolean Series universe mask, or None for all rows.

        Returns:
            Tuple ``(values, weights)`` as float Series.
        """
        if mask is None:
            mask = pd.Series(True, index=self.df.index)
        full_mask = mask & self.df[col].notna()
        values = self.df.loc[full_mask, col].astype(float)
        weights = self.df.loc[full_mask, self.expansion_col]
        return values, weights


# ---------------------------------------------------------------------------
# Domain extractors
# ---------------------------------------------------------------------------

class HouseholdFeatures(FeatureExtractor):
    """Extract sociodemographic and household features (prefix ``hh_``).

    Requires cleaner.py recoding functions to have produced the columns
    ``sexo``, ``grupo_etario``, and ``etnia_grupo`` in the DataFrame.

    Output features (7):
        hh_edad, hh_grupo_etario, hh_sexo, hh_etnia_grupo,
        hh_educacion_max_padres_codigo, hh_educacion_max_padres_grupo,
        hh_es_campesino.

    Args:
        df: Merged and recoded ECV 2025 DataFrame.
        expansion_col: Expansion-factor column name (default ``FEX_C``).
    """

    required_columns = [
        "P6020", "P6040", "P6080", "P6087", "P6088", "P2057",
        "sexo", "grupo_etario", "etnia_grupo",
    ]

    _PARENTS_EDUCATION_MAP = {
        1: "ninguno",   2: "ninguno",
        3: "primaria",
        4: "secundaria", 5: "secundaria",
        6: "superior",  7: "superior",  8: "superior",
        9: "superior",  10: "superior",
    }

    def extract(self):
        """Build household feature DataFrame.

        Args:
            (no arguments — uses ``self.df`` set at construction time)

        Returns:
            DataFrame with columns hh_edad, hh_grupo_etario, hh_sexo,
            hh_etnia_grupo, hh_educacion_max_padres_codigo,
            hh_educacion_max_padres_grupo, hh_es_campesino.
        """
        max_parents_edu = self.df[["P6087", "P6088"]].max(axis=1, skipna=True)
        max_parents_edu_group = pd.Categorical(
            max_parents_edu.map(self._PARENTS_EDUCATION_MAP),
            categories=["ninguno", "primaria", "secundaria", "superior"],
            ordered=True,
        )
        return pd.DataFrame({
            "hh_edad":                        self.df["P6040"],
            "hh_grupo_etario":                self.df["grupo_etario"],
            "hh_sexo":                        self.df["sexo"],
            "hh_etnia_grupo":                 self.df["etnia_grupo"],
            "hh_educacion_max_padres_codigo": max_parents_edu,
            "hh_educacion_max_padres_grupo":  max_parents_edu_group,
            "hh_es_campesino":                (self.df["P2057"] == 1),
        }, index=self.df.index)


class EducationFeatures(FeatureExtractor):
    """Extract education domain features (prefix ``edu_``).

    Requires cleaner.py to have produced ``nivel_educativo_grupo``.

    Output features (3):
        edu_alfabetizado, edu_asiste_actualmente, edu_nivel_grupo.

    Args:
        df: Merged and recoded ECV 2025 DataFrame.
        expansion_col: Expansion-factor column name (default ``FEX_C``).
    """

    required_columns = ["P6160", "P8586", "P8587", "nivel_educativo_grupo"]

    def extract(self):
        """Build education feature DataFrame.

        Args:
            (no arguments — uses ``self.df`` set at construction time)

        Returns:
            DataFrame with columns edu_alfabetizado, edu_asiste_actualmente,
            edu_nivel_grupo.
        """
        return pd.DataFrame({
            "edu_alfabetizado":       (self.df["P6160"] == 1),
            "edu_asiste_actualmente": (self.df["P8586"] == 1),
            "edu_nivel_grupo":        self.df["nivel_educativo_grupo"],
        }, index=self.df.index)

    def literacy_rate(self, mask=None):
        """Weighted proportion of literate persons in the universe.

        Args:
            mask: Optional boolean Series restricting the universe.

        Returns:
            Float — weighted literacy rate between 0 and 1.
        """
        return self.weighted_proportion(self.df["P6160"] == 1, mask)

    def school_attendance_rate(self, mask=None):
        """Weighted proportion of persons currently attending school.

        Args:
            mask: Optional boolean Series restricting the universe.

        Returns:
            Float — weighted attendance rate between 0 and 1.
        """
        return self.weighted_proportion(self.df["P8586"] == 1, mask)


class TICFeatures(FeatureExtractor):
    """Extract ICT domain features (prefix ``tic_``).

    Output features (9):
        tic_indice_habilidades_digitales (0–12),
        tic_diversidad_dispositivos (0–8),
        tic_diversidad_usos_internet (0–21),
        tic_diversidad_lugares_acceso (0–8),
        tic_diversidad_actividades_celular (0–6),
        tic_frecuencia_uso_celular (P769),
        tic_frecuencia_uso_internet (P1084),
        tic_tiene_celular_propio (bool),
        tic_tiene_smartphone (bool).

    Args:
        df: Merged ECV 2025 DataFrame.
        expansion_col: Expansion-factor column name (default ``FEX_C``).
    """

    _COLS_DIGITAL_SKILLS  = [f"P1710S{i}" for i in range(1, 13)]
    _COLS_DEVICES         = [f"P765S{i}"  for i in range(1, 9)]
    _COLS_INTERNET_USES   = [f"P1083S{i}" for i in range(1, 22)]
    _COLS_ACCESS_PLACES   = [f"P1085S{i}" for i in range(1, 9)]
    _COLS_PHONE_ACTIVITIES = [f"P1080S{i}" for i in range(1, 7)]

    required_columns = (
        _COLS_DIGITAL_SKILLS + _COLS_DEVICES + _COLS_INTERNET_USES
        + _COLS_ACCESS_PLACES + _COLS_PHONE_ACTIVITIES
        + ["P769", "P1084", "P1082", "P1082S2"]
    )

    def extract(self):
        """Build ICT feature DataFrame.

        Args:
            (no arguments — uses ``self.df`` set at construction time)

        Returns:
            DataFrame with 9 TIC feature columns (one row per person).
        """
        return pd.DataFrame({
            "tic_indice_habilidades_digitales":   self._count_marked(self._COLS_DIGITAL_SKILLS),
            "tic_diversidad_dispositivos":        self._count_marked(self._COLS_DEVICES),
            "tic_diversidad_usos_internet":       self._count_marked(self._COLS_INTERNET_USES),
            "tic_diversidad_lugares_acceso":      self._count_marked(self._COLS_ACCESS_PLACES),
            "tic_diversidad_actividades_celular": self._count_marked(self._COLS_PHONE_ACTIVITIES),
            "tic_frecuencia_uso_celular":         self.df["P769"],
            "tic_frecuencia_uso_internet":        self.df["P1084"],
            "tic_tiene_celular_propio":           (self.df["P1082"] == 1),
            "tic_tiene_smartphone":               (self.df["P1082S2"] == 1),
        }, index=self.df.index)

    def _count_marked(self, cols):
        """Count how many columns equal exactly 1 per row.

        Args:
            cols: List of column names to count across.

        Returns:
            Series with the count per row; NaN where all columns are NaN.
        """
        subset = self.df[cols]
        counts = (subset == 1).sum(axis=1)
        all_nan = subset.isna().all(axis=1)
        return counts.mask(all_nan)


# ---------------------------------------------------------------------------
# Feature matrix orchestrator
# ---------------------------------------------------------------------------

class FeatureMatrix:
    """Orchestrate the three domain extractors into a single feature matrix.

    Combines HouseholdFeatures, EducationFeatures, and TICFeatures into one
    consolidated DataFrame per person (5 identifier columns + 19 features =
    24 columns total).

    Args:
        df: Merged and recoded ECV 2025 DataFrame.
        expansion_col: Expansion-factor column name (default ``FEX_C``).
    """

    _ID_COLS = ["DIRECTORIO", "SECUENCIA_ENCUESTA", "SECUENCIA_P", "ORDEN", "FEX_C"]

    def __init__(self, df, expansion_col="FEX_C"):
        self.df = df
        self.expansion_col = expansion_col
        self._hh  = HouseholdFeatures(df, expansion_col)
        self._edu = EducationFeatures(df, expansion_col)
        self._tic = TICFeatures(df, expansion_col)

    def build(self):
        """Build and return the consolidated feature matrix.

        Column order:
            1. Identifier keys + FEX_C  (5 cols)
            2. Household features hh_*  (7 cols)
            3. Education features edu_* (3 cols)
            4. ICT features tic_*       (9 cols)

        Args:
            (no arguments — uses ``self.df`` set at construction time)

        Returns:
            DataFrame with 24 columns and one row per person.
        """
        return pd.concat(
            [
                self.df[self._ID_COLS],
                self._hh.extract(),
                self._edu.extract(),
                self._tic.extract(),
            ],
            axis=1,
        )
