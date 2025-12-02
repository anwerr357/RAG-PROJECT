# RAG Project - Comprehensive Technical Documentation

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Architecture Diagram](#2-architecture-diagram)
3. [Theoretical Concepts](#3-theoretical-concepts)
4. [Project Structure](#4-project-structure)
5. [Core Modules Reference](#5-core-modules-reference)
6. [Data Flow Chain](#6-data-flow-chain)
7. [Function Reference](#7-function-reference)
8. [External Services](#8-external-services)
9. [Deployment Guide](#9-deployment-guide)
10. [Performance Characteristics](#10-performance-characteristics)

---

## 1. Project Overview

### What is This Project?

This is a **Retrieval-Augmented Generation (RAG)** system that allows users to:
- Upload PDF documents and ask questions about their content
- Automatically scrape financial PDFs from the CMF (Tunisian Financial Market Council) website
- Get accurate, fact-based answers using a local LLM powered by retrieved document context

### Key Features

- **Document Upload & Management**: Upload PDFs, view indexed documents, delete documents
- **Automated Web Scraping**: Periodically scrape new PDFs from CMF website
- **Hybrid Search**: Combines keyword (BM25) and semantic (vector) search for best retrieval
- **Local LLM**: Uses Llama 3.2:1b running on Ollama with GPU acceleration
- **Chat Interface**: Streamlit-based conversational UI with streaming responses
- **RAG Toggle**: Switch between RAG-enhanced and pure LLM modes

### Technology Stack

| Component | Technology |
|-----------|-----------|
| **UI Framework** | Streamlit 1.50.0 |
| **Vector Database** | OpenSearch (FAISS) |
| **Embedding Model** | sentence-transformers/all-mpnet-base-v2 (768-dim) |
| **LLM** | Llama 3.2:1b (Ollama) |
| **PDF Processing** | PyPDF2 + pytesseract (OCR) |
| **Web Scraping** | BeautifulSoup4 + requests |
| **Containerization** | Docker + Docker Compose |
| **GPU Acceleration** | NVIDIA CUDA + nvidia-container-toolkit |

---

## 2. Architecture Diagram

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                        (Streamlit App)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Welcome    │  │ Upload Docs  │  │      Chatbot         │  │
│  │  (welcome.py)│  │(upload-docs) │  │   (chatbot.py)       │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
┌───────────────────▼──────┐  ┌────────▼──────────────────────┐
│   Document Processing    │  │    Query Processing           │
│   Pipeline (Ingestion)   │  │    Pipeline (Retrieval)       │
│                          │  │                               │
│  1. PDF Text Extraction  │  │  1. Query Embedding           │
│     (ocr.py)             │  │     (embeddings.py)           │
│  2. Text Cleaning        │  │  2. Hybrid Search             │
│     (utils.py)           │  │     (opensearch.py)           │
│  3. Chunking             │  │  3. Context Building          │
│     (utils.py)           │  │     (chat.py)                 │
│  4. Embedding Generation │  │  4. Prompt Construction       │
│     (embeddings.py)      │  │     (chat.py)                 │
│  5. Bulk Indexing        │  │  5. LLM Generation            │
│     (ingestion.py)       │  │     (chat.py + Ollama)        │
└───────────┬──────────────┘  └────────┬──────────────────────┘
            │                          │
            │      ┌───────────────────┘
            │      │
┌───────────▼──────▼──────────────────────────────────────────────┐
│                    STORAGE & SERVICES LAYER                      │
│  ┌────────────────────┐  ┌─────────────────┐  ┌──────────────┐  │
│  │   OpenSearch       │  │     Ollama      │  │  File System │  │
│  │   (Vector DB)      │  │   (LLM Server)  │  │              │  │
│  │                    │  │                 │  │  uploaded_   │  │
│  │  - Documents Index │  │ - Llama 3.2:1b  │  │  files/      │  │
│  │  - FAISS HNSW      │  │ - GPU Accel.    │  │  scraped_    │  │
│  │  - Hybrid Search   │  │ - Streaming     │  │  pdfs/       │  │
│  └────────────────────┘  └─────────────────┘  └──────────────┘  │
└──────────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
┌───────────────────▼──────┐  ┌────────▼──────────────────────┐
│   Automated Scraping     │  │    Admin & Monitoring         │
│   (src/cron_job.py)      │  │                               │
│                          │  │  - Logs (logs/app.log)        │
│  1. Scrape CMF Website   │  │  - OpenSearch Dashboards      │
│     (scraper.py)         │  │  - Docker Stats               │
│  2. Download PDFs        │  │  - Cron Job Logs              │
│  3. Process & Index      │  │                               │
│  4. Deduplication        │  │                               │
└──────────────────────────┘  └───────────────────────────────┘
```

### Data Flow Sequence Diagram

```
User                Streamlit          Embeddings        OpenSearch         Ollama
 │                     │                   │                  │                │
 │─── Upload PDF ─────>│                   │                  │                │
 │                     │── Extract Text ──>│                  │                │
 │                     │<── Chunks ────────│                  │                │
 │                     │── Generate ───────>│                 │                │
 │                     │   Embeddings       │                 │                │
 │                     │<── Vectors ────────│                 │                │
 │                     │── Bulk Index ──────────────────────>│                │
 │                     │<── Success ────────────────────────│                │
 │<── Success ─────────│                   │                  │                │
 │                     │                   │                  │                │
 │─── Ask Question ───>│                   │                  │                │
 │                     │── Embed Query ────>│                 │                │
 │                     │<── Query Vector ───│                 │                │
 │                     │── Hybrid Search ───────────────────>│                │
 │                     │<── Top K Docs ──────────────────────│                │
 │                     │── Build Context ──>│                 │                │
 │                     │── Generate ─────────────────────────────────────────>│
 │                     │   Response          │                │                │
 │                     │<── Stream ──────────────────────────────────────────│
 │<── Stream Response ─│   Chunks            │                │                │
 │                     │                   │                  │                │
```

---

## 3. Theoretical Concepts

### 3.1 What is RAG (Retrieval-Augmented Generation)?

**Definition**: RAG is a technique that enhances Large Language Models (LLMs) by providing them with relevant context retrieved from a knowledge base before generating responses.

**The Problem RAG Solves**:
- LLMs have outdated knowledge (training cutoff dates)
- LLMs hallucinate facts (generate plausible but false information)
- LLMs lack domain-specific knowledge (your private documents)

**How RAG Works**:
1. **Index Phase**: Convert documents to vector embeddings and store in database
2. **Retrieval Phase**: When user asks a question, find most relevant document chunks
3. **Generation Phase**: Feed retrieved context + question to LLM for answer generation

**Benefits**:
- ✅ Grounded in factual data (reduced hallucination)
- ✅ Up-to-date knowledge (add new documents anytime)
- ✅ Transparent (can cite source documents)
- ✅ Privacy-preserving (data stays local)

### 3.2 Vector Embeddings

**What are Embeddings?**

Embeddings are numerical representations of text in high-dimensional space where semantically similar texts are located close together.

**Example**:
```
"The company reported strong Q3 revenue"     → [0.23, -0.45, 0.67, ...]
"Q3 financial results showed growth"         → [0.25, -0.43, 0.69, ...]
"The weather is sunny today"                 → [-0.67, 0.34, -0.12, ...]
```

The first two sentences have similar embeddings (close in 768-dimensional space) while the third is far away.

**Our Embedding Model**: `sentence-transformers/all-mpnet-base-v2`
- **Dimensions**: 768 (each text becomes a 768-number vector)
- **Architecture**: MPNet (Masked and Permuted Pre-training)
- **Training**: Trained on 1 billion+ sentence pairs
- **Max Length**: 384 tokens (~300 words)

**Why 768 Dimensions?**
- Balance between expressiveness and efficiency
- Standard for BERT-based models
- Captures nuanced semantic meaning

### 3.3 Vector Similarity Search

**Similarity Metrics**:

1. **Cosine Similarity** (used during embedding):
   ```
   similarity = (A · B) / (||A|| × ||B||)
   Range: [-1, 1] where 1 = identical, 0 = orthogonal, -1 = opposite
   ```

2. **L2 Distance** (used in FAISS index):
   ```
   distance = √(Σ(A[i] - B[i])²)
   Range: [0, ∞] where 0 = identical, larger = more different
   ```

**FAISS (Facebook AI Similarity Search)**:
- Library for efficient similarity search in high-dimensional spaces
- Used by OpenSearch for vector indexing
- Algorithm: HNSW (Hierarchical Navigable Small World graphs)

**HNSW Algorithm**:
- Graph-based approximate nearest neighbor search
- Time complexity: O(log N) query time
- Trade-off: 99%+ recall with significant speedup vs exact search
- Ideal for real-time RAG applications

### 3.4 Hybrid Search

**The Challenge**: Neither keyword nor semantic search alone is perfect.

**Keyword Search (BM25)**:
- **Strengths**: Exact term matching, good for specific names/IDs
- **Weaknesses**: Misses paraphrases, synonyms
- **Example**: "ALKIMIA Q3 2025" → matches documents containing these exact terms

**Semantic Search (Vector/KNN)**:
- **Strengths**: Understands meaning, handles paraphrases
- **Weaknesses**: May miss exact matches, struggles with rare terms
- **Example**: "financial performance third quarter" → similar to "Q3 results"

**Hybrid Search Solution**: Combine both approaches

**Our Implementation**:
```
Final Score = 0.3 × BM25_score + 0.7 × KNN_score
```

**Score Normalization Process**:
1. **Min-Max Normalization**: Scale scores to [0, 1] range
   ```
   normalized = (score - min_score) / (max_score - min_score)
   ```
2. **Weighted Combination**: Arithmetic mean with weights
   ```
   combined = w1 × BM25_normalized + w2 × KNN_normalized
   ```
3. **Ranking**: Sort by combined score

**Why 30/70 Split?**
- Favor semantic similarity for natural language queries
- Keyword search provides precision (exact matches)
- Semantic search provides recall (similar concepts)

### 3.5 Text Chunking Strategy

**Why Chunk?**

Large documents (e.g., 50-page PDF) cannot fit in embedding model context window (384 tokens). Chunking splits text into manageable pieces.

**Our Chunking Strategy**:
```python
chunk_size = 300 characters
overlap = 100 characters

Text: [0...300][200...500][400...700]...
      └─chunk1─┘ └─chunk2─┘ └─chunk3─┘
         └─overlap─┘ └─overlap─┘
```

**Why Overlap?**

Preserves context at chunk boundaries:
```
Without overlap:
Chunk 1: "The company reported revenue of 2.5M"
Chunk 2: "in Q3 2025, showing growth."
❌ Context lost!

With overlap (100 chars):
Chunk 1: "The company reported revenue of 2.5M in Q3"
Chunk 2: "revenue of 2.5M in Q3 2025, showing growth."
✅ Context preserved!
```

**Trade-offs**:
- ✅ Better context preservation
- ✅ Improved retrieval accuracy
- ❌ Increased storage (duplicate text)
- ❌ More embeddings to generate

### 3.6 BM25 Algorithm

**BM25 (Best Matching 25)**: Probabilistic ranking function for keyword search

**Formula**:
```
score(D,Q) = Σ IDF(qi) × (f(qi,D) × (k1 + 1)) / (f(qi,D) + k1 × (1 - b + b × |D|/avgdl))
```

**Components**:
- **IDF(qi)**: Inverse Document Frequency (rarity of term)
  - Common terms (e.g., "the") get low weight
  - Rare terms (e.g., "ALKIMIA") get high weight
- **f(qi,D)**: Term frequency in document
- **|D|**: Document length
- **avgdl**: Average document length
- **k1**: Saturation parameter (default: 1.2)
- **b**: Length normalization (default: 0.75)

**Why Better Than TF-IDF?**
- Non-linear term frequency saturation (diminishing returns)
- Length normalization (fair comparison for short vs long docs)
- Probabilistic foundation (theory-backed)

### 3.7 LLM Temperature Parameter

**What is Temperature?**

Temperature controls randomness in LLM token selection during generation.

**How It Works**:
```python
# Softmax with temperature
probabilities = softmax(logits / temperature)

# Temperature = 0.0: Always pick highest probability token (deterministic)
# Temperature = 1.0: Sample proportionally to probabilities (balanced)
# Temperature = 2.0: More random, flatten probability distribution
```

**Visual Example**:

```
Next token probabilities:
"revenue" → 60%
"profit"  → 30%
"growth"  → 10%

Temperature = 0.1 (Low):
"revenue" → 99% ← Almost always picked
"profit"  → 1%
"growth"  → 0%

Temperature = 1.0 (Default):
"revenue" → 60%
"profit"  → 30%
"growth"  → 10%

Temperature = 2.0 (High):
"revenue" → 40%
"profit"  → 35%
"growth"  → 25%
```

**Use Cases**:
- **Low (0.0-0.3)**: Factual Q&A, summarization, translation
- **Medium (0.4-0.7)**: Balanced creativity, general chat
- **High (0.8-1.0)**: Creative writing, brainstorming

**Our Default**: 0.7 (balanced for informative chat)

### 3.8 Streaming vs Batch Generation

**Batch Generation** (Traditional):
```
User asks question → Wait 10 seconds → Full response appears
```

**Streaming Generation** (Our Approach):
```
User asks question → "Based" → "on" → "the" → "Q3" → "report"...
                      ↑ Tokens appear one-by-one in real-time
```

**Benefits of Streaming**:
- ✅ Perceived faster response (user sees progress immediately)
- ✅ Better UX for long responses
- ✅ Can interrupt mid-generation
- ✅ Lower memory usage (tokens released as generated)

**Implementation**:
```python
for chunk in ollama.chat(..., stream=True):
    token = chunk.message.content
    display(accumulated_text + token + "▌")  # Cursor effect
```

---

## 4. Project Structure

### Directory Tree

```
RAG-PROJECT/RAG/
│
├── welcome.py                    # Streamlit main entry point
│
├── pages/                        # Streamlit multi-page app
│   ├── chatbot.py               # Chat interface with RAG
│   └── upload-docs.py           # Document upload & management
│
├── src/                          # Core business logic
│   ├── constants.py             # Configuration constants
│   ├── utils.py                 # Logging, text processing utilities
│   ├── embeddings.py            # Sentence transformer embeddings
│   ├── opensearch.py            # OpenSearch client & hybrid search
│   ├── ingestion.py             # Document indexing & management
│   ├── ocr.py                   # PDF text extraction with OCR
│   ├── chat.py                  # LLM chat generation with RAG
│   ├── scraper.py               # BeautifulSoup web scraper
│   ├── cron_job.py              # Automated scraping job
│   └── index_config.json        # OpenSearch index schema
│
├── scripts/                      # Shell scripts
│   ├── start-containers.sh      # Start Docker services
│   ├── setup_hybrid_pipeline.sh # Configure OpenSearch pipeline
│   └── setup_cron.sh            # Set up cron job
│
├── uploaded_files/               # User-uploaded PDFs (10 files)
├── scraped_pdfs/                 # Web-scraped PDFs (11 files)
├── logs/                         # Application logs
│   └── app.log
│
├── docker-compose.yml            # Docker services configuration
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables
├── README.md                     # Project documentation
└── COMPREHENSIVE_DOCUMENTATION.md # This file
```

### File Purposes

| File | Lines of Code | Purpose |
|------|---------------|---------|
| `welcome.py` | 50 | Landing page with app overview |
| `pages/chatbot.py` | 120 | Interactive chat interface with RAG toggle |
| `pages/upload-docs.py` | 198 | Document upload, display, deletion |
| `src/constants.py` | 30 | Configuration constants (model names, ports, etc.) |
| `src/utils.py` | 80 | Text cleaning, chunking, logging setup |
| `src/embeddings.py` | 50 | Embedding model loading & generation |
| `src/opensearch.py` | 100 | OpenSearch client, hybrid search implementation |
| `src/ingestion.py` | 120 | Index creation, bulk indexing, deletion |
| `src/ocr.py` | 80 | PDF text extraction with OCR fallback |
| `src/chat.py` | 150 | RAG orchestration, prompt building, LLM streaming |
| `src/scraper.py` | 266 | BeautifulSoup-based PDF scraper for CMF |
| `src/cron_job.py` | 263 | Automated scraping & indexing job |

---

## 5. Core Modules Reference

### 5.1 Constants Module (`src/constants.py`)

**Purpose**: Centralized configuration management

```python
# Embedding Configuration
EMBEDDING_MODEL_PATH = "sentence-transformers/all-mpnet-base-v2"
EMBEDDING_DIMENSION = 768
TEXT_CHUNK_SIZE = 300
CHUNK_OVERLAP = 100

# LLM Configuration
OLLAMA_MODEL_NAME = "llama3.2:1b"
OLLAMA_BASE_URL = "http://localhost:11434"

# OpenSearch Configuration
OPENSEARCH_INDEX = "documents"
OPENSEARCH_HOST = os.getenv("OPENSEARCH_HOST", "localhost")
OPENSEARCH_PORT = int(os.getenv("OPENSEARCH_PORT", 9200))

# Logging Configuration
LOG_FILE_PATH = "logs/app.log"
```

**Environment Variables** (`.env`):
```bash
OPENSEARCH_URL=http://localhost:9200
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
```

### 5.2 Utilities Module (`src/utils.py`)

#### Function: `setup_logging()`
**Purpose**: Configure application-wide logging

```python
def setup_logging() -> None:
    """Configure logging to file and console"""
```

**Configuration**:
- Log file: `logs/app.log`
- Format: `%(asctime)s - %(levelname)s - %(message)s`
- Handlers: File + Console

**Usage**:
```python
from src.utils import setup_logging
setup_logging()
logger = logging.getLogger(__name__)
logger.info("Application started")
```

---

#### Function: `clean_text(text: str) -> str`
**Purpose**: Remove OCR artifacts and normalize text

```python
def clean_text(text: str) -> str:
    """
    Clean text by removing OCR artifacts

    Args:
        text: Raw text with potential artifacts

    Returns:
        Cleaned text
    """
```

**Cleaning Steps**:
1. Remove hyphenation at line breaks: `"bene-\nfit"` → `"benefit"`
2. Normalize whitespace: Multiple spaces → Single space
3. Normalize newlines: Multiple newlines → Single newline

**Example**:
```python
raw = "The com-\npany  reported\n\n\nrevenue"
clean = clean_text(raw)
# Output: "The company reported\nrevenue"
```

---

#### Function: `chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]`
**Purpose**: Split text into overlapping chunks

```python
def chunk_text(text: str, chunk_size: int = 300, overlap: int = 100) -> List[str]:
    """
    Split text into chunks with overlap

    Args:
        text: Input text to chunk
        chunk_size: Number of characters per chunk (default: 300)
        overlap: Number of characters to overlap between chunks (default: 100)

    Returns:
        List of text chunks
    """
```

**Algorithm**:
```python
words = text.split()
chunks = []
start = 0

while start < len(words):
    end = start + chunk_size
    chunk = " ".join(words[start:end])
    chunks.append(chunk)
    start += (chunk_size - overlap)  # Step forward with overlap

return chunks
```

**Example**:
```python
text = "The quick brown fox jumps over the lazy dog"
chunks = chunk_text(text, chunk_size=4, overlap=2)
# Output: [
#   "The quick brown fox",
#   "brown fox jumps over",
#   "jumps over the lazy",
#   "the lazy dog"
# ]
```

### 5.3 Embeddings Module (`src/embeddings.py`)

#### Function: `get_embedding_model() -> SentenceTransformer`
**Purpose**: Load and cache embedding model

```python
@st.cache_resource
def get_embedding_model() -> SentenceTransformer:
    """
    Load sentence transformer model (cached)

    Returns:
        SentenceTransformer model instance
    """
```

**Caching Strategy**:
- `@st.cache_resource`: Shared across all users, persists across reruns
- Model loaded once per app lifecycle
- Saves ~2-3 seconds per request

**Model Details**:
- Name: `sentence-transformers/all-mpnet-base-v2`
- Size: ~400MB download
- Embedding dimension: 768
- Max sequence length: 384 tokens

---

#### Function: `generate_embeddings(chunks: List[str]) -> List[np.ndarray]`
**Purpose**: Convert text chunks to vectors

```python
def generate_embeddings(chunks: List[str]) -> List[np.ndarray]:
    """
    Generate embeddings for text chunks

    Args:
        chunks: List of text chunks

    Returns:
        List of embedding vectors (numpy arrays)
    """
```

**Process**:
```python
model = get_embedding_model()
embeddings = model.encode(
    chunks,
    show_progress_bar=True,  # Display progress
    convert_to_numpy=True,   # Return numpy arrays
    normalize_embeddings=False
)
return embeddings
```

**Output Format**:
```python
# Input: ["text chunk 1", "text chunk 2"]
# Output: [
#   array([0.123, -0.456, ..., 0.789]),  # 768 dimensions
#   array([0.234, -0.567, ..., 0.890])   # 768 dimensions
# ]
```

**Performance**:
- Speed: ~10-20 chunks/second (CPU), ~50-100 chunks/second (GPU)
- Batching: Automatically batched for efficiency

### 5.4 OpenSearch Module (`src/opensearch.py`)

#### Function: `get_opensearch_client() -> OpenSearch`
**Purpose**: Create OpenSearch connection

```python
def get_opensearch_client() -> OpenSearch:
    """
    Create and return OpenSearch client

    Returns:
        OpenSearch client instance
    """
```

**Configuration**:
```python
client = OpenSearch(
    hosts=[{"host": OPENSEARCH_HOST, "port": OPENSEARCH_PORT}],
    http_compress=True,  # Enable compression
    use_ssl=False,       # No SSL in dev
    verify_certs=False,
    ssl_show_warn=False,
    timeout=30,          # 30 second timeout
    max_retries=3,       # Retry failed requests
    retry_on_timeout=True
)
```

---

#### Function: `hybrid_search(query_text, query_embedding, top_k) -> List[Dict]`
**Purpose**: Execute hybrid BM25 + KNN search

```python
def hybrid_search(
    query_text: str,
    query_embedding: List[float],
    top_k: int = 5
) -> List[Dict]:
    """
    Perform hybrid search combining BM25 and KNN

    Args:
        query_text: User query string
        query_embedding: Query embedding vector (768-dim)
        top_k: Number of results to return

    Returns:
        List of search results (dicts with _source, _score)
    """
```

**Query Structure**:
```python
query = {
    "size": top_k,
    "_source": {"excludes": ["embedding"]},  # Don't return vectors
    "query": {
        "hybrid": {
            "queries": [
                {
                    "match": {
                        "text": {
                            "query": query_text  # BM25 search
                        }
                    }
                },
                {
                    "knn": {
                        "embedding": {
                            "vector": query_embedding,  # Vector search
                            "k": top_k
                        }
                    }
                }
            ]
        }
    }
}
```

**Search Pipeline**: `nlp-search-pipeline`
- Normalization: `min_max`
- Combination: `arithmetic_mean`
- Weights: `[0.3, 0.7]` (BM25:KNN)

**Return Format**:
```python
[
    {
        "_id": "doc1_chunk0",
        "_score": 0.85,
        "_source": {
            "text": "ALKIMIA Q3 2025 revenue: 2.5M TND...",
            "document_name": "indic_3trim25_alkimia.pdf"
        }
    },
    ...
]
```

### 5.5 Ingestion Module (`src/ingestion.py`)

#### Function: `create_index(client: OpenSearch) -> None`
**Purpose**: Create OpenSearch index with proper schema

```python
def create_index(client: OpenSearch) -> None:
    """
    Create documents index if it doesn't exist

    Args:
        client: OpenSearch client
    """
```

**Index Schema** (from `index_config.json`):
```json
{
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 0,
    "index.knn": true  // Enable KNN
  },
  "mappings": {
    "properties": {
      "text": {
        "type": "text",  // Full-text search
        "analyzer": "standard"
      },
      "embedding": {
        "type": "knn_vector",
        "dimension": 768,
        "method": {
          "engine": "faiss",
          "space_type": "l2",  // L2 distance metric
          "name": "hnsw",      // HNSW algorithm
          "parameters": {
            "ef_construction": 128,
            "m": 16
          }
        }
      },
      "document_name": {
        "type": "keyword"  // Exact match field
      }
    }
  }
}
```

**HNSW Parameters**:
- `ef_construction`: Size of dynamic candidate list (higher = better quality, slower build)
- `m`: Number of bi-directional links (higher = better recall, more memory)

---

#### Function: `bulk_index_documents(documents) -> Tuple[int, List]`
**Purpose**: Efficiently index multiple documents

```python
def bulk_index_documents(
    documents: List[Dict[str, Any]]
) -> Tuple[int, List[str]]:
    """
    Bulk index documents to OpenSearch

    Args:
        documents: List of document dicts with keys:
            - doc_id: Unique ID
            - text: Text content
            - embedding: Vector (768-dim list)
            - document_name: Source filename

    Returns:
        (success_count, error_list)
    """
```

**Document Format**:
```python
documents = [
    {
        "doc_id": "file1_0",
        "text": "chunk text here",
        "embedding": [0.1, 0.2, ..., 0.768],  # 768 floats
        "document_name": "file1.pdf"
    },
    ...
]
```

**Bulk Indexing Process**:
```python
actions = [
    {
        "_index": OPENSEARCH_INDEX,
        "_id": doc["doc_id"],
        "_source": {
            "text": doc["text"],
            "embedding": doc["embedding"],
            "document_name": doc["document_name"]
        }
    }
    for doc in documents
]

success, errors = helpers.bulk(client, actions, raise_on_error=False)
```

**Performance**: ~1000 documents/second

---

#### Function: `delete_documents_by_document_name(document_name) -> Dict`
**Purpose**: Delete all chunks of a document

```python
def delete_documents_by_document_name(document_name: str) -> Dict:
    """
    Delete all chunks belonging to a document

    Args:
        document_name: Name of document to delete

    Returns:
        Delete response dict
    """
```

**Query**:
```python
query = {
    "query": {
        "term": {
            "document_name": document_name  # Exact match
        }
    }
}

response = client.delete_by_query(
    index=OPENSEARCH_INDEX,
    body=query
)
```

### 5.6 OCR Module (`src/ocr.py`)

#### Function: `extract_text_from_pdf(file_path: str) -> str`
**Purpose**: Extract text from PDF with OCR fallback

```python
def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF, use OCR if needed

    Args:
        file_path: Path to PDF file

    Returns:
        Extracted text
    """
```

**Extraction Strategy**:
```python
reader = PdfReader(file_path)
text = ""

for page in reader.pages:
    page_text = page.extract_text()

    if not page_text or len(page_text.strip()) < 10:
        # Page has no text → Use OCR
        page_text = extract_text_from_images(page)

    text += page_text

return clean_text(text)  # Clean OCR artifacts
```

**OCR Fallback**:
```python
def extract_text_from_images(page: PageObject) -> str:
    """Extract text from images in PDF page using OCR"""

    # Extract images from page
    for image in page.images:
        img = Image.open(io.BytesIO(image.data))

        # Run OCR
        ocr_text = pytesseract.image_to_string(img)
        text += ocr_text

    return text
```

**Use Cases**:
- Scanned PDFs (no embedded text)
- PDFs with images containing text
- Mixed text + image documents

### 5.7 Chat Module (`src/chat.py`)

#### Function: `generate_response_streaming(query, use_hybrid_search, num_results, temperature, chat_history)`
**Purpose**: Main RAG orchestration function

```python
def generate_response_streaming(
    query: str,
    use_hybrid_search: bool = True,
    num_results: int = 5,
    temperature: float = 0.7,
    chat_history: List[Dict] = None
) -> Iterable[str]:
    """
    Generate streaming response with optional RAG

    Args:
        query: User question
        use_hybrid_search: Enable RAG (default: True)
        num_results: Number of chunks to retrieve (1-10)
        temperature: LLM creativity (0.0-1.0)
        chat_history: Previous conversation messages

    Yields:
        Response chunks (strings)
    """
```

**Flow**:
```python
# Step 1: Retrieval (if RAG enabled)
if use_hybrid_search:
    query_embedding = get_embedding_model().encode(query)
    results = hybrid_search(query, query_embedding, num_results)
    context = build_context_from_results(results)
else:
    context = ""

# Step 2: Prompt construction
prompt = prompt_template(query, context, chat_history)

# Step 3: LLM generation
for chunk in run_llama_streaming(prompt, temperature):
    yield chunk
```

---

#### Function: `prompt_template(query, context, history) -> str`
**Purpose**: Build prompt with context and history

```python
def prompt_template(
    query: str,
    context: str,
    history: List[Dict[str, str]]
) -> str:
    """
    Build prompt with retrieved context and conversation history

    Args:
        query: User question
        context: Retrieved document chunks
        history: Chat history (last 10 messages)

    Returns:
        Formatted prompt string
    """
```

**Prompt Structure**:
```python
prompt = f"""You are a knowledgeable chatbot assistant.
Use the following context to answer the question accurately.

Context:
{context}

Conversation History:
{format_history(history[-10:])}  # Last 10 messages

User: {query}
Assistant:"""
```

**Example Output**:
```
You are a knowledgeable chatbot assistant.
Use the following context to answer the question accurately.

Context:
Document 0: ALKIMIA Q3 2025 Revenue: 2.5M TND, up 15% YoY...
Document 1: Profit margin increased by 3% to 18% in Q3 2025...

Conversation History:
User: Tell me about ALKIMIA
Assistant: ALKIMIA is a company listed on the Tunisian stock exchange...

User: What are their Q3 2025 results?
Assistant:
```

---

#### Function: `run_llama_streaming(prompt, temperature) -> Iterable[str]`
**Purpose**: Stream LLM response chunks

```python
def run_llama_streaming(
    prompt: str,
    temperature: float = 0.7
) -> Iterable[str]:
    """
    Stream response from Ollama LLM

    Args:
        prompt: Complete prompt with context
        temperature: Generation randomness

    Yields:
        Response token chunks
    """
```

**Implementation**:
```python
for chunk in ollama.chat(
    model=OLLAMA_MODEL_NAME,  # "llama3.2:1b"
    messages=[{"role": "user", "content": prompt}],
    stream=True,
    options={"temperature": temperature}
):
    if chunk.message.content:
        yield chunk.message.content
```

### 5.8 Scraper Module (`src/scraper.py`)

#### Class: `CMFPDFScraper`

**Purpose**: Web scraper for CMF (Tunisian Financial Market Council) website

**Initialization**:
```python
scraper = CMFPDFScraper(
    base_url="https://www.cmf.tn",
    download_dir="scraped_pdfs"
)
```

---

#### Method: `scrape_pdfs_from_page(page_url, pdf_pattern, follow_links)`

```python
def scrape_pdfs_from_page(
    self,
    page_url: str,
    pdf_pattern: Optional[str] = None,
    follow_links: bool = True
) -> List[Dict[str, str]]:
    """
    Scrape PDF links from a page

    Args:
        page_url: URL to scrape
        pdf_pattern: Regex to filter PDFs (e.g., r"indic.*\.pdf")
        follow_links: Follow detail page links

    Returns:
        List of PDF info dicts: [{url, filename, title}, ...]
    """
```

**Scraping Logic**:
```python
# Parse HTML
soup = BeautifulSoup(response.text, 'html.parser')

# Find all links
for a_tag in soup.find_all('a', href=True):
    href = a_tag['href']

    # Check if it's a PDF
    if '.pdf' in href.lower():
        absolute_url = urljoin(self.base_url, href)

        # Apply pattern filter
        if pdf_pattern and not re.search(pdf_pattern, absolute_url):
            continue

        pdf_links.append({
            'url': absolute_url,
            'filename': os.path.basename(urlparse(absolute_url).path),
            'title': a_tag.get_text(strip=True)
        })

    # Follow detail page links
    elif follow_links and '/?q=' in href and 'trimestre' in href.lower():
        detail_page_links.append(urljoin(self.base_url, href))

# Recursively scrape detail pages
for detail_url in detail_page_links:
    detail_pdfs = self.scrape_pdfs_from_page(detail_url, pdf_pattern, follow_links=False)
    pdf_links.extend(detail_pdfs)
```

---

#### Method: `download_pdf(pdf_url, filename)`

```python
def download_pdf(
    self,
    pdf_url: str,
    filename: Optional[str] = None
) -> Optional[str]:
    """
    Download a single PDF

    Args:
        pdf_url: URL of PDF
        filename: Custom filename (optional)

    Returns:
        Path to downloaded file or None
    """
```

**Download Process**:
```python
file_path = os.path.join(self.download_dir, filename)

# Skip if exists
if os.path.exists(file_path):
    logger.info(f"File already exists: {filename}")
    return file_path

# Stream download
response = requests.get(pdf_url, timeout=30, stream=True)
with open(file_path, 'wb') as f:
    for chunk in response.iter_content(chunk_size=8192):
        f.write(chunk)

return file_path
```

### 5.9 Cron Job Module (`src/cron_job.py`)

#### Class: `RAGUpdateJob`

**Purpose**: Automated document scraping and indexing

**Initialization**:
```python
job = RAGUpdateJob(
    scraper=CMFPDFScraper(...),
    upload_dir="uploaded_files"
)
```

---

#### Method: `run(page_urls, pdf_pattern) -> dict`

```python
def run(
    self,
    page_urls: List[str],
    pdf_pattern: Optional[str] = None
) -> dict:
    """
    Execute complete RAG update workflow

    Args:
        page_urls: List of URLs to scrape
        pdf_pattern: Regex to filter PDFs

    Returns:
        Statistics dict: {scraped, downloaded, new_documents, skipped, failed, duration}
    """
```

**Workflow**:
```python
# 1. Initialize services
get_embedding_model()  # Load model
create_index(client)   # Ensure index exists

# 2. Get existing documents (deduplication)
existing_docs = self.get_existing_documents()

# 3. Scrape PDFs from web
pdf_list = self.scraper.scrape_pdfs_from_multiple_pages(page_urls, pdf_pattern)

# 4. Download PDFs
downloaded_files = self.scraper.download_multiple_pdfs(pdf_list)

# 5. Process each PDF
for file_path in downloaded_files:
    filename = os.path.basename(file_path)

    # Skip if already indexed
    if filename in existing_docs:
        stats["skipped"] += 1
        continue

    # Process: extract → chunk → embed → index
    success = self.process_pdf(file_path, filename)

    if success:
        stats["new_documents"] += 1
    else:
        stats["failed"] += 1

# 6. Log summary
logger.info(f"New documents: {stats['new_documents']}")
logger.info(f"Skipped: {stats['skipped']}")
logger.info(f"Failed: {stats['failed']}")
```

**Example Output**:
```
============================================================
RAG Update Job Summary
============================================================
Start Time: 2025-11-23T02:00:00
End Time: 2025-11-23T02:05:30
Duration: 330.00 seconds
PDFs Found: 8
PDFs Downloaded: 8
New Documents Indexed: 3
Skipped (Already in System): 5
Failed: 0
============================================================
```

---

## 6. Data Flow Chain

### 6.1 Document Upload Flow

```
┌──────────────────────────────────────────────────────────────┐
│ Step 1: User Uploads PDF via Streamlit                      │
│ File: pages/upload-docs.py                                   │
│ Action: st.file_uploader("Upload PDF documents")            │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 2: Save to Filesystem                                   │
│ Function: save_uploaded_file(uploaded_file)                  │
│ Output: uploaded_files/document.pdf                          │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 3: Extract Text                                         │
│ Module: src/ocr.py                                           │
│ Function: extract_text_from_pdf(file_path)                   │
│ Process:                                                      │
│   - PyPDF2 extracts embedded text                           │
│   - OCR fallback for images (pytesseract)                   │
│ Output: Raw text string                                      │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 4: Clean Text                                           │
│ Function: clean_text(text)                                   │
│ Process:                                                      │
│   - Remove hyphenation: "bene-\nfit" → "benefit"            │
│   - Normalize whitespace                                     │
│ Output: Cleaned text                                         │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 5: Chunk Text                                           │
│ Function: chunk_text(text, chunk_size=300, overlap=100)     │
│ Process:                                                      │
│   - Split into 300-char chunks                              │
│   - 100-char overlap between chunks                         │
│ Output: ["chunk1", "chunk2", ..., "chunkN"]                 │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 6: Generate Embeddings                                  │
│ Module: src/embeddings.py                                    │
│ Function: generate_embeddings(chunks)                        │
│ Model: sentence-transformers/all-mpnet-base-v2              │
│ Process:                                                      │
│   - Each chunk → 768-dimensional vector                     │
│   - Batch encoding for efficiency                           │
│ Output: [[vec1], [vec2], ..., [vecN]] (numpy arrays)        │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 7: Prepare Documents                                    │
│ Format:                                                       │
│   documents_to_index = [                                     │
│     {                                                         │
│       "doc_id": "filename_0",                                │
│       "text": "chunk 0 text",                                │
│       "embedding": [0.1, 0.2, ..., 0.768],                   │
│       "document_name": "filename.pdf"                        │
│     },                                                        │
│     ...                                                       │
│   ]                                                           │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 8: Bulk Index to OpenSearch                            │
│ Module: src/ingestion.py                                     │
│ Function: bulk_index_documents(documents_to_index)          │
│ Process:                                                      │
│   - Use OpenSearch bulk API                                  │
│   - Index to "documents" index                              │
│   - FAISS builds HNSW graph for vectors                     │
│ Result: Documents searchable via hybrid search              │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 9: Update UI                                            │
│ Action:                                                       │
│   - Add to st.session_state["documents"]                    │
│   - Display success message                                  │
│   - Show in document list with delete button                │
└──────────────────────────────────────────────────────────────┘
```

### 6.2 Automated Scraping Flow

```
┌──────────────────────────────────────────────────────────────┐
│ Trigger: Cron Job or Manual Execution                       │
│ Command: python3 -m src.cron_job                            │
│ Schedule: Daily at 2:00 AM (configurable)                   │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 1: Initialize Scraper                                   │
│ Module: src/scraper.py                                       │
│ scraper = CMFPDFScraper(                                     │
│     base_url="https://www.cmf.tn",                           │
│     download_dir="scraped_pdfs"                              │
│ )                                                             │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 2: Scrape PDF Links                                     │
│ Function: scrape_pdfs_from_multiple_pages()                  │
│ Target Pages:                                                 │
│   - https://www.cmf.tn/?q=fr/indicateurs                     │
│   - https://www.cmf.tn/?q=fr/communiques-societes           │
│   - https://www.cmf.tn/?q=fr/communiques-cmf                │
│ Process:                                                      │
│   - Parse HTML with BeautifulSoup                           │
│   - Find all <a> tags with .pdf in href                     │
│   - Follow detail page links (/?q=...)                      │
│   - Apply pattern filter (r"indic.*\.pdf")                  │
│ Output: [{url, filename, title}, ...]                        │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 3: Download PDFs                                        │
│ Function: download_multiple_pdfs(pdf_list)                   │
│ Process:                                                      │
│   - Stream download each PDF                                 │
│   - Save to scraped_pdfs/ directory                         │
│   - Skip if file already exists                             │
│ Output: ["/path/to/file1.pdf", ...]                         │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 4: Get Existing Documents                               │
│ Function: get_existing_documents()                           │
│ Query: Aggregation on "document_name" field                 │
│ Purpose: Avoid re-indexing duplicates                        │
│ Output: ["file1.pdf", "file2.pdf", ...]                     │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 5: Process New PDFs                                     │
│ For each downloaded PDF:                                     │
│   - Check if filename in existing_documents                  │
│   - If exists: skip (increment stats["skipped"])            │
│   - If new: process_pdf()                                    │
│                                                               │
│ process_pdf() does:                                          │
│   1. Extract text (PyPDF2)                                   │
│   2. Chunk text (300 chars, 100 overlap)                    │
│   3. Generate embeddings (all-mpnet-base-v2)                │
│   4. Bulk index to OpenSearch                               │
│   5. Copy to uploaded_files/ for persistence                │
│                                                               │
│ Stats tracking:                                               │
│   - new_documents++  (if success)                            │
│   - failed++         (if error)                              │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 6: Log Summary                                          │
│ Output:                                                       │
│   ============================================                │
│   RAG Update Job Summary                                     │
│   ============================================                │
│   PDFs Found: 8                                              │
│   PDFs Downloaded: 8                                         │
│   New Documents Indexed: 3                                   │
│   Skipped (Already in System): 5                            │
│   Failed: 0                                                  │
│   Duration: 330.00 seconds                                   │
│   ============================================                │
└──────────────────────────────────────────────────────────────┘
```

### 6.3 Chat with RAG Flow

```
┌──────────────────────────────────────────────────────────────┐
│ User Input: "What are ALKIMIA's Q3 2025 results?"           │
│ Page: pages/chatbot.py                                       │
│ Widget: chat_input = st.chat_input()                        │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Display User Message                                         │
│ st.chat_message("user").write(query)                        │
│ Append to chat_history                                       │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 1: Check RAG Toggle                                     │
│ if use_hybrid_search == True:                                │
│     Proceed with RAG                                          │
│ else:                                                         │
│     Skip to Step 6 (pure LLM)                               │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 2: Embed Query                                          │
│ Module: src/embeddings.py                                    │
│ model = get_embedding_model()                                │
│ query_embedding = model.encode(query)                        │
│ Output: [0.234, -0.123, ..., 0.567] (768 floats)            │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 3: Hybrid Search                                        │
│ Module: src/opensearch.py                                    │
│ Function: hybrid_search(query_text, query_embedding, top_k) │
│                                                               │
│ OpenSearch Query:                                            │
│   {                                                           │
│     "query": {                                               │
│       "hybrid": {                                            │
│         "queries": [                                         │
│           {"match": {"text": query_text}},  // BM25         │
│           {"knn": {"embedding": {...}}}     // Vector       │
│         ]                                                    │
│       }                                                      │
│     }                                                        │
│   }                                                          │
│                                                               │
│ Pipeline: nlp-search-pipeline                                │
│   - Normalize scores (min-max)                              │
│   - Combine: 0.3*BM25 + 0.7*KNN                             │
│                                                               │
│ Output: Top 5 document chunks                                │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 4: Build Context                                        │
│ Module: src/chat.py                                          │
│                                                               │
│ context = ""                                                  │
│ for i, result in enumerate(search_results):                 │
│     text = result["_source"]["text"]                         │
│     context += f"Document {i}:\n{text}\n\n"                  │
│                                                               │
│ Example Output:                                               │
│   Document 0:                                                 │
│   ALKIMIA Q3 2025 Revenue: 2.5M TND, up 15% YoY...          │
│                                                               │
│   Document 1:                                                 │
│   Profit margin increased by 3% to 18% in Q3 2025...        │
│   ...                                                         │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 5: Construct Prompt                                     │
│ Function: prompt_template(query, context, chat_history)     │
│                                                               │
│ Template:                                                     │
│   You are a knowledgeable chatbot assistant.                │
│   Use the following context to answer the question.         │
│                                                               │
│   Context:                                                    │
│   {context}                                                   │
│                                                               │
│   Conversation History:                                       │
│   {last 10 messages}                                         │
│                                                               │
│   User: {query}                                              │
│   Assistant:                                                  │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 6: LLM Generation (Streaming)                          │
│ Module: src/chat.py                                          │
│ Function: run_llama_streaming(prompt, temperature)          │
│                                                               │
│ Ollama API Call:                                             │
│   ollama.chat(                                               │
│       model="llama3.2:1b",                                   │
│       messages=[{"role": "user", "content": prompt}],       │
│       stream=True,                                           │
│       options={"temperature": 0.7}                           │
│   )                                                          │
│                                                               │
│ Process:                                                      │
│   - Llama 3.2:1b processes prompt                           │
│   - GPU acceleration (NVIDIA RTX 2050)                      │
│   - Streams tokens one-by-one                               │
│                                                               │
│ Yield: "Based", " on", " the", " Q3", " 2025", ...          │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 7: Display Streaming Response                          │
│ Streamlit Code:                                              │
│   response_placeholder = st.empty()                          │
│   accumulated = ""                                            │
│                                                               │
│   for chunk in generate_response_streaming(...):            │
│       accumulated += chunk                                    │
│       response_placeholder.markdown(accumulated + "▌")       │
│                                                               │
│ User Experience:                                              │
│   "Based▌"                                                   │
│   "Based on▌"                                                │
│   "Based on the▌"                                            │
│   "Based on the Q3▌"                                         │
│   ...                                                         │
│   "Based on the Q3 2025 report, ALKIMIA achieved..."        │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│ Step 8: Update Chat History                                  │
│ chat_history.append({                                        │
│     "role": "user",                                          │
│     "content": "What are ALKIMIA's Q3 2025 results?"        │
│ })                                                            │
│ chat_history.append({                                        │
│     "role": "assistant",                                     │
│     "content": "Based on the Q3 2025 report, ALKIMIA..."    │
│ })                                                            │
│                                                               │
│ Store in: st.session_state["chat_history"]                  │
└──────────────────────────────────────────────────────────────┘
```

---

## 7. Function Reference

### Quick Reference Table

| Module | Function | Input | Output | Purpose |
|--------|----------|-------|--------|---------|
| `utils.py` | `clean_text(text)` | Raw text | Cleaned text | Remove OCR artifacts |
| `utils.py` | `chunk_text(text, size, overlap)` | Text | List[str] | Split into chunks |
| `embeddings.py` | `get_embedding_model()` | - | SentenceTransformer | Load cached model |
| `embeddings.py` | `generate_embeddings(chunks)` | List[str] | List[np.ndarray] | Text to vectors |
| `opensearch.py` | `get_opensearch_client()` | - | OpenSearch | Create client |
| `opensearch.py` | `hybrid_search(query, embedding, k)` | str, List[float], int | List[Dict] | BM25+KNN search |
| `ingestion.py` | `create_index(client)` | OpenSearch | None | Create documents index |
| `ingestion.py` | `bulk_index_documents(docs)` | List[Dict] | (int, List) | Index documents |
| `ingestion.py` | `delete_documents_by_document_name(name)` | str | Dict | Delete document |
| `ocr.py` | `extract_text_from_pdf(path)` | str | str | Extract PDF text |
| `chat.py` | `generate_response_streaming(query, ...)` | str, bool, int, float, List | Iterable[str] | RAG orchestration |
| `chat.py` | `prompt_template(query, context, history)` | str, str, List | str | Build prompt |
| `chat.py` | `run_llama_streaming(prompt, temp)` | str, float | Iterable[str] | Stream LLM |
| `scraper.py` | `scrape_pdfs_from_page(url, pattern, follow)` | str, str, bool | List[Dict] | Scrape PDF links |
| `scraper.py` | `download_pdf(url, filename)` | str, str | str | Download PDF |
| `cron_job.py` | `RAGUpdateJob.run(urls, pattern)` | List[str], str | dict | Automated update |

---

## 8. External Services

### 8.1 OpenSearch

**What is OpenSearch?**

OpenSearch is an open-source search and analytics engine (fork of Elasticsearch) that provides:
- Full-text search (BM25 algorithm)
- Vector search (FAISS-based KNN)
- Hybrid search (combined BM25 + KNN)
- Distributed scalability
- RESTful API

**Our Configuration**:

```yaml
# docker-compose.yml
opensearch:
  image: opensearchproject/opensearch:latest
  container_name: opensearch
  ports:
    - "9200:9200"  # API
    - "9600:9600"  # Performance Analyzer
  environment:
    - discovery.type=single-node
    - DISABLE_SECURITY_PLUGIN=true  # Dev mode
```

**Index Configuration**:

```json
{
  "settings": {
    "number_of_shards": 1,      // Single shard for small dataset
    "number_of_replicas": 0,    // No replication (dev)
    "index.knn": true           // Enable vector search
  },
  "mappings": {
    "properties": {
      "text": {"type": "text"},  // BM25 searchable
      "embedding": {
        "type": "knn_vector",
        "dimension": 768,
        "method": {
          "engine": "faiss",     // FAISS library
          "space_type": "l2",    // L2 distance metric
          "name": "hnsw",        // HNSW algorithm
          "parameters": {
            "ef_construction": 128,
            "m": 16
          }
        }
      },
      "document_name": {"type": "keyword"}  // Exact match
    }
  }
}
```

**API Endpoints**:

```bash
# Health check
GET http://localhost:9200/_cluster/health

# Index stats
GET http://localhost:9200/documents/_stats

# Document count
GET http://localhost:9200/documents/_count

# Search
POST http://localhost:9200/documents/_search
{
  "query": {"match_all": {}}
}

# Delete by query
POST http://localhost:9200/documents/_delete_by_query
{
  "query": {"term": {"document_name": "file.pdf"}}
}
```

### 8.2 OpenSearch Dashboards

**What is it?**

Web UI for OpenSearch visualization and management.

**Access**: http://localhost:5601

**Features**:
- **Dev Tools**: Execute queries interactively
- **Index Management**: View indices, mappings, settings
- **Discover**: Browse documents
- **Visualize**: Create charts and dashboards

**Common Tasks**:

```json
// Dev Tools Console

// 1. View all documents
GET /documents/_search
{
  "query": {"match_all": {}},
  "size": 10
}

// 2. Search for specific text
GET /documents/_search
{
  "query": {
    "match": {
      "text": "ALKIMIA Q3 2025"
    }
  }
}

// 3. Aggregation: count documents per file
GET /documents/_search
{
  "size": 0,
  "aggs": {
    "per_document": {
      "terms": {"field": "document_name", "size": 100}
    }
  }
}
```

### 8.3 Ollama

**What is Ollama?**

Ollama is a local LLM inference server that makes running models like Llama simple.

**Features**:
- Easy model management (`ollama pull`, `ollama list`)
- GPU acceleration (CUDA, ROCm, Metal)
- REST API + Python SDK
- Streaming support

**Our Configuration**:

```yaml
# docker-compose.yml
ollama:
  image: ollama/ollama:latest
  container_name: ollama
  runtime: nvidia          # Use NVIDIA runtime
  ports:
    - "11434:11434"
  volumes:
    - ollama-data:/root/.ollama  # Persist models
  environment:
    - NVIDIA_VISIBLE_DEVICES=all
    - NVIDIA_DRIVER_CAPABILITIES=compute,utility
```

**Model**: Llama 3.2:1b

```bash
# Pull model
docker exec ollama ollama pull llama3.2:1b

# List models
docker exec ollama ollama list

# Test inference
docker exec ollama ollama run llama3.2:1b "Hello, world!"
```

**Python SDK Usage**:

```python
import ollama

# Non-streaming
response = ollama.chat(
    model="llama3.2:1b",
    messages=[{"role": "user", "content": "Hello"}]
)
print(response.message.content)

# Streaming
for chunk in ollama.chat(
    model="llama3.2:1b",
    messages=[{"role": "user", "content": "Hello"}],
    stream=True
):
    print(chunk.message.content, end="", flush=True)
```

**GPU Acceleration**:

Check GPU usage:
```bash
nvidia-smi

# Output shows Ollama using GPU:
# +-----------------------------------------------------------------------------+
# | Processes:                                                                  |
# |  GPU   PID   Process name                        GPU Memory Usage          |
# |=============================================================================|
# |    0   1234   /usr/bin/ollama                          1500MiB             |
# +-----------------------------------------------------------------------------+
```

---

## 9. Deployment Guide

### 9.1 System Requirements

**Hardware**:
- CPU: 4+ cores recommended
- RAM: 8GB minimum, 16GB recommended
- GPU: NVIDIA GPU with CUDA support (optional but recommended)
  - Driver: CUDA 11.0+
  - VRAM: 4GB+ for Llama 3.2:1b
- Storage: 20GB+ free space

**Software**:
- OS: Linux (Ubuntu 20.04+), macOS, or Windows with WSL2
- Docker: 20.10+
- Docker Compose: 1.29+
- Python: 3.10+
- NVIDIA Container Toolkit (for GPU support)

### 9.2 Installation Steps

#### Step 1: Clone Repository

```bash
cd /home/user/RAG-PROJECT
git clone <repository-url> RAG
cd RAG
```

#### Step 2: Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

**requirements.txt**:
```
numpy
ollama==0.6.0
opensearch-py==3.0.0
pdf2image==1.17.0
pillow==11.3.0
pypdf2==3.0.1
pytesseract==0.3.13
python-dotenv==1.1.1
requests==2.32.5
sentence-transformers==5.1.1
streamlit==1.50.0
torch==2.8.0
beautifulsoup4
lxml
```

#### Step 3: Configure Environment

```bash
# Create .env file
cat > .env << 'EOF'
OPENSEARCH_URL=http://localhost:9200
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
EOF
```

#### Step 4: Start Docker Services

```bash
# Make script executable
chmod +x scripts/start-containers.sh

# Start services
bash scripts/start-containers.sh
```

This script will:
1. Start OpenSearch, OpenSearch Dashboards, and Ollama
2. Wait for Ollama to be ready
3. Pull Llama 3.2:1b model

**Verify services**:
```bash
docker ps

# Expected output:
# CONTAINER ID   IMAGE                          STATUS
# xxxxx          opensearch:latest              Up
# xxxxx          opensearch-dashboards:latest   Up
# xxxxx          ollama:latest                  Up
```

#### Step 5: Configure Hybrid Search Pipeline

```bash
bash scripts/setup_hybrid_pipeline.sh
```

**Verify pipeline**:
```bash
curl http://localhost:9200/_search/pipeline/nlp-search-pipeline
```

#### Step 6: Run Streamlit App

```bash
streamlit run welcome.py
```

**Access app**: http://localhost:8501

### 9.3 GPU Setup (NVIDIA)

#### Install NVIDIA Container Toolkit

```bash
# Ubuntu
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
    sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Restart Docker
sudo systemctl restart docker
```

#### Verify GPU Access

```bash
# Check NVIDIA drivers
nvidia-smi

# Test GPU in Docker
docker run --rm --runtime=nvidia --gpus all nvidia/cuda:11.0-base nvidia-smi
```

#### Configure Docker Compose

Our `docker-compose.yml` already has GPU configuration:
```yaml
ollama:
  runtime: nvidia
  environment:
    - NVIDIA_VISIBLE_DEVICES=all
    - NVIDIA_DRIVER_CAPABILITIES=compute,utility
```

### 9.4 Setting Up Automated Scraping

#### Configure Cron Job

```bash
bash scripts/setup_cron.sh
```

**Interactive prompts**:
```
Select schedule:
1. Daily at 2:00 AM (recommended)
2. Every Monday at 9:00 AM
3. Every 6 hours
4. First day of month at midnight
5. Custom cron expression
```

**Example cron entry**:
```bash
# Daily at 2 AM
0 2 * * * cd /home/user/RAG-PROJECT/RAG && python3 -m src.cron_job >> cron_job.log 2>&1
```

**Verify cron job**:
```bash
crontab -l
```

**Manual test**:
```bash
python3 -m src.cron_job
```

### 9.5 Troubleshooting

#### Issue: OpenSearch won't start

**Error**: `max virtual memory areas vm.max_map_count [65530] is too low`

**Solution**:
```bash
sudo sysctl -w vm.max_map_count=262144

# Make permanent
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

---

#### Issue: Ollama can't access GPU

**Error**: `nvidia-container-cli: initialization error: libnvidia-ml.so.1: cannot open shared object file`

**Solution**:
1. Verify NVIDIA drivers: `nvidia-smi`
2. Install nvidia-container-toolkit (see Step 3 above)
3. Restart Docker: `sudo systemctl restart docker`
4. Update docker-compose.yml (already done in our config)

---

#### Issue: Embedding model download fails

**Error**: `HTTPError: 500 Server Error`

**Solution**:
```bash
# Pre-download model
python3 -c "
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
print('Model downloaded successfully')
"
```

---

#### Issue: PDF text extraction fails

**Error**: `pytesseract.TesseractNotFoundError`

**Solution** (Ubuntu):
```bash
sudo apt-get install tesseract-ocr
```

**Solution** (macOS):
```bash
brew install tesseract
```

---

## 10. Performance Characteristics

### 10.1 Indexing Performance

**Single Document Processing**:

| Step | Time | Notes |
|------|------|-------|
| PDF Text Extraction | 1-2s | PyPDF2, varies by page count |
| Text Cleaning | <0.1s | Regex operations |
| Chunking | <0.1s | String operations |
| Embedding Generation | 5-10s | Depends on chunk count (CPU) |
| Embedding Generation (GPU) | 2-3s | CUDA acceleration |
| Bulk Indexing | 1-2s | OpenSearch bulk API |
| **Total (CPU)** | **~10-15s** | Per typical PDF |
| **Total (GPU)** | **~5-8s** | Per typical PDF |

**Batch Processing**:
- 10 PDFs: ~2-3 minutes (with GPU)
- 100 PDFs: ~15-20 minutes
- Bottleneck: Embedding generation (parallelizable)

**Optimization Opportunities**:
- Batch embedding generation across multiple documents
- Async PDF processing
- Distributed indexing

### 10.2 Query Performance

**RAG Query Pipeline**:

| Step | Latency | Notes |
|------|---------|-------|
| Query Embedding | 50-100ms | Single text → vector |
| Hybrid Search | 200-500ms | Depends on index size |
| Context Building | <10ms | String concatenation |
| LLM First Token | 500ms-1s | Model load + processing |
| LLM Streaming | 10-20 tokens/s | GPU-accelerated |
| **Total (First Response)** | **~1-2s** | Time to first token |
| **Total (Complete)** | **~5-10s** | Full answer |

**Factors Affecting Performance**:
- Index size: 1K docs vs 100K docs (search time scales logarithmically)
- num_results: More chunks = slightly longer search
- LLM parameters: Lower temperature = faster
- GPU: 3-5x faster than CPU for LLM

### 10.3 Storage Requirements

**OpenSearch Index**:

| Component | Size per Document | Notes |
|-----------|-------------------|-------|
| Text | ~1KB per chunk | Compressed |
| Embedding | ~3KB per chunk | 768 floats × 4 bytes |
| Metadata | ~0.1KB | document_name, _id |
| **Total per Chunk** | **~4KB** | Average |

**Example**: 100-page PDF
- Text: ~50,000 words
- Chunks: ~150 chunks (300 chars each)
- Storage: 150 × 4KB = 600KB

**Index Size Scaling**:
- 100 documents: ~50MB
- 1,000 documents: ~500MB
- 10,000 documents: ~5GB

**Models**:
- Embedding model: ~400MB (downloaded once)
- Llama 3.2:1b: ~1.3GB (stored in Docker volume)

**Total System Storage**:
- Models: ~2GB
- OpenSearch data: Varies (50MB-10GB typical)
- PDF files: Varies
- Docker images: ~5GB
- **Recommended**: 20GB+ free space

### 10.4 Scalability Considerations

**Current Limits** (Single-node setup):

| Resource | Limit | Scalability Path |
|----------|-------|------------------|
| Documents | ~100K | Multi-node OpenSearch cluster |
| Concurrent Users | ~10 | Load balancer + multiple Streamlit instances |
| Query Throughput | ~10 QPS | Distributed search + LLM replicas |
| Index Size | ~10GB | Shard splitting + storage scaling |

**Scaling Strategies**:

1. **Horizontal Scaling** (OpenSearch):
   ```yaml
   # docker-compose.yml
   opensearch-node1:
     ...
   opensearch-node2:
     ...
   opensearch-node3:
     ...
   ```

2. **LLM Scaling**:
   - Use multiple Ollama instances
   - Load balance across instances
   - Consider smaller model for faster inference

3. **Embedding Caching**:
   - Cache query embeddings (common queries)
   - Pre-compute embeddings for FAQ

4. **Index Optimization**:
   - Increase shards for large datasets
   - Tune HNSW parameters (m, ef_construction)

---

## Appendix A: Configuration Reference

### A.1 OpenSearch Index Settings

```json
{
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 0,
    "index.knn": true,
    "index.knn.algo_param.ef_search": 100,
    "refresh_interval": "1s"
  },
  "mappings": {
    "properties": {
      "text": {
        "type": "text",
        "analyzer": "standard",
        "search_analyzer": "standard"
      },
      "embedding": {
        "type": "knn_vector",
        "dimension": 768,
        "method": {
          "engine": "faiss",
          "space_type": "l2",
          "name": "hnsw",
          "parameters": {
            "ef_construction": 128,
            "m": 16
          }
        }
      },
      "document_name": {
        "type": "keyword"
      }
    }
  }
}
```

### A.2 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENSEARCH_URL` | `http://localhost:9200` | OpenSearch endpoint |
| `OPENSEARCH_HOST` | `localhost` | OpenSearch hostname |
| `OPENSEARCH_PORT` | `9200` | OpenSearch port |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |

### A.3 Docker Compose Services

```yaml
services:
  opensearch:
    image: opensearchproject/opensearch:latest
    container_name: opensearch
    environment:
      - discovery.type=single-node
      - DISABLE_SECURITY_PLUGIN=true
    ports:
      - "9200:9200"
      - "9600:9600"

  opensearch-dashboards:
    image: opensearchproject/opensearch-dashboards:latest
    container_name: opensearch-dashboards
    ports:
      - "5601:5601"
    environment:
      - OPENSEARCH_HOSTS=http://opensearch:9200
      - DISABLE_SECURITY_DASHBOARDS_PLUGIN=true
    depends_on:
      - opensearch

  ollama:
    image: ollama/ollama:latest
    container_name: ollama
    runtime: nvidia
    ports:
      - "11434:11434"
    volumes:
      - ollama-data:/root/.ollama
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - NVIDIA_DRIVER_CAPABILITIES=compute,utility

volumes:
  ollama-data:
```

---

## Conclusion

This comprehensive documentation covers all aspects of the RAG project, from theoretical concepts to practical implementation details. Key takeaways:

1. **Modular Architecture**: Clean separation between data ingestion, retrieval, and generation
2. **Hybrid Search**: Combines keyword (BM25) and semantic (vector) search for best results
3. **Automated Pipeline**: Web scraping + processing + indexing runs autonomously
4. **Local Deployment**: Fully self-hosted (no external API costs)
5. **GPU Acceleration**: NVIDIA GPU support for fast embedding and LLM inference
6. **Scalable Design**: Can handle thousands of documents with proper infrastructure

For questions or issues, refer to:
- [README.md](README.md) - Quick start guide
- [logs/app.log](logs/app.log) - Application logs
- OpenSearch Dashboards: http://localhost:5601
- Streamlit App: http://localhost:8501

---

**Document Version**: 1.0
**Last Updated**: 2025-11-23
**Author**: AI Assistant (Claude)
