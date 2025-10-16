"""
RAG Engine V4 - Com Sistema de Templates + Analytics Tracking
Suporta: múltiplas coleções, templates por vertical, prompts customizados, métricas automáticas
"""
from typing import List, Dict, Optional
import os
import time
from datetime import datetime
from pathlib import Path

from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate

from src.utils.logger import get_logger

logger = get_logger("rag_engine")


class RAGEngine:
    """
    RAG Engine completo com Ollama + Sistema de Templates + Analytics
    
    Features:
    - Múltiplas coleções (bases de conhecimento separadas)
    - Templates por vertical (healthcare, ecommerce, saas, etc)
    - Prompts customizáveis
    - Filtros de metadata
    - Estatísticas de uso
    - Tracking automático de métricas no SQLite
    """
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        logger.info("inicializando_rag_engine")
        
        self.persist_directory = persist_directory
        self.collections = {}
        self.chains = {}
        self.templates = {}
        self.stats = {
            "total_queries": 0,
            "total_documents": 0,
            "collections": {}
        }
        
        # Inicializa database manager para analytics
        try:
            from src.database.db_manager import get_db_manager
            self.db_manager = get_db_manager()
            print("✅ Analytics database initialized")
        except Exception as e:
            print(f"[WARN] Analytics database not available: {e}")
            self.db_manager = None
        
        try:
            # Embeddings
            self.embeddings = OllamaEmbeddings(
                model="nomic-embed-text",
                base_url="http://localhost:11434"
            )
            
            # LLM otimizado
            self.llm = Ollama(
                model="llama3.2:3b",
                base_url="http://localhost:11434",
                temperature=0.7,
                num_ctx=2048,
                num_predict=128,
                top_k=40,
                top_p=0.9
            )
            
            self.initialized = True
            
            # Carrega templates disponíveis
            try:
                from src.services.template_loader import TemplateLoader
                loader = TemplateLoader()
                print(f"Templates detectados: {loader.available_templates}")
                for template_name in loader.available_templates:
                    template_data = loader.load_template(template_name)
                    if template_data:
                        self.templates[template_name] = template_data
                        print(f"✅ Template '{template_name}' carregado com prompts")
            except Exception as e:
                print(f"[WARN] Não foi possível carregar templates: {e}")

            # Carrega coleções existentes
            self._load_collection("default")
            
            if os.path.exists(self.persist_directory):
                for item in os.listdir(self.persist_directory):
                    collection_path = os.path.join(self.persist_directory, item)
                    if os.path.isdir(collection_path) and item != "default":
                        self._load_collection(item)
            
        except Exception as e:
            print(f"Erro ao inicializar: {e}")
            self.initialized = False
    
    def set_template_config(self, collection_name: str, template_config: Dict):
        """Define configuração de template para uma coleção"""
        self.templates[collection_name] = template_config
        print(f"Template configurado para coleção '{collection_name}'")
        
        if collection_name in self.collections:
            self._create_chain(collection_name)
    
    def create_collection(self, collection_name: str = "default", template_config: Dict = None) -> bool:
        """Cria nova coleção, opcionalmente com template"""
        if not self.initialized:
            return False
        
        collection_path = os.path.join(self.persist_directory, collection_name)
        
        try:
            self.collections[collection_name] = {
                "vectorstore": None,
                "path": collection_path,
                "created_at": datetime.now().isoformat(),
                "doc_count": 0
            }
            
            self.stats["collections"][collection_name] = {
                "queries": 0,
                "documents": 0
            }
            
            if template_config:
                self.set_template_config(collection_name, template_config)
            
            print(f"Coleção '{collection_name}' criada")
            return True
        except Exception as e:
            print(f"Erro ao criar coleção: {e}")
            return False
    
    def _load_collection(self, collection_name: str = "default"):
        """Carrega coleção existente"""
        collection_path = os.path.join(self.persist_directory, collection_name)
        
        if os.path.exists(collection_path):
            try:
                vectorstore = Chroma(
                    persist_directory=collection_path,
                    embedding_function=self.embeddings,
                    collection_name=collection_name
                )
                
                self.collections[collection_name] = {
                    "vectorstore": vectorstore,
                    "path": collection_path,
                    "doc_count": vectorstore._collection.count()
                }
                
                self._create_chain(collection_name)
                
                print(f"Coleção '{collection_name}' carregada ({self.collections[collection_name]['doc_count']} docs)")
            except Exception as e:
                print(f"Erro ao carregar coleção: {e}")
    
    def index_documents(
        self, 
        documents: List[str], 
        metadata: List[Dict] = None,
        collection_name: str = "default",
        chunk_size: int = 800,
        chunk_overlap: int = 150,
        template_config: Dict = None
    ) -> int:
        """Indexa documentos em uma coleção específica"""
        if not self.initialized:
            raise ValueError("RAG não inicializado")
        
        if collection_name not in self.collections:
            self.create_collection(collection_name, template_config)
        
        if template_config:
            self.set_template_config(collection_name, template_config)
        
        logger.info("indexando_documentos", num_docs=len(documents), collection=collection_name)
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
        )
        
        chunks = []
        chunk_metadata = []
        
        for i, doc in enumerate(documents):
            doc_chunks = text_splitter.split_text(doc)
            chunks.extend(doc_chunks)
            
            base_meta = metadata[i] if metadata and i < len(metadata) else {}
            base_meta["doc_index"] = i
            base_meta["collection"] = collection_name
            base_meta["indexed_at"] = datetime.now().isoformat()
            base_meta = {k: str(v) for k, v in base_meta.items()}
            
            for j in range(len(doc_chunks)):
                chunk_meta = {**base_meta, "chunk_index": str(j)}
                chunk_metadata.append(chunk_meta)
        
        collection_path = self.collections[collection_name]["path"]
        
        if self.collections[collection_name]["vectorstore"] is None:
            vectorstore = Chroma.from_texts(
                texts=chunks,
                embedding=self.embeddings,
                metadatas=chunk_metadata,
                persist_directory=collection_path,
                collection_name=collection_name
            )
            self.collections[collection_name]["vectorstore"] = vectorstore
        else:
            self.collections[collection_name]["vectorstore"].add_texts(
                texts=chunks,
                metadatas=chunk_metadata
            )
        
        self.collections[collection_name]["doc_count"] = len(chunks)
        self.stats["total_documents"] += len(chunks)

        if collection_name not in self.stats["collections"]:
            self.stats["collections"][collection_name] = {"queries":0, "documents": 0}

        self.stats["collections"][collection_name]["documents"] = len(chunks)    
        
        self._create_chain(collection_name)
        
        logger.info("documentos_indexados", chunks=len(chunks), collection=collection_name)
        return len(chunks)
    
    def _create_chain(self, collection_name: str = "default"):
        """Cria chain conversacional para a coleção com prompt do template"""
        if collection_name not in self.collections:
            print(f"[WARN] Tentando criar chain para coleção inexistente: {collection_name}")
            return
        
        vectorstore = self.collections[collection_name]["vectorstore"]
        if vectorstore is None:
            print(f"[WARN] Vectorstore é None para coleção: {collection_name}")
            return
        
        try:
            # Usa prompt do template se disponível
            if collection_name in self.templates:
                template_prompts = self.templates[collection_name].get("prompts", {})
                system_prompt = template_prompts.get("system_prompt", self._default_prompt())
                print(f"Usando prompt customizado do template para '{collection_name}'")
            else:
                system_prompt = self._default_prompt()
                print(f"Usando prompt padrão para '{collection_name}'")
            
            PROMPT = PromptTemplate(
                template=system_prompt,
                input_variables=["context", "chat_history", "question"]
            )
            
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="answer"
            )
            
            self.chains[collection_name] = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=vectorstore.as_retriever(
                    search_type="similarity",
                    search_kwargs={"k": 3}
                ),
                memory=memory,
                return_source_documents=True,
                combine_docs_chain_kwargs={"prompt": PROMPT}
            )
            
            print(f"Chain criada para coleção '{collection_name}'")
            
        except Exception as e:
            print(f"Erro ao criar chain para '{collection_name}': {e}")
    
    def query(
        self, 
        question: str, 
        collection_name: str = "default",
        chat_history: List[tuple] = None,
        filter_metadata: Dict = None,
        session_id: str = None
    ) -> Dict:
        """
        Faz pergunta ao sistema RAG com tracking automático de métricas
        
        Args:
            question: Pergunta do usuário
            collection_name: Nome da coleção/template
            chat_history: Histórico de conversa
            filter_metadata: Filtros de metadata
            session_id: ID da sessão para tracking
        
        Returns:
            Dict com answer, sources, collection, timestamp, response_time
        """
        if not self.initialized:
            return self._error_response("Sistema não inicializado")
        
        if collection_name not in self.collections:
            return self._error_response(f"Coleção '{collection_name}' não encontrada")
        
        if collection_name not in self.chains:
            return self._error_response(f"Chain não criada para '{collection_name}'")
        
        # Inicia tracking de tempo
        start_time = time.time()
        success = True
        error_message = None
        
        try:
            logger.info("processando_query", collection=collection_name, question_preview=question[:50])
            
            result = self.chains[collection_name]({
                "question": question,
                "chat_history": chat_history or []
            })
            
            sources = []
            for doc in result.get("source_documents", []):
                sources.append({
                    "content": doc.page_content[:200],
                    "metadata": doc.metadata
                })
            
            # Atualiza stats em memória
            self.stats["total_queries"] += 1
            if collection_name in self.stats["collections"]:
                self.stats["collections"][collection_name]["queries"] += 1
            
            # Calcula tempo de resposta
            response_time = time.time() - start_time
            
            response = {
                "answer": result["answer"],
                "sources": sources,
                "collection": collection_name,
                "timestamp": datetime.now().isoformat(),
                "response_time": round(response_time, 2)
            }
            
            # Salva métricas no banco (não bloqueia se falhar)
            if self.db_manager and session_id:
                try:
                    self.db_manager.log_query(
                        session_id=session_id,
                        collection=collection_name,
                        question=question,
                        response_time=response_time,
                        sources_count=len(sources),
                        success=True,
                        error_message=None
                    )
                except Exception as e:
                    print(f"[WARN] Falha ao salvar métricas: {e}")
            
            return response
            
        except Exception as e:
            success = False
            error_message = str(e)
            response_time = time.time() - start_time
            
            print(f"Erro ao processar query: {e}")
            import traceback
            traceback.print_exc()
            
            # Salva erro no banco
            if self.db_manager and session_id:
                try:
                    self.db_manager.log_query(
                        session_id=session_id,
                        collection=collection_name,
                        question=question,
                        response_time=response_time,
                        sources_count=0,
                        success=False,
                        error_message=error_message
                    )
                except Exception as log_error:
                    print(f"[WARN] Falha ao salvar erro: {log_error}")
            
            return self._error_response(str(e))
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas de uso"""
        return {
            **self.stats,
            "collections_list": list(self.collections.keys()),
            "templates_configured": list(self.templates.keys()),
            "initialized": self.initialized
        }
    
    def list_collections(self) -> List[str]:
        """Lista todas as coleções"""
        return list(self.collections.keys())
    
    def delete_collection(self, collection_name: str) -> bool:
        """Deleta uma coleção"""
        if collection_name in self.collections:
            del self.collections[collection_name]
            if collection_name in self.chains:
                del self.chains[collection_name]
            if collection_name in self.templates:
                del self.templates[collection_name]
            return True
        return False
    
    def _default_prompt(self) -> str:
        """Prompt padrão quando não há template"""
        return """Você é um assistente prestativo. Use o contexto para responder de forma concisa.

Se não souber, diga "Não encontrei informações sobre isso".

Contexto: {context}

Histórico: {chat_history}

Pergunta: {question}

Resposta (seja breve e direto):"""
    
    def _error_response(self, error: str) -> Dict:
        """Resposta de erro padronizada"""
        return {
            "answer": f"Erro: {error}",
            "sources": [],
            "collection": None,
            "timestamp": datetime.now().isoformat(),
            "response_time": 0
        }