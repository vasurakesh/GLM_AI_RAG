from django.http import JsonResponse
from django.db import connection
from services.ai.ollama_service import OllamaEmbeddingService
from services.vector_db.factory import get_vector_db_service

def health_check(request):
    status = {"status": "unhealthy", "components": {}}
    
    # 1. Check Database
    try:
        connection.ensure_connection()
        status["components"]["database"] = "ok"
    except Exception as e:
        status["components"]["database"] = f"error: {str(e)}"
        
    # 2. Check Ollama
    try:
        ollama = OllamaEmbeddingService()
        ollama.client.list()
        status["components"]["ollama"] = "ok"
    except Exception as e:
        status["components"]["ollama"] = f"error: {str(e)}"

    # 3. Check Vector DB
    try:
        vector_db = get_vector_db_service()
        status["components"]["vector_db"] = "ok"
    except Exception as e:
        status["components"]["vector_db"] = f"error: {str(e)}"

    # Determine overall status
    if all(v == "ok" for v in status["components"].values()):
        status["status"] = "healthy"

    return JsonResponse(status)