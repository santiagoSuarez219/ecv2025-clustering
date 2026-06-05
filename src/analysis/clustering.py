"""
K-Means clustering pipeline for the ECV 2025 TIC features.
Includes feature selection, k sweep, model fitting, centroid recovery,
cluster profiling, and ARI validation against external labels.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.metrics import adjusted_rand_score

_RANDOM_STATE = 42
_N_INIT = 10
_SILHOUETTE_SAMPLE = 10_000

_CLUSTERING_FEATURES = [
    "tic_indice_habilidades_digitales",
    "tic_diversidad_dispositivos",
    "tic_diversidad_usos_internet",
    "tic_frecuencia_uso_internet_inv",
    "tic_frecuencia_uso_celular_inv",
]


def select_clustering_features(df):
    """Filter to frequent internet users and build the 5 TIC features for clustering.

    Only keeps persons with P1084 in {1, 2, 3} (daily or near-daily users, ~166k).
    Frequency codes are inverted so higher values always mean more usage.
    Any remaining NaNs are filled with the column median.

    Args:
        df: Merged ECV 2025 DataFrame produced by loader.py and features.py.

    Returns:
        DataFrame for the frequent-user universe with FEX_C plus the five
        clustering features from _CLUSTERING_FEATURES.
    """
    mask = (
        df["tic_frecuencia_uso_internet"].isin([1, 2, 3])
        & df["tic_indice_habilidades_digitales"].notna()
    )
    subset = df.loc[mask].copy()
    subset["tic_frecuencia_uso_internet_inv"] = 5 - subset["tic_frecuencia_uso_internet"]
    subset["tic_frecuencia_uso_celular_inv"]  = 4 - subset["tic_frecuencia_uso_celular"]

    for col in _CLUSTERING_FEATURES:
        if subset[col].isna().any():
            subset[col] = subset[col].fillna(subset[col].median())

    return subset[["FEX_C"] + _CLUSTERING_FEATURES]


def run_kmeans_sweep(X_scaled, k_range):
    """Run K-Means for each k and record inertia, Silhouette, and Davies-Bouldin.

    Silhouette is computed on a 10,000-row sample to keep runtime manageable.

    Args:
        X_scaled: 2D scaled array, shape (n_samples, n_features).
        k_range: Iterable of k values to try.

    Returns:
        DataFrame with columns k, inertia, silhouette, dbi.
    """
    rows = []
    for k in k_range:
        model = KMeans(n_clusters=k, n_init=_N_INIT, random_state=_RANDOM_STATE)
        labels = model.fit_predict(X_scaled)
        sil = silhouette_score(
            X_scaled, labels,
            sample_size=_SILHOUETTE_SAMPLE,
            random_state=_RANDOM_STATE,
        )
        dbi = davies_bouldin_score(X_scaled, labels)
        rows.append({
            "k":         k,
            "inertia":   model.inertia_,
            "silhouette": round(sil, 4),
            "dbi":        round(dbi, 4),
        })
    return pd.DataFrame(rows)


def fit_kmeans(X_scaled, k):
    """Train K-Means with the chosen optimal k.

    Args:
        X_scaled: 2D array of shape (n_samples, n_features)
        k: Number of clusters.

    Returns:
        Tuple (model, labels) where model is the fitted KMeans instance and
        labels is an integer ndarray of length n_samples.
    """
    model = KMeans(n_clusters=k, n_init=_N_INIT, random_state=_RANDOM_STATE)
    labels = model.fit_predict(X_scaled)
    return model, labels


def run_kmeans_sweep_unoptimized(X_scaled, k_range):
    """Baseline K-Means sweep used only for timing comparison.

    Uses a single random restart and random centroid initialization (no k-means++),
    which makes it slower and less stable than the optimized version.

    Args:
        X_scaled: 2D scaled array, shape (n_samples, n_features).
        k_range: Iterable of k values to try.

    Returns:
        DataFrame with columns k, inertia, silhouette, dbi.
    """
    rows = []
    for k in k_range:
        model = KMeans(n_clusters=k, n_init=1, init="random",
                       random_state=_RANDOM_STATE)
        labels = model.fit_predict(X_scaled)
        sil = silhouette_score(X_scaled, labels,
                               sample_size=_SILHOUETTE_SAMPLE,
                               random_state=_RANDOM_STATE)
        dbi = davies_bouldin_score(X_scaled, labels)
        rows.append({"k": k, "inertia": model.inertia_,
                     "silhouette": round(sil, 4), "dbi": round(dbi, 4)})
    return pd.DataFrame(rows)


def run_kmeans_sweep_optimized(X_scaled, k_range):
    """Optimized K-Means sweep using MiniBatchKMeans for large datasets.

    When n > 100,000, switches to MiniBatchKMeans which processes data in
    smaller batches instead of loading everything at once. For smaller datasets
    it falls back to standard KMeans with k-means++ init.

    Args:
        X_scaled: 2D scaled array, shape (n_samples, n_features).
        k_range: Iterable of k values to try.

    Returns:
        DataFrame with columns k, inertia, silhouette, dbi.
    """
    n = len(X_scaled)
    rows = []
    for k in k_range:
        if n > 100_000:
            model = MiniBatchKMeans(
                n_clusters=k, n_init=3, init="k-means++",
                batch_size=10_000, tol=1e-3, random_state=_RANDOM_STATE,
            )
        else:
            model = KMeans(
                n_clusters=k, n_init=_N_INIT, init="k-means++",
                tol=1e-4, random_state=_RANDOM_STATE,
            )
        labels = model.fit_predict(X_scaled)
        sil = silhouette_score(X_scaled, labels,
                               sample_size=_SILHOUETTE_SAMPLE,
                               random_state=_RANDOM_STATE)
        dbi = davies_bouldin_score(X_scaled, labels)
        rows.append({"k": k, "inertia": model.inertia_,
                     "silhouette": round(sil, 4), "dbi": round(dbi, 4)})
    return pd.DataFrame(rows)


def compute_centroids_original_scale(kmeans_model, scaler, feature_cols):
    """Convert cluster centroids back to original (unscaled) units.

    Args:
        kmeans_model: Fitted KMeans instance.
        scaler: The same StandardScaler used to scale the data.
        feature_cols: Column names matching the order of the cluster centers.

    Returns:
        DataFrame of shape (k, n_features) with centroid values in original units.
    """
    centers_original = scaler.inverse_transform(kmeans_model.cluster_centers_)
    return pd.DataFrame(centers_original, columns=feature_cols)


def compute_cluster_profile(df, cluster_col, feature_cols, external_labels):
    """Compute mean feature values and socioeducational distributions per cluster.

    Args:
        df: DataFrame with cluster_col, FEX_C, feature_cols, and the external label columns.
        cluster_col: Column name with the integer cluster assignments.
        feature_cols: TIC feature columns to average per cluster.
        external_labels: External variable columns (education, zone, etc.) for profiling.

    Returns:
        Dict with keys "feature_means" (DataFrame, k x features) and
        "label_distributions" (dict of DataFrames, one per external label).
    """
    feature_means = df.groupby(cluster_col)[feature_cols].mean()

    label_distributions = {}
    for label_col in external_labels:
        valid = df[[cluster_col, label_col, "FEX_C"]].dropna(subset=[label_col])
        categories = valid[label_col].unique()
        rows = {}
        for cluster_id in sorted(valid[cluster_col].unique()):
            cluster_mask = valid[cluster_col] == cluster_id
            total_weight = valid.loc[cluster_mask, "FEX_C"].sum()
            proportions = {}
            for cat in categories:
                cat_mask = cluster_mask & (valid[label_col] == cat)
                proportions[cat] = valid.loc[cat_mask, "FEX_C"].sum() / total_weight
            rows[cluster_id] = proportions
        label_distributions[label_col] = pd.DataFrame(rows).T.sort_index()

    return {"feature_means": feature_means, "label_distributions": label_distributions}


def compute_ari_matrix(cluster_labels, external_label_dict):
    """Compute the Adjusted Rand Index between cluster assignments and external labels.

    NaN rows are excluded per label before computing ARI.

    Args:
        cluster_labels: Integer cluster assignments, length n_samples.
        external_label_dict: Dict mapping label name to a Series of category values
            with the same index as cluster_labels.

    Returns:
        DataFrame with columns label, n_valid, n_categories, ari, sorted by ARI descending.
    """
    cluster_labels = np.asarray(cluster_labels)
    rows = []
    for label_name, label_series in external_label_dict.items():
        valid_mask = label_series.notna()
        n_valid = int(valid_mask.sum())
        if n_valid == 0:
            continue
        true_labels = label_series.loc[valid_mask].astype(str).to_numpy()
        pred_labels = cluster_labels[valid_mask.to_numpy()]
        ari = adjusted_rand_score(true_labels, pred_labels)
        rows.append({
            "label":        label_name,
            "n_valid":      n_valid,
            "n_categories": int(label_series.dropna().nunique()),
            "ari":          round(ari, 4),
        })
    return (
        pd.DataFrame(rows)
        .sort_values("ari", ascending=False)
        .reset_index(drop=True)
    )
