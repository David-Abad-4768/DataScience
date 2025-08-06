import os
import time
import logging
import numpy as np
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
from scipy.spatial.distance import cdist
import chromadb

logger = logging.getLogger(__name__)


def _get_chroma_client(max_retries: int = 30, delay: int = 3) -> chromadb.HttpClient:
    """
    Establishes a connection to the ChromaDB client with retries.
    """
    host = os.getenv("CHROMA_HOST", "chroma")
    port = int(os.getenv("CHROMA_PORT", "8000"))
    for attempt in range(1, max_retries + 1):
        try:
            client = chromadb.HttpClient(host=host, port=port)
            client.heartbeat()
            logger.info("Connected to ChromaDB (attempt %d)", attempt)
            return client
        except Exception as err:
            logger.warning("ChromaDB not ready (%d/%d): %s", attempt, max_retries, err)
            time.sleep(delay)
    logger.error("Cannot connect to ChromaDB after %d attempts", max_retries)
    raise RuntimeError("Cannot connect to ChromaDB after multiple attempts")


def generate_2d_visualizations_from_chromadb(
    collection_name: str = "documents_collection",
    limit: int = 100,
    n_clusters: int = None,
    outlier_percentile: float = 95.0,
) -> dict:
    """
    Fetches embeddings from ChromaDB, performs dimensionality reduction (PCA + t-SNE),
    detects clusters using KMeans, and identifies anomalies based on distance to cluster centroids.
    """
    logger.info(
        "Starting visualization generation: collection='%s', limit=%d",
        collection_name,
        limit,
    )

    try:
        client = _get_chroma_client()
        collection = client.get_or_create_collection(name=collection_name)
    except Exception:
        logger.exception("Failed to initialize ChromaDB client")
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    try:
        results = collection.get(limit=limit, include=["embeddings"])
        embeddings = results.get("embeddings", [])
        ids = results.get("ids", [])
        logger.info("Fetched %d embeddings and %d ids", len(embeddings), len(ids))
    except Exception:
        logger.exception("Error querying collection '%s'", collection_name)
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    if len(embeddings) == 0 or len(ids) == 0:
        logger.warning("No embeddings or ids returned; aborting visualization")
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    try:
        emb_array = np.asarray(embeddings)
    except Exception:
        logger.exception("Failed to convert embeddings to numpy array")
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    # Automatically determine cluster count if not provided
    if n_clusters is None:
        n_clusters = min(10, max(1, len(embeddings) // 10))

    try:
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
        labels = kmeans.fit_predict(emb_array)
        centroids = kmeans.cluster_centers_
    except Exception:
        logger.exception("KMeans clustering failed")
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    # Compute distance from each point to its cluster centroid
    distances = cdist(emb_array, centroids, metric="euclidean")
    point_dists = [distances[i][label] for i, label in enumerate(labels)]

    # Anomalies = top N% most distant points from their centroid
    threshold = np.percentile(point_dists, outlier_percentile)
    anomalies = [
        {"id": ids[i], "distance": float(point_dists[i]), "label": int(labels[i])}
        for i in range(len(point_dists))
        if point_dists[i] > threshold
    ]

    # PCA reduction to 2D
    try:
        pca_vals = PCA(n_components=2).fit_transform(emb_array)
    except Exception:
        logger.exception("PCA transformation failed")
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    # t-SNE reduction to 2D
    try:
        tsne_vals = TSNE(n_components=2, random_state=42).fit_transform(emb_array)
    except Exception:
        logger.exception("t-SNE transformation failed")
        return {"pca": [], "tsne": [], "anomalies": [], "cluster_count": 0}

    # Add 2D coords + cluster label to each point
    pca_coords = [
        {"id": doc_id, "x": float(x), "y": float(y), "label": int(label)}
        for doc_id, (x, y), label in zip(ids, pca_vals, labels)
    ]
    tsne_coords = [
        {"id": doc_id, "x": float(x), "y": float(y), "label": int(label)}
        for doc_id, (x, y), label in zip(ids, tsne_vals, labels)
    ]

    logger.info("2D visualizations and clustering generated successfully")

    return {
        "cluster_count": n_clusters,
        "pca": pca_coords,
        "tsne": tsne_coords,
        "anomalies": anomalies,
    }
