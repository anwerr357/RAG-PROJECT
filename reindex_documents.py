#!/usr/bin/env python3
"""
Script to reindex all documents with improved text analyzer.
This will delete the existing index and recreate it with better text search capabilities.
"""
import os
import logging
from PyPDF2 import PdfReader

from src.constants import TEXT_CHUNK_SIZE
from src.embeddings import generate_embeddings
from src.ingestion import bulk_index_documents, create_index, delete_index
from src.opensearch import get_opensearch_client
from src.utils import chunk_text, setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def reindex_all_pdfs(pdf_directories=None):
    """Reindex all PDFs from specified directories"""
    if pdf_directories is None:
        pdf_directories = ["scraped_pdfs", "uploaded_files"]

    # Get OpenSearch client
    client = get_opensearch_client()

    # Delete existing index
    logger.info("Deleting existing index...")
    delete_index(client)

    # Create new index with improved configuration
    logger.info("Creating new index with improved text analyzer...")
    create_index(client)

    # Process all PDFs
    total_files = 0
    total_chunks = 0

    for directory in pdf_directories:
        if not os.path.exists(directory):
            logger.warning(f"Directory {directory} does not exist, skipping...")
            continue

        logger.info(f"Processing PDFs from {directory}...")

        for filename in os.listdir(directory):
            if not filename.endswith('.pdf'):
                continue

            file_path = os.path.join(directory, filename)
            logger.info(f"Processing {filename}...")

            try:
                # Read PDF
                reader = PdfReader(file_path)
                text = "".join([page.extract_text() for page in reader.pages])

                # Chunk text
                chunks = chunk_text(text, chunk_size=TEXT_CHUNK_SIZE, overlap=100)

                # Generate embeddings
                embeddings = generate_embeddings(chunks)

                # Prepare documents for indexing
                documents_to_index = [
                    {
                        "doc_id": f"{filename}_{i}",
                        "text": chunk,
                        "embedding": embedding,
                        "document_name": filename,
                    }
                    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings))
                ]

                # Bulk index
                success, errors = bulk_index_documents(documents_to_index)

                total_files += 1
                total_chunks += len(chunks)

                logger.info(f"✓ Indexed {filename}: {len(chunks)} chunks")

            except Exception as e:
                logger.error(f"✗ Error processing {filename}: {e}")
                import traceback
                traceback.print_exc()

    logger.info(f"\n{'='*80}")
    logger.info(f"Reindexing complete!")
    logger.info(f"Total files processed: {total_files}")
    logger.info(f"Total chunks indexed: {total_chunks}")
    logger.info(f"{'='*80}")


if __name__ == "__main__":
    print("\n" + "="*80)
    print("REINDEXING ALL DOCUMENTS")
    print("="*80)
    print("\nThis script will:")
    print("1. Delete the existing 'documents' index")
    print("2. Create a new index with improved text analyzer")
    print("3. Reindex all PDFs from scraped_pdfs/ and uploaded_files/ directories")
    print("\nPress Ctrl+C within 5 seconds to cancel...")
    print("="*80 + "\n")

    import time
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
        exit(0)

    reindex_all_pdfs()
