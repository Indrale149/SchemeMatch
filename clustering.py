
import pandas as pd

from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from preprocessing import process_data


# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]

OUTPUT_PATH = PROJECT_DIR / "data" / "clustered_beneficiaries.csv"


# Train K-Means clustering model
def train_clustering_model(X, n_clusters=3):

    if len(X) < n_clusters:
        raise ValueError(
            "Number of beneficiaries must be greater "
            "than or equal to the number of clusters."
        )

    model = KMeans(
        n_clusters=n_clusters,
        random_state=42,
        n_init=10
    )

    cluster_labels = model.fit_predict(X)

    print("K-Means model trained successfully!")

    return model, cluster_labels


# Evaluate clustering performance
def evaluate_model(X, cluster_labels):

    unique_clusters = set(cluster_labels)

    if len(unique_clusters) < 2 or len(unique_clusters) >= len(X):
        print("Silhouette score cannot be calculated.")
        return None

    score = silhouette_score(X, cluster_labels)

    print("Silhouette Score:", round(score, 3))

    return score


# Save clustering results
def save_results(df, cluster_labels):

    results = df.copy()

    results["cluster"] = cluster_labels

    results.to_csv(OUTPUT_PATH, index=False)

    print("Clustering results saved successfully!")
    print("File location:", OUTPUT_PATH)

    return results


# Display cluster information
def display_clusters(results):

    print("\nBeneficiary Clustering Results")

    print(
        results[
            ["beneficiary_id", "business_type", "annual_income", "cluster"]
        ].to_string(index=False)
    )

    print("\nCluster Summary:")

    print(
        results.groupby("cluster").agg(
            total_beneficiaries=("beneficiary_id", "count"),
            average_income=("annual_income", "mean")
        )
    )


# Main execution
def run_clustering(n_clusters=3):

    df, X, preprocessor = process_data()

    model, cluster_labels = train_clustering_model(
        X, n_clusters
    )

    evaluate_model(X, cluster_labels)

    results = save_results(df, cluster_labels)

    display_clusters(results)

    return model, results, preprocessor


if __name__ == "__main__":

    model, results, preprocessor = run_clustering(
        n_clusters=5
    )
