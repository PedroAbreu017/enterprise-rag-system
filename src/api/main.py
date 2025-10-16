"""
API Principal - Chatbot RAG System
Sistema completo de RAG com Ollama
"""
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import sys

# Adiciona root ao path
root_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_path))

# Importa services
from src.services.rag_engine import RAGEngine
from src.services.conversation_manager import ConversationManager
from src.services.document_processor import DocumentProcessor
from src.services.whatsapp import WhatsAppClient

# Importa rotas
from src.api.routes import chat, documents, admin
from src.auth.router import router as auth_router


class NoCacheStaticFiles(StaticFiles):
    """StaticFiles sem cache para desenvolvimento"""
    
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        
        # Desabilita cache para CSS/JS
        if path.endswith(('.css', '.js', '.html')):
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
        
        return response


# Cria app
app = FastAPI(
    title="Chatbot RAG System",
    description="Sistema completo de RAG com Ollama, LangChain e ChromaDB",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

BASE_DIR = Path(__file__).parent.parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

if FRONTEND_DIR.exists():
    app.mount("/dashboard", NoCacheStaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
    print(f"Frontend servido em: {FRONTEND_DIR} (sem cache)")
else:
    print(f"AVISO: Diretório frontend não encontrado em {FRONTEND_DIR}")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializa serviços globais
print("Inicializando serviços...")
rag_engine = RAGEngine()
conversation_manager = ConversationManager()
document_processor = DocumentProcessor()
whatsapp_client = WhatsAppClient()

# Injeta dependências nas rotas
chat.init_dependencies(rag_engine, conversation_manager)
documents.init_dependencies(rag_engine, document_processor)
admin.init_dependencies(rag_engine)

# Registra rotas
app.include_router(auth_router)
app.include_router(chat.router)
app.include_router(documents.router)
app.include_router(admin.router)


# Servir login.html na raiz
@app.get("/login.html")
async def serve_login():
    """Serve a página de login"""
    login_path = FRONTEND_DIR / "login.html"
    if login_path.exists():
        return FileResponse(login_path)
    return {"detail": "Login page not found"}


# Endpoint raiz
@app.get("/", tags=["Root"])
async def root():
    """Informações da API"""
    return {
        "name": "Chatbot RAG System",
        "version": "2.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "health": "/admin/health",
            "stats": "/admin/stats",
            "chat": "/chat/message",
            "upload": "/documents/upload",
            "collections": "/documents/collections",
            "login": "/login.html"
        },
        "features": [
            "RAG com Ollama (local)",
            "Múltiplas coleções",
            "Histórico de conversação",
            "Upload de arquivos (PDF, DOCX, TXT)",
            "Busca semântica",
            "Autenticação JWT"
        ]
    }

# Eventos de lifecycle
@app.on_event("startup")
async def startup_event():
    """Executa na inicialização"""
    print("Sistema iniciado com sucesso")
    print(f"Documentação: http://localhost:8000/docs")

@app.on_event("shutdown")
async def shutdown_event():
    """Executa no shutdown"""
    print("Sistema encerrado")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)