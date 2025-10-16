"""
Rotas de chat/conversação
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/chat", tags=["Chat"])

# Dependências
rag_engine = None
conversation_manager = None

def init_dependencies(rag, conv_manager):
    """Inicializa dependências"""
    global rag_engine, conversation_manager
    rag_engine = rag
    conversation_manager = conv_manager


class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None
    collection: str = "default"


@router.post("/message")
async def send_message(request: ChatRequest):
    """
    Envia mensagem ao chatbot
    
    - Processa pergunta com RAG
    - Salva histórico
    - Retorna resposta + fontes
    - Tracking automático de métricas
    """
    try:
        # Gera session_id se não fornecido
        if not request.session_id:
            import uuid
            request.session_id = str(uuid.uuid4())
        
        # Busca histórico da sessão
        history = conversation_manager.get_history(request.session_id)
        
        # Query com tracking automático (passa session_id!)
        result = rag_engine.query(
            question=request.question,
            collection_name=request.collection,
            chat_history=history,
            session_id=request.session_id  # ← IMPORTANTE: tracking de métricas
        )
        
        # Salva mensagens no histórico
        conversation_manager.add_message(
            session_id=request.session_id,
            role="user",
            content=request.question
        )
        
        conversation_manager.add_message(
            session_id=request.session_id,
            role="assistant",
            content=result["answer"],
            metadata={"sources": len(result.get("sources", []))}
        )
        
        return {
            "status": "success",
            "message": result["answer"],
            "sources": result.get("sources", []),
            "collection": result.get("collection"),
            "session_id": request.session_id,
            "response_time": result.get("response_time", 0)
        }
        
    except Exception as e:
        print(f"Erro no chat: {e}")
        import traceback
        traceback.print_exc()
        
        return {
            "status": "error",
            "message": f"Erro ao processar mensagem: {str(e)}",
            "sources": [],
            "session_id": request.session_id
        }


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """Retorna histórico de uma sessão"""
    try:
        messages = conversation_manager.get_messages(session_id)
        
        return {
            "status": "success",
            "session_id": session_id,
            "messages": messages,
            "count": len(messages)
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Limpa histórico de uma sessão"""
    try:
        conversation_manager.clear_session(session_id)
        
        return {
            "status": "success",
            "message": f"Histórico da sessão {session_id} limpo"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }