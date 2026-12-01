#!/usr/bin/env python3
"""Train and evaluate K-Means on selected numeric agricultural features."""
import argparse
from pathlib import Path
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score, davies_bouldin_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--features", required=True,
                        help="Comma-separated exact numeric column names")
    parser.add_argument("--clusters", type=int, default=4)
    parser.add_argument("--output-dir", default="ml_results")
    parser.add_argument("--sample-size", type=int, default=50000,
                        help="Maximum rows used for fitting/evaluation; 0 means all rows")
    args = parser.parse_args()

    features = [x.strip() for x in args.features.split(",") if x.strip()]
    if len(features) < 2:
        raise SystemExit("Select at least two numeric features.")
    if args.clusters < 2:
        raise SystemExit("--clusters must be at least 2.")

    df = pd.read_csv(args.input, low_memory=False)
    missing = [c for c in features if c not in df.columns]
    if missing:
        raise SystemExit(f"Missing feature columns: {missing}")

    X = df[features].apply(pd.to_numeric, errors="coerce")
    valid = X.notna().all(axis=1)
    X = X.loc[valid]
    source_rows = df.loc[valid].copy()
    if args.sample_size > 0 and len(X) > args.sample_size:
        X = X.sample(args.sample_size, random_state=42)
        source_rows = source_rows.loc[X.index]

    if len(X) <= args.clusters:
        raise SystemExit("Not enough valid observations for the requested number of clusters.")

    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(n_clusters=args.clusters, random_state=42, n_init=10))
    ])
    labels = pipeline.fit_predict(X)
    if len(set(labels)) < 2:
        raise SystemExit("K-Means produced fewer than two distinct clusters.")

    sil = silhouette_score(
        pipeline.named_steps["scaler"].transform(
            pipeline.named_steps["imputer"].transform(X)
        ),
        labels,
        sample_size=min(10000, len(X)),
        random_state=42
    )
    dbi = davies_bouldin_score(
        pipeline.named_steps["scaler"].transform(
            pipeline.named_steps["imputer"].transform(X)
        ),
        labels
    )
    inertia = pipeline.named_steps["kmeans"].inertia_

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": pipeline, "features": features}, out / "kmeans_model.joblib")

    result = source_rows.copy()
    result["cluster"] = labels
    result.to_csv(out / "clustered_observations.csv", index=False)

    with open(out / "evaluation_metrics.txt", "w", encoding="utf-8") as f:
        f.write("K-Means clustering evaluation\n")
        f.write(f"Rows used: {len(X)}\n")
        f.write(f"Features: {', '.join(features)}\n")
        f.write(f"Clusters: {args.clusters}\n")
        f.write(f"Silhouette score: {sil:.6f}\n")
        f.write(f"Davies-Bouldin index: {dbi:.6f}\n")
        f.write(f"Inertia (WCSS): {inertia:.6f}\n")
        f.write("\nCluster sizes:\n")
        f.write(result["cluster"].value_counts().sort_index().to_string())

    scaled = pipeline.named_steps["scaler"].transform(
        pipeline.named_steps["imputer"].transform(X)
    )
    plt.figure(figsize=(8, 6))
    plt.scatter(scaled[:, 0], scaled[:, 1], c=labels, s=10, alpha=0.6)
    plt.xlabel(f"Standardized {features[0]}")
    plt.ylabel(f"Standardized {features[1]}")
    plt.title("Agricultural observations grouped by K-Means")
    plt.tight_layout()
    plt.savefig(out / "clusters.png", dpi=160)
    plt.close()

    print((out / "evaluation_metrics.txt").read_text(encoding="utf-8"))
    print(f"\nSaved model and outputs in: {out}")

if __name__ == "__main__":
    main()
