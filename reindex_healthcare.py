from src.services.rag_engine import RAGEngine
from src.services.template_loader import TemplateLoader

# Carrega template
loader = TemplateLoader()
docs = loader.load_knowledge_base('healthcare')

print(f"📚 Carregados: {len(docs)} documentos")

# Inicializa RAG
rag = RAGEngine()

# Indexa
chunks = rag.index_documents(
    documents=docs,
    collection_name='healthcare'
)

print(f"✅ Indexado: {chunks} chunks na coleção 'healthcare'")