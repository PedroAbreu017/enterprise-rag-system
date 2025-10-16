"""
Gerenciador de conversações com histórico persistente
"""
from typing import List, Dict, Tuple
from datetime import datetime
import json
from pathlib import Path

class ConversationManager:
    """Gerencia histórico de conversações"""
    
    def __init__(self, storage_path: str = "./conversations"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        self.conversations = {}
        print("ConversationManager inicializado")
    
    def create_session(self, session_id: str) -> Dict:
        """Cria nova sessão"""
        session = {
            "session_id": session_id,
            "created_at": datetime.now().isoformat(),
            "messages": [],
            "metadata": {}
        }
        self.conversations[session_id] = session
        self._save_session(session_id)
        return session
    
    def add_message(self, session_id: str, role: str, content: str, metadata: Dict = None):
        """Adiciona mensagem ao histórico"""
        if session_id not in self.conversations:
            self.create_session(session_id)
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.conversations[session_id]["messages"].append(message)
        self._save_session(session_id)
    
    def get_history(self, session_id: str, limit: int = 10) -> List[Tuple[str, str]]:
        """Retorna histórico formatado para LangChain"""
        if session_id not in self.conversations:
            self._load_session(session_id)
        
        if session_id not in self.conversations:
            return []
        
        messages = self.conversations[session_id]["messages"][-limit*2:]
        
        history = []
        for i in range(0, len(messages)-1, 2):
            if messages[i]["role"] == "user" and messages[i+1]["role"] == "assistant":
                history.append((messages[i]["content"], messages[i+1]["content"]))
        
        return history
    
    def get_full_history(self, session_id: str) -> List[Dict]:
        """Retorna histórico completo"""
        if session_id not in self.conversations:
            self._load_session(session_id)
        
        return self.conversations.get(session_id, {}).get("messages", [])
    
    def clear_session(self, session_id: str):
        """Limpa sessão"""
        if session_id in self.conversations:
            del self.conversations[session_id]
        
        session_file = self.storage_path / f"{session_id}.json"
        if session_file.exists():
            session_file.unlink()
    
    def _save_session(self, session_id: str):
        """Salva sessão em arquivo"""
        session_file = self.storage_path / f"{session_id}.json"
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(self.conversations[session_id], f, ensure_ascii=False, indent=2)
    
    def _load_session(self, session_id: str):
        """Carrega sessão de arquivo"""
        session_file = self.storage_path / f"{session_id}.json"
        if session_file.exists():
            with open(session_file, 'r', encoding='utf-8') as f:
                self.conversations[session_id] = json.load(f)