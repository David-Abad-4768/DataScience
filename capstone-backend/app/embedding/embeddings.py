import logging
import os
import time
import chromadb
from sentence_transformers import SentenceTransformer


def _get_chroma_client(max_retries: int = 30, delay: int = 3) -> chromadb.HttpClient:
    host = os.getenv("CHROMA_HOST", "chroma")
    port = int(os.getenv("CHROMA_PORT", "8000"))
    for attempt in range(1, max_retries + 1):
        try:
            client = chromadb.HttpClient(host=host, port=port)
            client.heartbeat()
            logging.info("Connected to ChromaDB (attempt %d)", attempt)
            return client
        except Exception as err:
            logging.warning("ChromaDB not ready (%d/%d): %s", attempt, max_retries, err)
            time.sleep(delay)
    raise RuntimeError("Cannot connect to ChromaDB after multiple attempts")


def store_in_chromadb(
    documents: list,
    embeddings: list,
    collection_name: str = "documents_collection",
    max_batch_size: int = 5000,
) -> None:
    client = _get_chroma_client()
    collection = client.get_or_create_collection(name=collection_name)

    ids = [d["id"] for d in documents]
    texts = [d["text"] for d in documents]
    metadatas = [d["metadata"] for d in documents]
    total = len(ids)

    logging.info("Storing %d documents (batch ≤ %d).", total, max_batch_size)

    if len(embeddings) != total:
        logging.warning(
            "Embedding/document count mismatch (%d vs %d).", len(embeddings), total
        )

    for i in range(0, total, max_batch_size):
        collection.add(
            ids=ids[i : i + max_batch_size],
            embeddings=embeddings[i : i + max_batch_size],
            metadatas=metadatas[i : i + max_batch_size],
            documents=texts[i : i + max_batch_size],
        )
        logging.info("Batch %d stored successfully.", (i // max_batch_size) + 1)

    logging.info("All batches stored in ChromaDB")


def load_model(model_name: str = "all-MiniLM-L6-V1") -> SentenceTransformer:
    model = SentenceTransformer(model_name)
    logging.info("Model %s loaded successfully.", model_name)
    return model


def compute_embeddings(documents: list, model: SentenceTransformer) -> list:
    if not documents:
        logging.warning("No documents provided for embedding computation.")
        return []
    texts = [d["text"] for d in documents]
    embeddings = model.encode(texts)
    logging.info("Embeddings generated for all documents.")
    return embeddings
