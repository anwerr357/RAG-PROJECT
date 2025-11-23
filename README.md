# Local RAG - AI-Powered Document Retrieval Assistant

A local RAG system that allows you to upload PDF documents and chat with an AI assistant that can retrieve and reference information from your documents using hybrid search.

## Features

- **📄 Document Upload & Management**: Upload PDF documents with automatic text extraction and OCR support
- **🤖 AI Chatbot**: Interactive chatbot powered by Ollama (Llama 3.2) with streaming responses
- **🔍 Hybrid Search**: Combines semantic search (vector embeddings) with keyword-based search using OpenSearch
- **📊 OpenSearch Integration**: Document indexing and retrieval with BM25 and vector similarity search
- **🎨 Modern UI**: Clean Streamlit interface with custom styling

## Architecture

The system consists of three main components:

1. **OpenSearch**: Vector database and search engine for document storage and retrieval
2. **Ollama**: Local LLM server running Llama 3.2 for chat generation
3. **Streamlit App**: Web interface for document upload and chat interactions

### Technology Stack

- **Frontend**: Streamlit
- **LLM**: Ollama (Llama 3.2:1b)
- **Embeddings**: Sentence Transformers (all-mpnet-base-v2)
- **Vector Database**: OpenSearch
- **PDF Processing**: PyPDF2, pdf2image, pytesseract (OCR)
- **Containerization**: Docker & Docker Compose

## Prerequisites

- Docker and Docker Compose
- NVIDIA GPU with CUDA support (for Ollama GPU acceleration)
- Tesseract OCR (for OCR functionality)

## Installation

### 1. Clone the Repository

```bash
cd local-rag
```

### 2. Start Docker Services

```bash
bash scripts/start-containers.sh
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```
#### If anything happens within the installation it could be pip internal error try to run this command : 
```
puthon -m pip install -upgrade pip setuptools wheel 
```

### 4. Set Up Environment Variables

Create a `.env` file in the root directory:

```bash
OPENSEARCH_URL=http://localhost:9200
OPENSEARCH_HOST=localhost
OPENSEARCH_PORT=9200
```

### 5. Set Up Hybrid Search Pipeline

Run the setup script to configure the hybrid search pipeline in OpenSearch:

```bash
bash scripts/setup_hybrid_pipeline.sh
```

## Usage

### Starting the Application

Run the Streamlit app:

```bash
streamlit run welcome.py
```

The application will be available at `http://localhost:8501`

### Using the Application

#### Welcome Page

- Navigate to the home page for an overview of the application features

#### Upload Documents

1. Go to the **Upload Documents** page
2. Click on the file uploader and select one or more PDF files
3. The system will:
   - Extract text from the PDFs
   - Chunk the text into manageable pieces (300 characters with 100 character overlap)
   - Generate embeddings using Sentence Transformers
   - Index documents in OpenSearch
4. View and manage uploaded documents in the expandable section
5. Delete documents as needed

#### Chat with Documents

1. Navigate to the **Chatbot** page
2. Configure settings in the sidebar:
   - **Enable RAG**: Toggle to use document retrieval in responses
   - **Number of Results**: Set how many relevant chunks to retrieve (1-10)
   - **Response Temperature**: Adjust response creativity (0.0-1.0)
3. Type your question in the chat input
4. The assistant will:
   - Retrieve relevant document chunks if RAG is enabled
   - Generate a response using the LLM with streaming output
   - Maintain conversation history for context

## Advanced Features

### Hybrid Search

The system uses OpenSearch's hybrid search combining:

- **Vector Search**: Semantic similarity using embeddings
- **BM25**: Keyword-based search for exact matches
- Configurable result count for context window

### OCR Support

For PDFs with images or scanned documents, the system includes OCR capabilities using pytesseract.

### Chat History

The chatbot maintains conversation history to provide context-aware responses.
