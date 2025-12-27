import os
import hashlib
import uuid
import re
import tiktoken
from typing import List, Dict
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.http import models
from dotenv import load_dotenv

from pypdf import PdfReader

load_dotenv()

class RagService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.qdrant_client = QdrantClient(
            url=os.getenv("QDRANT_URL", "http://localhost:6333"),
            api_key=os.getenv("QDRANT_API_KEY")
        )
        self.collection_name = os.getenv("COLLECTION_NAME", "document_chunks")
        self.encoder = tiktoken.get_encoding("cl100k_base")
        self.embedding_model = "text-embedding-3-small"
        self.chunk_size = 500
        self.overlap = 75

    def init_collection(self):
        """Create Qdrant collection if it doesn't exist."""
        collections = self.qdrant_client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        
        if not exists:
            self.qdrant_client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE),
            )

    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding using OpenAI."""
        text = text.replace("\n", " ")
        try:
            return self.openai_client.embeddings.create(input=[text], model=self.embedding_model).data[0].embedding
        except Exception as e:
            print(f"Error getting embedding: {e}")
            # Return zero vector if error, though better to handle retry or skip
            return [0.0] * 1536

    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks of ~500 tokens with ~75 tokens overlap, respecting sentence boundaries."""
        # Simple sentence splitter
        sentences = re.split(r'(?<=[.!?])\s+', text)
        chunks = []
        current_chunk = []
        current_tokens = 0

        for sentence in sentences:
            sentence_tokens = len(self.encoder.encode(sentence))
            
            if current_tokens + sentence_tokens > self.chunk_size:
                # Add current chunk to list
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                
                # Create overlap: keep sentences from the end of the current chunk
                overlap_chunk = []
                overlap_tokens = 0
                for s in reversed(current_chunk):
                    s_tokens = len(self.encoder.encode(s))
                    if overlap_tokens + s_tokens <= self.overlap:
                        overlap_chunk.insert(0, s)
                        overlap_tokens += s_tokens
                    else:
                        break
                
                current_chunk = overlap_chunk + [sentence]
                current_tokens = overlap_tokens + sentence_tokens
            else:
                current_chunk.append(sentence)
                current_tokens += sentence_tokens

        if current_chunk:
            chunks.append(" ".join(current_chunk))
            
        return chunks

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings in batch."""
        clean_texts = [t.replace("\n", " ") for t in texts]
        try:
            response = self.openai_client.embeddings.create(input=clean_texts, model=self.embedding_model)
            return [data.embedding for data in response.data]
        except Exception as e:
            print(f"Error getting embeddings batch: {e}")
            return [[0.0] * 1536 for _ in texts]

    def ingest_documents(self, folder_path: str):
        """Read .txt and .pdf files, chunk them, and store in Qdrant."""
        self.init_collection()
        
        total_chunks = 0
        idx_offset = 0
        
        # Check current max id in collection to avoid collisions if re-ingesting
        # For simplicity in this POC, we'll just use a counter or clear collection
        # Let's clear collection for a fresh start if requested, or just append
        
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            title = filename
            text = ""

            print(f"Processing {filename}...")
            if filename.endswith(".txt"):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    title_match = re.search(r"^TITLE:\s*(.*)", content, re.IGNORECASE)
                    if title_match:
                        title = title_match.group(1).strip()
                        text = re.sub(r"^TITLE:\s*.*", "", content, flags=re.IGNORECASE).strip()
                    else:
                        text = content
            
            elif filename.endswith(".pdf"):
                try:
                    reader = PdfReader(file_path)
                    title = filename.replace(".pdf", "").replace("- Wikipedia", "").strip()
                    for page in reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                except Exception as e:
                    print(f"Error reading PDF {filename}: {e}")
                    continue

            print(f"  Extracted {len(text)} characters of text.")
            if text.strip():
                print(f"  Text preview: {text[:500]}...")
                chunks = self.chunk_text(text)
                print(f"  Split into {len(chunks)} chunks. Generating embeddings...")
                
                # Process chunks in batches for embeddings
                embed_batch_size = 20
                points = []
                
                for i in range(0, len(chunks), embed_batch_size):
                    batch = chunks[i:i + embed_batch_size]
                    embeddings = self.get_embeddings_batch(batch)
                    
                    for j, chunk in enumerate(batch):
                        points.append(models.PointStruct(
                            id=str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{title}_{i+j}")),
                            vector=embeddings[j],
                            payload={
                                "text": chunk,
                                "title": title
                            }
                        ))
                
                if points:
                    print(f"  Upserting {len(points)} points to Qdrant...")
                    # Batch upsert to Qdrant
                    qdrant_batch_size = 100
                    for i in range(0, len(points), qdrant_batch_size):
                        self.qdrant_client.upsert(
                            collection_name=self.collection_name,
                            points=points[i:i + qdrant_batch_size]
                        )
                    idx_offset += len(points)
                    total_chunks += len(points)
                    print(f"  Done with {filename}")

        return total_chunks

    def retrieve_context(self, question: str, top_k: int = 15) -> List[Dict]:
        """Retrieve top relevant chunks."""
        question_embedding = self.get_embedding(question)
        
        search_result = self.qdrant_client.search(
            collection_name=self.collection_name,
            query_vector=question_embedding,
            limit=top_k
        )
        
        print(f"DEBUG: Retrieved {len(search_result)} chunks")
        for hit in search_result:
            text_snippet = hit.payload.get('text', '')[:100].replace('\n', ' ')
            print(f"  - Score: {hit.score:.4f}, Source: {hit.payload.get('title', 'Unknown')}, Text: {text_snippet}...")
        return [hit.payload for hit in search_result]

    def generate_answer(self, question: str, context_chunks: List[Dict]) -> Dict:
        """Answer question using top 5-7 chunks as context."""
        # Use more chunks for context
        relevant_context = "\n\n".join([c["text"] for c in context_chunks[:7]])
        sources = list(set([c["title"] for c in context_chunks[:7]]))
        
        print(f"DEBUG: Context length: {len(relevant_context)} chars")
        print(f"DEBUG: Context snippet: {relevant_context[:200]}...")
        
        prompt = f"""You are a knowledgeable assistant. Use the provided context to answer the user's question.
If the context contains enough information to answer, provide a detailed response. 
If the context clearly does not contain the answer, say: "I do not have enough information in the provided documents."

CONTEXT:
{relevant_context}

QUESTION:
{question}
"""

        print(f"DEBUG: Sending to OpenAI (model: gpt-4o-mini)...")
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                timeout=30.0  # Force a timeout if OpenAI is slow
            )
            answer = response.choices[0].message.content
            print(f"DEBUG: Received answer from OpenAI ({len(answer)} chars)")
        except Exception as e:
            print(f"DEBUG: OpenAI Error: {str(e)}")
            answer = f"Error communicating with OpenAI: {str(e)}"

        return {
            "answer": answer,
            "sources": sources
        }
