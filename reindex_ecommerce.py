from src.services.rag_engine import RAGEngine
from src.services.template_loader import TemplateLoader

loader = TemplateLoader()
docs = loader.load_knowledge_base('ecommerce')
print(f"📚 Carregados: {len(docs)} documentos")

rag = RAGEngine()
chunks = rag.index_documents(documents=docs, collection_name='ecommerce')
print(f"✅ Indexado: {chunks} chunks")