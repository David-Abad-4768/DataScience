import logging
import os
import chromadb
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


def get_chroma_client():
    return chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "chroma"),
        port=int(os.getenv("CHROMA_PORT", "8000")),
    )


def query_chromadb(query: str, model: SentenceTransformer, top_k: int = 3) -> str:
    try:
        embedding = model.encode([query]).tolist()[0]
    except Exception as e:
        logger.exception("Error encoding query")
        return ""

    try:
        client = get_chroma_client()
        collection = client.get_or_create_collection(name="documents_collection")
    except Exception as e:
        logger.exception("Error connecting to ChromaDB")
        return ""

    try:
        results = collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            include=["documents", "distances", "metadatas"],
        )
    except Exception as e:
        logger.exception("Error during Chroma query")
        return ""

    docs = results.get("documents", [[]])[0]
    if docs:
        logger.info("Query succeeded – %d docs", len(docs))
        return "\n---\n".join(docs)

    logger.info("No related content found for query='%s'", query)
    return ""
