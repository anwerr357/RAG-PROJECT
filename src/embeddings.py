import logging
from sentence_transformers import SentenceTransformer
from typing import List, Any
import numpy as np
import streamlit as st

from src.constants import EMBEDDING_MODEL_PATH
from src.utils import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

@st.cache_resource(show_spinner=False)
def get_embedding_model() -> SentenceTransformer:
    """Load and return the embedding model"""
    logger.info(f"Loading embedding model from {EMBEDDING_MODEL_PATH}")
    return SentenceTransformer(EMBEDDING_MODEL_PATH)

def generate_embeddings(chunks: List[str]) -> List[np.ndarray[Any, Any]]:
    """Generate embeddings for a list of text chunks"""
    model = get_embedding_model()
    logger.info(f"Generating embeddings for {len(chunks)} chunks")
    embeddings = model.encode(chunks, show_progress_bar=True)
    logger.info(f"Generated embeddings for {len(chunks)} chunks")
    return embeddings