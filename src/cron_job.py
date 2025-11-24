
"""
Cron job script to scrape PDFs from CMF website and ingest them into RAG system
This script should be scheduled to run periodically (e.g., daily, weekly)
"""
import logging
import os
import sys
from datetime import datetime
from typing import List
from pathlib import Path

# Add project root to Python path to enable imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from PyPDF2 import PdfReader

from src.scraper import CMFPDFScraper
from src.constants import OPENSEARCH_INDEX, TEXT_CHUNK_SIZE
from src.embeddings import generate_embeddings, get_embedding_model
from src.ingestion import bulk_index_documents, create_index
from src.opensearch import get_opensearch_client
from src.utils import chunk_text, setup_logging

setup_logging()
logger = logging.getLogger(__name__)


class RAGUpdateJob:
    """Automated job to update RAG system with scraped PDFs"""
    
    def __init__(self, scraper: CMFPDFScraper, upload_dir: str = "uploaded_files"):
        """
        Initialize the RAG update job
        
        Args:
            scraper: CMFPDFScraper instance
            upload_dir: Directory where uploaded files are stored (for deduplication)
        """
        self.scraper = scraper
        self.upload_dir = upload_dir
        os.makedirs(self.upload_dir, exist_ok=True)
    
    def get_existing_documents(self) -> List[str]:
        """
        Get list of documents already in the RAG system
        
        Returns:
            List of document names
        """
        try:
            client = get_opensearch_client()
            query = {
                "size": 0,
                "aggs": {"unique_docs": {"terms": {"field": "document_name", "size": 10000}}},
            }
            response = client.search(index=OPENSEARCH_INDEX, body=query)
            buckets = response["aggregations"]["unique_docs"]["buckets"]
            document_names = [bucket["key"] for bucket in buckets]
            logger.info(f"Found {len(document_names)} existing documents in RAG system")
            return document_names
        except Exception as e:
            logger.error(f"Error getting existing documents: {str(e)}")
            return []
    
    def process_pdf(self, file_path: str, filename: str) -> bool:
        """
        Process a single PDF: extract text, chunk, embed, and index
        
        Args:
            file_path: Path to PDF file
            filename: Name of the file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Processing PDF: {filename}")
            
            # Extract text from PDF
            reader = PdfReader(file_path)
            text = "".join([page.extract_text() for page in reader.pages])
            
            if not text.strip():
                logger.warning(f"No text extracted from {filename}, skipping")
                return False
            
            # Chunk the text
            chunks = chunk_text(text, chunk_size=TEXT_CHUNK_SIZE, overlap=100)
            logger.info(f"Created {len(chunks)} chunks from {filename}")
            
            # Generate embeddings
            embeddings = generate_embeddings(chunks)
            logger.info(f"Generated embeddings for {filename}")
            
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
            
            # Bulk index documents
            success, errors = bulk_index_documents(documents_to_index)
            
            if errors:
                logger.error(f"Errors indexing {filename}: {errors}")
                return False
            
            # Copy to upload directory for persistence
            dest_path = os.path.join(self.upload_dir, filename)
            if file_path != dest_path:
                import shutil
                shutil.copy2(file_path, dest_path)
                logger.info(f"Copied {filename} to {self.upload_dir}")
            
            logger.info(f"Successfully processed and indexed {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error processing {filename}: {str(e)}")
            return False
    
    def run(self, page_urls: List[str], pdf_pattern: str = None) -> dict:
        """
        Run the complete RAG update job
        
        Args:
            page_urls: List of URLs to scrape for PDFs
            pdf_pattern: Optional regex pattern to filter PDFs
            
        Returns:
            Dictionary with job statistics
        """
        start_time = datetime.now()
        logger.info(f"Starting RAG update job at {start_time}")
        
        stats = {
            "start_time": start_time.isoformat(),
            "scraped": 0,
            "downloaded": 0,
            "new_documents": 0,
            "skipped": 0,
            "failed": 0,
            "end_time": None,
            "duration_seconds": 0
        }
        
        try:
            # Initialize embedding model
            logger.info("Loading embedding model...")
            get_embedding_model()
            
            # Ensure OpenSearch index exists
            client = get_opensearch_client()
            create_index(client)
            
            # Get existing documents
            existing_docs = self.get_existing_documents()
            
            # Scrape PDFs from website
            logger.info(f"Scraping PDFs from {len(page_urls)} page(s)...")
            pdf_list = self.scraper.scrape_pdfs_from_multiple_pages(page_urls, pdf_pattern)
            stats["scraped"] = len(pdf_list)
            logger.info(f"Found {stats['scraped']} PDFs")
            
            # Download PDFs
            logger.info("Downloading PDFs...")
            downloaded_files = self.scraper.download_multiple_pdfs(pdf_list)
            stats["downloaded"] = len(downloaded_files)
            logger.info(f"Downloaded {stats['downloaded']} PDFs")
            
            # Process each downloaded PDF
            for file_path in downloaded_files:
                filename = os.path.basename(file_path)
                
                # Skip if already in system
                if filename in existing_docs:
                    logger.info(f"Skipping {filename} - already in system")
                    stats["skipped"] += 1
                    continue
                
                # Process and index the PDF
                success = self.process_pdf(file_path, filename)
                
                if success:
                    stats["new_documents"] += 1
                else:
                    stats["failed"] += 1
            
        except Exception as e:
            logger.error(f"Error in RAG update job: {str(e)}")
            stats["error"] = str(e)
        
        finally:
            end_time = datetime.now()
            stats["end_time"] = end_time.isoformat()
            stats["duration_seconds"] = (end_time - start_time).total_seconds()
            
            # Log summary
            logger.info("=" * 60)
            logger.info("RAG Update Job Summary")
            logger.info("=" * 60)
            logger.info(f"Start Time: {stats['start_time']}")
            logger.info(f"End Time: {stats['end_time']}")
            logger.info(f"Duration: {stats['duration_seconds']:.2f} seconds")
            logger.info(f"PDFs Found: {stats['scraped']}")
            logger.info(f"PDFs Downloaded: {stats['downloaded']}")
            logger.info(f"New Documents Indexed: {stats['new_documents']}")
            logger.info(f"Skipped (Already in System): {stats['skipped']}")
            logger.info(f"Failed: {stats['failed']}")
            logger.info("=" * 60)
        
        return stats


def main():
    """Main entry point for the cron job"""
    
    # Configuration
    CMF_BASE_URL = "https://www.cmf.tn"
    DOWNLOAD_DIR = "scraped_pdfs"
    
    # Pages to scrape (customize these based on the actual CMF website structure)
    PAGE_URLS = [
        "https://www.cmf.tn/?q=fr/indicateurs",
        "https://www.cmf.tn/?q=fr/communiques-societes",
        "https://www.cmf.tn/?q=fr/communiques-cmf",
        "https://www.cmf.tn/indicateurs-d-activit-",
        "https://www.cmf.tn/consultation-des-tats-financier-des-soci-t-s-faisant-ape",
        "https://www.cmf.tn/bulletin-officiel"
    ]
                                                                                       
    # Optional: Filter for specific PDF patterns (e.g., quarterly reports "indic")
    PDF_PATTERN = r"indic.*\.pdf"  # Matches PDFs like "indic_3trim25_alkimia.pdf"
    # Set to None to download all PDFs
    # PDF_PATTERN = None
    
    # Initialize scraper and job
    scraper = CMFPDFScraper(base_url=CMF_BASE_URL, download_dir=DOWNLOAD_DIR)
    job = RAGUpdateJob(scraper)
    
    # Run the job
    stats = job.run(PAGE_URLS, PDF_PATTERN)
    
    # Print results
    print("\n" + "=" * 60)
    print("RAG UPDATE JOB COMPLETED")
    print("=" * 60)
    print(f"New documents added: {stats['new_documents']}")
    print(f"Documents skipped: {stats['skipped']}")
    print(f"Failed: {stats['failed']}")
    print(f"Duration: {stats['duration_seconds']:.2f} seconds")
    print("=" * 60)
    
    return stats


if __name__ == "__main__":
    try:
        stats = main()
        sys.exit(0 if stats["failed"] == 0 else 1)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)
