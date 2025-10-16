"""
Rotas de gerenciamento de documentos
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional
import tempfile
import os

router = APIRouter(prefix="/documents", tags=["Documents"])

# Schemas
class IndexRequest(BaseModel):
    documents: List[str]
    metadata: Optional[List[dict]] = None
    collection: Optional[str] = "default"

class SearchRequest(BaseModel):
    query: str
    collection: Optional[str] = "default"
    limit: Optional[int] = 5

# Dependências
rag_engine = None
document_processor = None

def init_dependencies(rag, doc_processor):
    """Inicializa dependências"""
    global rag_engine, document_processor
    rag_engine = rag
    document_processor = doc_processor

# Endpoints
@router.post("/index")
async def index_documents(request: IndexRequest):
    """
    Indexa documentos de texto
    
    - Suporta múltiplas coleções
    - Adiciona metadata customizada
    """
    try:
        num_indexed = rag_engine.index_documents(
            documents=request.documents,
            metadata=request.metadata,
            collection_name=request.collection
        )
        
        return {
            "status": "success",
            "chunks_indexed": num_indexed,
            "collection": request.collection
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    collection: str = "default"
):
    """
    Upload e indexação de arquivo (PDF, DOCX, TXT)
    
    - Processa automaticamente
    - Extrai texto e indexa
    """
    try:
        # Valida extensão
        allowed_extensions = ['.txt', '.pdf', '.docx', '.md']
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Tipo de arquivo não suportado. Use: {allowed_extensions}"
            )
        
        # Salva temporariamente
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            # Processa arquivo
            if document_processor:
                doc_data = document_processor.process_file(tmp_path)
                
                if doc_data["type"] == "error":
                    raise HTTPException(
                        status_code=500,
                        detail=doc_data["metadata"].get("error", "Erro ao processar")
                    )
                
                # Indexa
                num_indexed = rag_engine.index_documents(
                    documents=[doc_data["content"]],
                    metadata=[doc_data["metadata"]],
                    collection_name=collection
                )
                
                return {
                    "status": "success",
                    "filename": file.filename,
                    "chunks_indexed": num_indexed,
                    "collection": collection
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail="Document processor não disponível"
                )
                
        finally:
            # Remove arquivo temporário
            os.unlink(tmp_path)
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search")
async def search_documents(request: SearchRequest):
    """
    Busca semântica nos documentos indexados
    
    - Retorna chunks mais relevantes
    - Não gera resposta completa
    """
    try:
        # Usa o retriever diretamente
        collection = request.collection
        
        if collection not in rag_engine.collections:
            raise HTTPException(
                status_code=404,
                detail=f"Coleção '{collection}' não encontrada"
            )
        
        vectorstore = rag_engine.collections[collection]["vectorstore"]
        
        if not vectorstore:
            raise HTTPException(
                status_code=404,
                detail="Nenhum documento indexado nesta coleção"
            )
        
        # Busca
        docs = vectorstore.similarity_search(
            request.query,
            k=request.limit
        )
        
        results = [
            {
                "content": doc.page_content,
                "metadata": doc.metadata
            }
            for doc in docs
        ]
        
        return {
            "status": "success",
            "query": request.query,
            "results": results,
            "total": len(results)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/collections")
async def list_collections():
    """Lista todas as coleções disponíveis"""
    collections = rag_engine.list_collections()
    
    details = {}
    for coll in collections:
        details[coll] = {
            "doc_count": rag_engine.collections[coll].get("doc_count", 0),
            "path": rag_engine.collections[coll].get("path", "")
        }
    
    return {
        "collections": collections,
        "total": len(collections),
        "details": details
    }

@router.delete("/collections/{collection_name}")
async def delete_collection(collection_name: str):
    """Deleta uma coleção"""
    if collection_name == "default":
        raise HTTPException(
            status_code=400,
            detail="Não é possível deletar a coleção 'default'"
        )
    
    success = rag_engine.delete_collection(collection_name)
    
    if success:
        return {
            "status": "success",
            "message": f"Coleção '{collection_name}' deletada"
        }
    else:
        raise HTTPException(
            status_code=404,
            detail=f"Coleção '{collection_name}' não encontrada"
        )