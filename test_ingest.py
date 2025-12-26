from rag_service import RagService
import os

try:
    service = RagService()
    print("RagService initialized")
    folder = os.path.join(os.getcwd(), "documents")
    num = service.ingest_documents(folder)
    print(f"Ingested {num} chunks")
except Exception as e:
    import traceback
    traceback.print_exc()
