"""
Rotas de administração do sistema
"""
from fastapi import APIRouter, Query
from typing import Dict
import sys
import platform

router = APIRouter(prefix="/admin", tags=["Admin"])

# Dependências
rag_engine = None

def init_dependencies(rag):
    """Inicializa dependências"""
    global rag_engine
    rag_engine = rag

@router.get("/stats")
async def get_stats():
    """
    Estatísticas do sistema
    
    - Total de queries
    - Documentos por coleção
    - Uso geral
    """
    return rag_engine.get_stats()

@router.get("/health")
async def health_check():
    """Health check detalhado"""
    stats = rag_engine.get_stats()
    
    return {
        "status": "healthy" if rag_engine.initialized else "degraded",
        "initialized": rag_engine.initialized,
        "collections": len(stats["collections_list"]),
        "total_queries": stats["total_queries"],
        "total_documents": stats["total_documents"]
    }

@router.get("/info")
async def system_info():
    """Informações do sistema"""
    return {
        "python_version": sys.version,
        "platform": platform.platform(),
        "model": "llama3.2:3b",
        "embedding_model": "nomic-embed-text",
        "vector_db": "ChromaDB"
    }

# ===== NOVOS ENDPOINTS DE ANALYTICS =====

@router.get("/analytics/summary")
async def get_analytics_summary(
    days: int = Query(default=30, ge=1, le=365, description="Número de dias")
):
    """
    Resumo geral de analytics
    
    Retorna:
        - Total de queries
        - Queries de hoje
        - Tempo médio de resposta
        - Taxa de sucesso
        - Sessões ativas
    """
    from src.database.db_manager import get_db_manager
    
    db = get_db_manager()
    summary = db.get_stats_summary(days=days)
    
    return {
        "status": "success",
        "data": summary
    }

@router.get("/analytics/queries-timeline")
async def get_queries_timeline(
    days: int = Query(default=30, ge=1, le=365, description="Número de dias")
):
    """
    Timeline de queries por dia
    
    Retorna array: [{"date": "2025-10-08", "count": 15}, ...]
    """
    from src.database.db_manager import get_db_manager
    
    db = get_db_manager()
    timeline = db.get_queries_timeline(days=days)
    
    return {
        "status": "success",
        "data": timeline,
        "period": f"last_{days}_days"
    }

@router.get("/analytics/templates-usage")
async def get_templates_usage(
    days: int = Query(default=30, ge=1, le=365, description="Número de dias")
):
    """
    Distribuição de uso por template
    
    Retorna: [{"collection": "healthcare", "count": 45, "percentage": 25.5}, ...]
    """
    from src.database.db_manager import get_db_manager
    
    db = get_db_manager()
    usage = db.get_templates_usage(days=days)
    
    return {
        "status": "success",
        "data": usage,
        "total_templates": len(usage)
    }

@router.get("/analytics/response-times")
async def get_response_times(
    days: int = Query(default=30, ge=1, le=365, description="Número de dias")
):
    """
    Tempo médio de resposta por dia
    
    Retorna: [{"date": "2025-10-08", "avg_time": 1.25, "min_time": 0.5, "max_time": 3.2}, ...]
    """
    from src.database.db_manager import get_db_manager
    
    db = get_db_manager()
    times = db.get_response_times(days=days)
    
    return {
        "status": "success",
        "data": times
    }

@router.get("/analytics/top-questions")
async def get_top_questions(
    limit: int = Query(default=10, ge=1, le=50, description="Número de resultados"),
    days: int = Query(default=30, ge=1, le=365, description="Número de dias")
):
    """
    Perguntas mais frequentes
    
    Retorna: [{"question": "Como agendar?", "count": 8, "collection": "healthcare"}, ...]
    """
    from src.database.db_manager import get_db_manager
    
    db = get_db_manager()
    questions = db.get_top_questions(limit=limit, days=days)
    
    return {
        "status": "success",
        "data": questions,
        "total": len(questions)
    }

@router.post("/analytics/cleanup")
async def cleanup_old_data(
    days: int = Query(default=90, ge=30, le=365, description="Manter últimos X dias")
):
    """
    Remove dados antigos do banco (manutenção)
    
    Mantém apenas dados dos últimos X dias
    """
    from src.database.db_manager import get_db_manager
    
    db = get_db_manager()
    deleted = db.cleanup_old_data(days=days)
    
    return {
        "status": "success",
        "message": f"Removed {deleted} old records",
        "kept_days": days
    }