import logging
import os
import chromadb
from sentence_transformers import SentenceTransformer


def store_in_chromadb(
    documents: list,
    embeddings: list,
    collection_name: str = "documents_collection",
    max_batch_size: int = 5000,
) -> None:
    client = chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "chroma"),
        port=int(os.getenv("CHROMA_PORT", "8000")),
    )
    collection = client.get_or_create_collection(name=collection_name)

    ids = [d["id"] for d in documents]
    texts = [d["text"] for d in documents]
    metadatas = [d["metadata"] for d in documents]

    total_docs = len(ids)
    logging.info(
        f"Storing {total_docs} documents in batches of up to {max_batch_size}."
    )

    if len(embeddings) != total_docs:
        logging.warning(
            "The number of embeddings does not match the number of documents."
        )

    if len(embeddings) == 0:
        logging.error("Embeddings list empty. Aborting storage.")
        return

    embedding_dim = len(embeddings[0])
    max_batch_size = min(max_batch_size, 5461 // embedding_dim)
    logging.info(
        f"Using batch size: {max_batch_size} documents (embedding dim {embedding_dim})."
    )

    for i in range(0, total_docs, max_batch_size):
        collection.add(
            ids=ids[i : i + max_batch_size],
            embeddings=embeddings[i : i + max_batch_size],
            metadatas=metadatas[i : i + max_batch_size],
            documents=texts[i : i + max_batch_size],
        )
        logging.info(f"Batch {(i // max_batch_size) + 1} stored successfully.")

    logging.info("All batches stored in ChromaDB successfully.")


def load_model(model_name: str = "all-MiniLM-L6-V1") -> SentenceTransformer:
    model = SentenceTransformer(model_name)
    logging.info(f"Model {model_name} loaded successfully.")
    return model


def compute_embeddings(documents: list, model: SentenceTransformer) -> list:
    if not documents:
        logging.warning("No documents provided for embedding computation.")
        return []
    embeddings = model.encode([d["text"] for d in documents]).tolist()
    logging.info("Embeddings generated for all documents.")
    return embeddings
