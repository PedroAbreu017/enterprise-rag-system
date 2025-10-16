"""
Setup Wizard - Configuração Interativa do Chatbot
Escolhe template e configura sistema automaticamente
"""
import sys
from pathlib import Path

# Adiciona root ao path
root_path = Path(__file__).parent
sys.path.insert(0, str(root_path))

from src.services.rag_engine import RAGEngine
from src.services.template_loader import TemplateLoader, load_template_into_rag


def print_banner():
    """Banner do wizard"""
    print("\n" + "="*60)
    print("🤖  RAG CHATBOT FRAMEWORK - SETUP WIZARD")
    print("="*60 + "\n")


def select_template(loader: TemplateLoader) -> str:
    """Menu de seleção de template"""
    templates = loader.list_templates()
    
    if not templates:
        print("❌ Nenhum template encontrado no diretório 'templates/'")
        print("\n💡 Certifique-se de ter a estrutura:")
        print("   templates/")
        print("     healthcare/")
        print("       config.json")
        print("       prompts.yaml")
        print("       knowledge/")
        print("         *.txt")
        return None
    
    print("📦 Templates Disponíveis:\n")
    for i, t in enumerate(templates, 1):
        print(f"{i}. {t['vertical'].upper()}")
        print(f"   └─ {t['company_name']}")
        print(f"   └─ Bot: {t['chatbot_name']}")
        print(f"   └─ Arquivos: {t['knowledge_files_count']}")
        print()
    
    while True:
        try:
            choice = input(f"Escolha um template (1-{len(templates)}): ").strip()
            idx = int(choice) - 1
            if 0 <= idx < len(templates):
                return templates[idx]["name"]
            else:
                print(f"❌ Opção inválida. Digite um número entre 1 e {len(templates)}")
        except ValueError:
            print("❌ Digite um número válido")
        except KeyboardInterrupt:
            print("\n\n👋 Setup cancelado pelo usuário")
            sys.exit(0)


def confirm_setup(template_name: str, loader: TemplateLoader) -> bool:
    """Confirmação antes de indexar"""
    template = loader.load_template(template_name)
    config = template["config"]
    
    print("\n" + "="*60)
    print(f"📋 RESUMO DA CONFIGURAÇÃO")
    print("="*60)
    print(f"Template: {template_name}")
    print(f"Vertical: {config.get('vertical', 'N/A')}")
    print(f"Empresa: {config.get('branding', {}).get('company_name', 'N/A')}")
    print(f"Chatbot: {config.get('chatbot_name', 'N/A')}")
    print(f"Documentos: {len(template['knowledge_files'])}")
    print(f"Coleções: {', '.join(config.get('collections', []))}")
    print("="*60 + "\n")
    
    while True:
        confirm = input("Confirma a instalação deste template? (s/n): ").strip().lower()
        if confirm in ['s', 'sim', 'y', 'yes']:
            return True
        elif confirm in ['n', 'nao', 'não', 'no']:
            return False
        else:
            print("❌ Digite 's' para sim ou 'n' para não")


def run_setup():
    """Executa wizard completo"""
    print_banner()
    
    # Inicializa loader
    print("🔍 Escaneando templates...\n")
    loader = TemplateLoader()
    
    # Seleciona template
    template_name = select_template(loader)
    if not template_name:
        print("\n❌ Setup abortado: nenhum template disponível")
        return
    
    # Confirmação
    if not confirm_setup(template_name, loader):
        print("\n❌ Setup cancelado pelo usuário")
        return
    
    # Pergunta nome da coleção
    print("\n📝 Nome da coleção no banco de dados")
    print("   (deixe vazio para usar nome do template)")
    collection_name = input(f"Nome da coleção [{template_name}]: ").strip() or template_name
    
    # Inicializa RAG Engine
    print("\n⚙️  Inicializando RAG Engine...")
    try:
        rag_engine = RAGEngine()
        if not rag_engine.initialized:
            print("❌ Falha ao inicializar RAG Engine")
            print("   Verifique se Ollama está rodando: ollama serve")
            return
        print("✅ RAG Engine inicializado")
    except Exception as e:
        print(f"❌ Erro ao inicializar RAG: {e}")
        return
    
    # Carrega e indexa template
    print(f"\n📚 Carregando template '{template_name}'...\n")
    success = load_template_into_rag(template_name, rag_engine, collection_name)
    
    if success:
        print("\n" + "="*60)
        print("✅ SETUP CONCLUÍDO COM SUCESSO!")
        print("="*60)
        print(f"\n📦 Template '{template_name}' instalado na coleção '{collection_name}'")
        print("\n🚀 Próximos passos:")
        print("   1. Inicie o servidor:")
        print("      python -m uvicorn src.main:app --reload --port 8000")
        print("\n   2. Acesse o dashboard:")
        print("      http://localhost:8000/dashboard/")
        print("\n   3. Teste o chatbot conversando sobre os tópicos do template")
        print("\n💡 Dica: Use a coleção '{collection_name}' nas requisições\n")
    else:
        print("\n❌ Setup falhou. Verifique os logs acima para detalhes")


def quick_setup(template_name: str, collection_name: str = None):
    """
    Setup rápido sem interação (para scripts)
    
    Usage:
        python setup.py healthcare
    """
    print(f"🚀 Setup rápido: {template_name}\n")
    
    loader = TemplateLoader()
    if template_name not in loader.available_templates:
        print(f"❌ Template '{template_name}' não encontrado")
        print(f"   Disponíveis: {', '.join(loader.available_templates)}")
        return
    
    collection_name = collection_name or template_name
    
    print(f"⚙️  Inicializando RAG Engine...")
    rag_engine = RAGEngine()
    
    if not rag_engine.initialized:
        print("❌ RAG Engine não inicializado. Verifique Ollama.")
        return
    
    print(f"📚 Carregando template '{template_name}'...")
    success = load_template_into_rag(template_name, rag_engine, collection_name)
    
    if success:
        print(f"✅ Template '{template_name}' instalado com sucesso!")
    else:
        print("❌ Falha no setup")


if __name__ == "__main__":
    # Verifica argumentos
    if len(sys.argv) > 1:
        # Modo não-interativo
        template_name = sys.argv[1]
        collection_name = sys.argv[2] if len(sys.argv) > 2 else None
        quick_setup(template_name, collection_name)
    else:
        # Modo interativo
        try:
            run_setup()
        except KeyboardInterrupt:
            print("\n\n👋 Setup interrompido pelo usuário")
            sys.exit(0)