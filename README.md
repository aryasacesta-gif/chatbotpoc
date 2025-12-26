# Simple RAG Chatbot POC

A minimal Retrieval-Augmented Generation (RAG) chatbot that answers questions based on local text documents.

## Tech Stack

- **Python**: Core logic and API
- **Qdrant**: Vector database (Local)
- **OpenAI**: Embeddings (`text-embedding-3-small`) and LLM (`gpt-4o`)
- **FastAPI**: API Framework

## Prerequisites

1. **Python 3.9+**
2. **Qdrant** running locally:
   - Use the provided Docker Compose file:
     ```bash
     docker-compose up -d
     ```
   - Or run via Docker directly:
     ```bash
     docker run -p 6333:6333 qdrant/qdrant
     ```
3. **OpenAI API Key**

## Setup

1. Clone or copy this directory.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure environment:
   - Rename `.env.template` to `.env`.
   - Add your `OPENAI_API_KEY`.
4. Add documents:
   - Place `.txt` files in the `documents/` folder.
   - Each file should start with `TITLE: <Document Title>`.

## Running the API

Start the server:

```bash
python main.py
```

The API will be available at `http://localhost:8000`.

## API Usage

### 1. Ingest Documents

Processes all text files in the `documents/` folder, chunks them, and stores them in Qdrant.

- **URL**: `POST /ingest`
- **Response**: `{"status": "success", "message": "Ingested X chunks."}`

### 2. Chat

Ask a question based on ingested documents.

- **URL**: `POST /chat`
- **Body**:
  ```json
  {
    "question": "What is the Solar System?"
  }
  ```
- **Response**:
  ```json
  {
    "answer": "...",
    "sources": ["The Solar System"]
  }
  ```

## Implementation Details

- **Chunking**: Chunks of ~500 tokens with ~75 tokens overlap.
- **Sentence Integrity**: Chunks are split at sentence boundaries (using punctuation look-ahead).
- **Retrieval**: Retrieves top 10 chunks from Qdrant and uses the top 5 for generation.
- **Grounding**: The LLM is strictly instructed to only use the provided context.
