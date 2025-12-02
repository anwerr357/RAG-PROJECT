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

# Style of each page
CHAT_BOT_STYLE = """
    <style>
    /* Main background and text colors */
    body {  color: #002B5B; }
    .sidebar .sidebar-content { background-color: #006d77; color: white; padding: 20px; border-right: 2px solid #003d5c; }
    .sidebar h2, .sidebar h4 { color: white; }
    .block-container {  border-radius: 10px; padding: 20px; box-shadow: 0px 4px 12px rgba(0, 0, 0, 0.1); }
    .footer-text { font-size: 1.1rem; font-weight: bold; color: black; text-align: center; margin-top: 10px; }
    .stButton button { background-color: #118ab2; color: white; border-radius: 5px; padding: 10px 20px; font-size: 16px; }
    .stButton button:hover { background-color: #07a6c2; color: white; }
    h1, h2, h3, h4 { color: #006d77; }
    .stChatMessage { color: #006d77; padding: 10px; border-radius: 5px; margin-bottom: 10px; }
    .stChatMessage.user { background-color: #118ab2; color: white; }
    </style>
    """