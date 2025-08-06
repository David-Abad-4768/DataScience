import os
import logging
from app.embedding.loaders import process_files
from app.embedding.embeddings import load_model, compute_embeddings
from app.embedding.storage import store_in_chromadb


class ProcessingRepository:
    def __init__(self):
        self.model = load_model()

    def process_and_store(self, source_directory: str):
        file_paths = self._get_files_from_directory(source_directory)
        if not file_paths:
            raise ValueError("No valid files found.")
        documents = process_files(file_paths)
        if not documents:
            raise ValueError("No documents could be processed.")
        embeddings = compute_embeddings(documents, self.model)
        store_in_chromadb(documents, embeddings)
        logging.info("Data successfully stored in ChromaDB.")
        return {"files_processed": len(file_paths), "documents_created": len(documents)}

    def _get_files_from_directory(self, directory: str, allowed_extensions=None):
        if allowed_extensions is None:
            allowed_extensions = [".pdf", ".txt", ".csv"]
        file_paths = []
        try:
            for filename in os.listdir(directory):
                ext = os.path.splitext(filename)[1].lower()
                if ext in allowed_extensions:
                    file_paths.append(os.path.join(directory, filename))
        except Exception as e:
            logging.error(f"Error listing files in directory {directory}: {e}")
        return file_paths
