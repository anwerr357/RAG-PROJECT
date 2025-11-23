"""
Web scraper module for downloading PDFs from CMF website
Uses BeautifulSoup for simple and efficient HTML parsing
"""
import logging
import os
import re
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
import subprocess

import requests
from bs4 import BeautifulSoup

from src.utils import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


class CMFPDFScraper:
    """Scraper for CMF (Conseil du Marché Financier) website PDFs"""
    def __init__(self, base_url: str = "https://www.cmf.tn", download_dir: str = "scraped_pdfs"):
        """
        Initialize the CMF PDF scraper
        
        Args:
            base_url: Base URL of the CMF website
            download_dir: Directory to save downloaded PDFs
        """
        self.base_url = base_url
        self.download_dir = download_dir
        os.makedirs(self.download_dir, exist_ok=True)
        logger.info(f"CMF PDF Scraper initialized with download directory: {download_dir}")
    
    def scrape_pdfs_from_page(self, page_url: str, pdf_pattern: Optional[str] = None, follow_links: bool = True) -> List[Dict[str, str]]:
        """
        Scrape PDF links from a specific page using BeautifulSoup
        
        Args:
            page_url: URL of the page to scrape
            pdf_pattern: Optional regex pattern to filter PDF URLs
            follow_links: If True, follow detail page links to find PDFs (for CMF structure)
            
        Returns:
            List of dictionaries containing PDF info (url, filename, title)
        """
        pdf_links = []
        detail_page_links = []
        seen_pdf_urls = set()
        
        try:
            logger.info(f"Scraping page: {page_url}")
            response = requests.get(page_url, timeout=30)
            
            # CMF website returns 404 for some pages but still has content
            # Only check for actual connection errors
            if response.status_code >= 500:
                response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all links
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                
                # Check if link is a PDF
                if '.pdf' in href.lower():
                    # Make absolute URL
                    if href.startswith('http'):
                        absolute_url = href
                    else:
                        absolute_url = urljoin(self.base_url, href)
                    
                    # Apply pattern filter if provided
                    if pdf_pattern and not re.search(pdf_pattern, absolute_url, re.IGNORECASE):
                        continue
                    
                    # Skip duplicates
                    if absolute_url in seen_pdf_urls:
                        continue
                    seen_pdf_urls.add(absolute_url)
                    
                    # Extract filename
                    filename = os.path.basename(urlparse(absolute_url).path)
                    
                    # Get link text as title
                    title = a_tag.get_text(strip=True)
                    if not title:
                        title = filename
                    
                    pdf_links.append({
                        'url': absolute_url,
                        'filename': filename,
                        'title': title
                    })
                    logger.info(f"Found PDF: {filename}")
                
                # For CMF: collect detail page links (e.g., /?q=alkimia-3-eme-trimestre-2025)
                elif follow_links and href.startswith('/?q=') and 'trimestre' in href.lower():
                    detail_url = urljoin(self.base_url, href)
                    if detail_url not in detail_page_links:
                        detail_page_links.append(detail_url)
            
            logger.info(f"Direct PDFs found: {len(pdf_links)}")
            
            # Follow detail page links to find more PDFs
            if follow_links and detail_page_links:
                logger.info(f"Following {len(detail_page_links)} detail page links...")
                for detail_url in detail_page_links:
                    try:
                        detail_pdfs = self.scrape_pdfs_from_page(detail_url, pdf_pattern, follow_links=False)
                        pdf_links.extend(detail_pdfs)
                    except Exception as e:
                        logger.error(f"Error scraping detail page {detail_url}: {str(e)}")
            
            logger.info(f"Total PDFs found on page: {len(pdf_links)}")
            
        except Exception as e:
            logger.error(f"Error scraping page {page_url}: {str(e)}")
        
        return pdf_links
    
    def scrape_pdfs_from_multiple_pages(self, page_urls: List[str], pdf_pattern: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Scrape PDFs from multiple pages
        
        Args:
            page_urls: List of URLs to scrape
            pdf_pattern: Optional regex pattern to filter PDF URLs
            
        Returns:
            Combined list of PDF info from all pages (deduplicated)
        """
        all_pdfs = []
        seen_urls = set()
        
        for page_url in page_urls:
            pdfs = self.scrape_pdfs_from_page(page_url, pdf_pattern)
            # Deduplicate as we go
            for pdf in pdfs:
                if pdf['url'] not in seen_urls:
                    all_pdfs.append(pdf)
                    seen_urls.add(pdf['url'])
        
        logger.info(f"Total unique PDFs found: {len(all_pdfs)}")
        
        return all_pdfs
    
    def download_pdf(self, pdf_url: str, filename: Optional[str] = None) -> Optional[str]:
        """
        Download a single PDF file
        
        Args:
            pdf_url: URL of the PDF to download
            filename: Optional custom filename (will use URL filename if not provided)
            
        Returns:
            Path to downloaded file or None if download failed
        """
        try:
            if not filename:
                filename = os.path.basename(urlparse(pdf_url).path)
            
            file_path = os.path.join(self.download_dir, filename)
            
            # Check if file already exists
            if os.path.exists(file_path):
                logger.info(f"File already exists: {filename}")
                return file_path
            
            logger.info(f"Downloading {filename} from {pdf_url}")
            response = requests.get(pdf_url, timeout=30, stream=True)
            response.raise_for_status()
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Successfully downloaded: {filename}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error downloading {pdf_url}: {str(e)}")
            return None
    
    def download_multiple_pdfs(self, pdf_list: List[Dict[str, str]]) -> List[str]:
        """
        Download multiple PDFs
        
        Args:
            pdf_list: List of PDF info dictionaries from scraping
            
        Returns:
            List of successfully downloaded file paths
        """
        downloaded_files = []
        
        for pdf_info in pdf_list:
            file_path = self.download_pdf(pdf_info['url'], pdf_info['filename'])
            if file_path:
                downloaded_files.append(file_path)
        
        logger.info(f"Successfully downloaded {len(downloaded_files)} out of {len(pdf_list)} PDFs")
        return downloaded_files
    
    def scrape_and_download(self, page_urls: List[str], pdf_pattern: Optional[str] = None) -> List[str]:
        """
        Complete workflow: scrape PDFs from pages and download them
        
        Args:
            page_urls: List of URLs to scrape for PDFs
            pdf_pattern: Optional regex pattern to filter PDF URLs
            
        Returns:
            List of downloaded file paths
        """
        # Scrape PDF links
        pdf_list = self.scrape_pdfs_from_multiple_pages(page_urls, pdf_pattern)
        
        # Download PDFs
        downloaded_files = self.download_multiple_pdfs(pdf_list)
        
        return downloaded_files
    
    def get_downloaded_files(self) -> List[str]:
        """
        Get list of all downloaded PDF files
        
        Returns:
            List of file paths in download directory
        """
        files = []
        for filename in os.listdir(self.download_dir):
            if filename.endswith('.pdf'):
                files.append(os.path.join(self.download_dir, filename))
        return files


def main():
    """Example usage of the scraper"""
    # Initialize scraper
    scraper = CMFPDFScraper(base_url="https://www.cmf.tn", download_dir="scraped_pdfs")
    
    # Define pages to scrape
    page_urls = [
        "https://www.cmf.tn/?q=fr/indicateurs",
        "https://www.cmf.tn/?q=fr/communiques-societes",
        "https://www.cmf.tn/?q=fr/communiques-cmf",
    ]
    
    # Optional: Filter for specific PDF patterns (e.g., only "indic" PDFs)
    # pdf_pattern = r"indic.*\.pdf"
    pdf_pattern = None  # Download all PDFs
    
    # Scrape and download
    downloaded_files = scraper.scrape_and_download(page_urls, pdf_pattern)
    
    print(f"\nDownloaded {len(downloaded_files)} files:")
    for file_path in downloaded_files:
        print(f"  - {file_path}")
    subprocess.run(['PYTHONPATH=.','python3', 'pages/upload-docs.py'])


if __name__ == "__main__":
    main()
