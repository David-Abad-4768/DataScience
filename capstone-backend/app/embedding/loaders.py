import os
import csv
import logging
import json
from PyPDF2 import PdfReader
from concurrent.futures import ThreadPoolExecutor, as_completed


def load_pdf(file_path: str) -> str:
    """
    Extracts text from a PDF file using PyPDF2.
    """
    try:
        reader = PdfReader(file_path)
        # Extracts text from each page that contains content and joins them with newlines.
        text_pages = [
            page.extract_text() for page in reader.pages if page.extract_text()
        ]
        text = "\n".join(text_pages)
        return text.strip()
    except Exception as e:
        logging.error(f"Error reading PDF {file_path}: {e}")
        raise


def load_txt(file_path: str) -> str:
    """
    Reads and returns the entire content of a text file.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        return content
    except Exception as e:
        logging.error(f"Error reading TXT {file_path}: {e}")
        raise


def load_csv(file_path: str) -> list:
    """
    Processes a CSV file in a generic manner and returns a list of documents.
    Each document is a dictionary with:
      - 'id': a unique identifier (constructed from the filename and row index)
      - 'text': if the CSV contains headers, builds a text by concatenating "header: value"
                pairs for each row; otherwise, concatenates all cells of the row with a space.
      - 'metadata': contains the original row data as a string.
    This function works regardless of whether the CSV has headers.
    """
    documents = []
    base_name = os.path.basename(file_path)

    # Helper function to read the CSV file with a given encoding.
    def read_file(enc: str) -> list:
        with open(file_path, "r", encoding=enc, newline="") as f:
            rdr = csv.reader(f, delimiter=",")
            return list(rdr)

    # Try reading using UTF-8; if it fails, try latin1.
    try:
        rows = read_file("utf-8")
        encoding_used = "utf-8"
    except UnicodeDecodeError as e_utf:
        logging.warning(
            f"UTF-8 decoding error for file {file_path}: {e_utf}. Trying latin1 encoding."
        )
        try:
            rows = read_file("latin1")
            encoding_used = "latin1"
        except Exception as e_lat:
            logging.error(f"Latin1 decoding error for file {file_path}: {e_lat}")
            raise
    logging.info(f"Using encoding '{encoding_used}' for file {file_path}.")
    # Determine if the CSV has headers using a simple heuristic:
    # if at least half of the cells in the first row cannot be converted to float, assume it is a header row.
    headers = None
    if rows:
        header_candidate = rows[0]
        numeric_count = 0
        for cell in header_candidate:
            try:
                float(cell)
            except ValueError:
                numeric_count += 1
        if numeric_count >= len(header_candidate) / 2:
            headers = header_candidate
            data_rows = rows[1:]
        else:
            data_rows = rows
    else:
        data_rows = []
    # Build the document text:
    for i, row in enumerate(data_rows):
        if headers:
            # Build text as "header: value" for each cell.
            text_content = ", ".join(
                [f"{header}: {val}" for header, val in zip(headers, row)]
            )
        else:
            text_content = " ".join(row)
        doc_id = f"{base_name}_{i}"
        metadata = {"original_row": ", ".join(row)}
        documents.append({"id": doc_id, "text": text_content, "metadata": metadata})
    return documents


def load_file(file_path: str):
    """
    Determines the file type and extracts its content in a generic manner.
    Supports:
      - CSV: returns a list of documents (one document per row)
      - PDF: returns a list with a single document containing the extracted text
      - TXT: returns a list with a single document containing the file content
    For unrecognized file types, attempts to load as a plain text file.
    """
    ext = os.path.splitext(file_path)[1].lower()
    handlers = {
        ".csv": load_csv,
        ".pdf": load_pdf,
        ".txt": load_txt,
    }
    handler = handlers.get(ext)
    if handler:
        content = handler(file_path)
        if ext in [".pdf", ".txt"]:
            # For PDF and TXT, return a single document.
            return [
                {
                    "id": f"{os.path.basename(file_path)}_0",
                    "text": content,
                    "metadata": {
                        "source_type": ext[1:],
                        "filename": os.path.basename(file_path),
                    },
                }
            ]
        else:
            # For CSV, return the list of documents.
            return content
    else:
        try:
            content = load_txt(file_path)
            return [
                {
                    "id": f"{os.path.basename(file_path)}_0",
                    "text": content,
                    "metadata": {
                        "source_type": "txt",
                        "filename": os.path.basename(file_path),
                    },
                }
            ]
        except Exception as e:
            logging.error(f"Unsupported file type: {ext}")
            raise ValueError(f"Unsupported file type: {ext}") from e


def process_files(file_paths: list) -> list:
    """
    Processes each file in the list concurrently and returns a consolidated list of documents.
    Logs success for processing and errors for each file.
    Uses ThreadPoolExecutor to parallelize file reading.
    """
    all_docs = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        future_to_file = {
            executor.submit(load_file, path): path
            for path in file_paths
            if os.path.exists(path)
        }
        for future in as_completed(future_to_file):
            path = future_to_file[future]
            try:
                docs = future.result()
                all_docs.extend(docs)
                logging.info(f"Processed {path}: {len(docs)} document(s) extracted.")
            except Exception as e:
                logging.error(f"Failed to process {path}: {e}")
    return all_docs
