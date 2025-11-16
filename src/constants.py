import os
from dotenv import load_dotenv

load_dotenv()

EMBEDDING_MODEL_PATH = "sentence-transformers/all-mpnet-base-v2"
ASSYMETRIC_EMBEDDING = False
EMBEDDING_DIMENSION = 768
TEXT_CHUNK_SIZE = 300

OLLAMA_MODEL_NAME = "llama3.2:1b"

# Logging
LOG_FILE_PATH = "logs/app.log"

# OpenSearch settings
OPENSEARCH_INDEX = "documents"
OPENSEARCH_HOST = os.getenv("OPENSEARCH_HOST", "localhost")
OPENSEARCH_PORT = int(os.getenv("OPENSEARCH_PORT", 9200))