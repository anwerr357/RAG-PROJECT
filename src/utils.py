import logging
import re

from src.constants import LOG_FILE_PATH

def setup_logging() -> None:
    """Set up logging configuration."""
    logging.basicConfig(
        filename=LOG_FILE_PATH,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        filemode='a'
    )

def clean_text(text: str) -> str:
    """Clean OCR text by removing extra spaces and newlines, hyphens and common errors"""
    # Remove hyphens at line breaks (e.g., 'exam-\nple' -> 'example')
    text = re.sub(r"(\w+)-\n(\w+)", r"\1\2", text)

    # Replace newlines within sentences with spaces
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)

    # Replace multiple newlines with a single newline
    text = re.sub(r"\n+", "\n", text)

    # Remove excessive whitespace
    text = re.sub(r"[ \t]+", " ", text)

    cleaned_text = text.strip()
    logging.info("Text cleaned.")
    return cleaned_text

def chunk_text(text: str, chunk_size: int, overlap: int = 100) -> list[str]:
    """Chunk text into smaller pieces with specified chunk size and overlap."""
    cleaned_text = clean_text(text)
    words = cleaned_text.split()
    
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap  # Move start forward with overlap
    logging.info(f"Text chunked into {len(chunks)} pieces.")
    return chunks
