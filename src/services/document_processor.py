"""
Processador de documentos
"""
from typing import Dict
from pathlib import Path

class DocumentProcessor:
    """Processa diferentes tipos de documentos"""
    
    def __init__(self):
        self.supported_extensions = ['.txt', '.pdf', '.docx', '.md']
        print("DocumentProcessor inicializado")
    
    def process_file(self, file_path: str) -> Dict:
        """Processa arquivo baseado na extensão"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        extension = path.suffix.lower()
        
        if extension in ['.txt', '.md']:
            return self._process_text_file(path)
        elif extension == '.pdf':
            return self._process_pdf(path)
        elif extension == '.docx':
            return self._process_docx(path)
        else:
            raise ValueError(f"Tipo não suportado: {extension}")
    
    def _process_text_file(self, path: Path) -> Dict:
        """Processa arquivo de texto"""
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            "content": content,
            "metadata": {
                "source": path.name,
                "type": "text_file"
            },
            "type": "text"
        }
    
    def _process_pdf(self, path: Path) -> Dict:
        """Processa PDF"""
        try:
            import PyPDF2
            with open(path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                content = ""
                for page in reader.pages:
                    content += page.extract_text() + "\n"
            
            return {
                "content": content,
                "metadata": {
                    "source": path.name,
                    "type": "pdf",
                    "pages": len(reader.pages)
                },
                "type": "pdf"
            }
        except ImportError:
            return {
                "content": "",
                "metadata": {"error": "PyPDF2 não instalado"},
                "type": "error"
            }
    
    def _process_docx(self, path: Path) -> Dict:
        """Processa DOCX"""
        try:
            import docx
            doc = docx.Document(path)
            content = "\n".join([p.text for p in doc.paragraphs])
            
            return {
                "content": content,
                "metadata": {
                    "source": path.name,
                    "type": "docx"
                },
                "type": "docx"
            }
        except ImportError:
            return {
                "content": "",
                "metadata": {"error": "python-docx não instalado"},
                "type": "error"
            }