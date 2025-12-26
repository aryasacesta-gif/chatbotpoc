import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from rag_service import RagService

app = FastAPI(title="Simple RAG Chatbot POC")
rag_service = RagService()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: list[str]

@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.post("/ingest")
async def ingest_docs():
    try:
        folder_path = os.path.join(os.path.dirname(__file__), "documents")
        if not os.path.exists(folder_path):
            raise HTTPException(status_code=404, detail="Documents folder not found")
        
        num_chunks = rag_service.ingest_documents(folder_path)
        return {"status": "success", "message": f"Ingested {num_chunks} chunks."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Retrieve context
        context_chunks = rag_service.retrieve_context(request.question)
        
        if not context_chunks:
            return {
                "answer": "I do not have enough information in the provided documents.",
                "sources": []
            }
        
        # Generate answer
        result = rag_service.generate_answer(request.question, context_chunks)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
