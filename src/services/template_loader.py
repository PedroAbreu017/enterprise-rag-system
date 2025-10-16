"""
Template Loader - Sistema de Carregamento de Templates
Carrega configurações, prompts e bases de conhecimento por vertical
"""
import os
import json
import yaml
from typing import Dict, List, Optional
from pathlib import Path


class TemplateLoader:
    """
    Carrega templates de diferentes verticais
    
    Estrutura esperada:
    templates/
        healthcare/
            knowledge/
                agendamento.txt
                especialidades.txt
                ...
            config.json
            prompts.yaml
        ecommerce/
            ...
    """
    
    def __init__(self, templates_dir: str = "./templates"):
        self.templates_dir = Path(templates_dir)
        self.available_templates = self._scan_templates()
        
    def _scan_templates(self) -> List[str]:
        """Escaneia diretório e lista templates disponíveis"""
        if not self.templates_dir.exists():
            print(f"[WARN] Diretório de templates não encontrado: {self.templates_dir}")
            return []
        
        templates = []
        for item in self.templates_dir.iterdir():
            if item.is_dir() and (item / "config.json").exists():
                templates.append(item.name)
        
        print(f"Templates disponíveis: {templates}")
        return templates
    
    def load_template(self, template_name: str) -> Optional[Dict]:
        """
        Carrega template completo (config + prompts + knowledge)
        
        Returns:
            {
                "name": "healthcare",
                "config": {...},
                "prompts": {...},
                "knowledge_files": ["file1.txt", ...],
                "knowledge_path": Path(...)
            }
        """
        if template_name not in self.available_templates:
            print(f"[ERROR] Template '{template_name}' não encontrado")
            return None
        
        template_path = self.templates_dir / template_name
        
        try:
            # Carrega config.json
            with open(template_path / "config.json", "r", encoding="utf-8") as f:
                config = json.load(f)
            
            # Carrega prompts.yaml
            prompts = {}
            prompts_file = template_path / "prompts.yaml"
            if prompts_file.exists():
                with open(prompts_file, "r", encoding="utf-8") as f:
                    prompts = yaml.safe_load(f)
            
            # Lista arquivos de conhecimento
            knowledge_path = template_path / "knowledge"
            knowledge_files = []
            if knowledge_path.exists():
                knowledge_files = [
                    f.name for f in knowledge_path.iterdir() 
                    if f.is_file() and f.suffix == ".txt"
                ]
            
            return {
                "name": template_name,
                "config": config,
                "prompts": prompts,
                "knowledge_files": knowledge_files,
                "knowledge_path": knowledge_path
            }
            
        except Exception as e:
            print(f"[ERROR] Falha ao carregar template '{template_name}': {e}")
            return None
    
    def load_knowledge_base(self, template_name: str) -> List[str]:
        """
        Carrega todos os documentos da base de conhecimento
        
        Returns:
            Lista de strings, cada uma sendo o conteúdo de um arquivo
        """
        template = self.load_template(template_name)
        if not template:
            return []
        
        documents = []
        knowledge_path = template["knowledge_path"]
        
        for filename in sorted(template["knowledge_files"]):
            file_path = knowledge_path / filename
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    documents.append(content)
                    print(f"Carregado: {filename} ({len(content)} chars)")
            except Exception as e:
                print(f"[WARN] Erro ao ler {filename}: {e}")
        
        print(f"Total: {len(documents)} documentos carregados")
        return documents
    
    def get_prompt_template(self, template_name: str, prompt_type: str = "system_prompt") -> str:
        """
        Retorna prompt específico do template
        
        Args:
            template_name: Nome do template
            prompt_type: "system_prompt", "user_greeting", etc
        """
        template = self.load_template(template_name)
        if not template or "prompts" not in template:
            return self._default_prompt()
        
        return template["prompts"].get(prompt_type, self._default_prompt())
    
    def get_config(self, template_name: str, key: str = None) -> Dict:
        """Retorna configuração do template"""
        template = self.load_template(template_name)
        if not template:
            return {}
        
        config = template["config"]
        if key:
            return config.get(key)
        return config
    
    def list_templates(self) -> List[Dict]:
        """Lista todos templates com metadados"""
        templates_info = []
        
        for template_name in self.available_templates:
            template = self.load_template(template_name)
            if template:
                config = template["config"]
                templates_info.append({
                    "name": template_name,
                    "vertical": config.get("vertical", template_name),
                    "chatbot_name": config.get("chatbot_name", "Assistant"),
                    "company_name": config.get("branding", {}).get("company_name", "Company"),
                    "knowledge_files_count": len(template["knowledge_files"]),
                    "collections": config.get("collections", [])
                })
        
        return templates_info
    
    def _default_prompt(self) -> str:
        """Prompt padrão caso template não tenha"""
        return """Você é um assistente prestativo. Use o contexto para responder de forma concisa.

Se não souber, diga "Não encontrei informações sobre isso".

Contexto: {context}

Histórico: {chat_history}

Pergunta: {question}

Resposta (seja breve e direto):"""


# Funções auxiliares para uso direto

def load_template_into_rag(template_name: str, rag_engine, collection_name: str = None):
    """
    Helper: Carrega template diretamente no RAG Engine
    
    Usage:
        load_template_into_rag("healthcare", rag_engine, "clinica_saude")
    """
    loader = TemplateLoader()
    
    # Define nome da coleção
    if not collection_name:
        collection_name = template_name
    
    # Carrega documentos
    print(f"\n📚 Carregando template '{template_name}'...")
    documents = loader.load_knowledge_base(template_name)
    
    if not documents:
        print(f"[ERROR] Nenhum documento encontrado no template '{template_name}'")
        return False
    
    # Indexa no RAG
    print(f"\n🔍 Indexando {len(documents)} documentos na coleção '{collection_name}'...")
    try:
        chunks = rag_engine.index_documents(
            documents=documents,
            collection_name=collection_name,
            chunk_size=800,
            chunk_overlap=150
        )
        print(f"✅ Indexado com sucesso: {chunks} chunks")
        return True
    except Exception as e:
        print(f"[ERROR] Falha ao indexar: {e}")
        return False


def get_template_prompt(template_name: str) -> str:
    """
    Helper: Retorna prompt do template
    
    Usage:
        prompt = get_template_prompt("healthcare")
    """
    loader = TemplateLoader()
    return loader.get_prompt_template(template_name, "system_prompt")


if __name__ == "__main__":
    # Teste do sistema
    print("=== Template Loader - Teste ===\n")
    
    loader = TemplateLoader()
    
    print(f"Templates disponíveis: {loader.available_templates}\n")
    
    # Lista templates com detalhes
    templates = loader.list_templates()
    for t in templates:
        print(f"📦 {t['name']}")
        print(f"   Empresa: {t['company_name']}")
        print(f"   Bot: {t['chatbot_name']}")
        print(f"   Arquivos: {t['knowledge_files_count']}")
        print()
    
    # Testa carregamento
    if templates:
        first_template = templates[0]["name"]
        print(f"Testando carregamento de '{first_template}'...")
        docs = loader.load_knowledge_base(first_template)
        print(f"Documentos carregados: {len(docs)}")