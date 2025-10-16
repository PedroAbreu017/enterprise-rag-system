# 🤖 Enterprise RAG System

Sistema completo de RAG (Retrieval-Augmented Generation) com autenticação JWT, multi-tenancy e analytics em tempo real.

![Dashboard](screenshots/dashboard.png)

## ⚡ Live Demo

🔗 **Em breve:** Deploy no Railway

📧 **Contato:** pedroabreu6497@gmail.com

---

## ✨ Features

- 🔐 **Autenticação JWT** - Sistema completo de login/register com Argon2
- 🏢 **Multi-tenancy** - Isolamento total de dados por empresa (PostgreSQL)
- 🤖 **5 Templates Especializados**
  - 🛒 **E-commerce** - Políticas de troca, pagamento, entrega
  - 🏥 **Healthcare** - Agendamento, procedimentos, planos
  - 💼 **SaaS** - Planos, integração, suporte técnico
  - 👥 **HR** - Recrutamento, benefícios, políticas
  - 💰 **Finance** - Investimentos, empréstimos, seguros
- 📊 **Analytics Dashboard** - Métricas em tempo real com 3 gráficos interativos
- 🐳 **Dockerizado** - Deploy completo com um comando
- 📚 **46 Documentos** de conhecimento base pré-carregados
- 🎨 **UI Moderna** - Interface profissional dark mode + responsiva

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** (Python 3.11) - Framework web moderno e rápido
- **PostgreSQL 16** - Banco de dados multi-tenant
- **SQLAlchemy** - ORM Python
- **JWT + Argon2** - Autenticação segura

### AI/ML
- **Ollama** - LLM local (llama3.2:3b)
- **Langchain** - Framework RAG
- **ChromaDB** - Vector database para embeddings
- **nomic-embed-text** - Modelo de embeddings

### Frontend
- **Vanilla JavaScript** - Sem frameworks pesados
- **Custom CSS** - Design system próprio (Tailwind-inspired)
- **SVG Charts** - Gráficos customizados

### DevOps
- **Docker** - Containerização
- **Docker Compose** - Orquestração multi-container
- **Makefile** - Automação de comandos

---

## 🚀 Quick Start

### Pré-requisitos

- Docker & Docker Compose instalados
- 8GB RAM mínimo
- 10GB espaço em disco

### Instalação
```bash
# 1. Clone o repositório
git clone https://github.com/pedromarsch/enterprise-rag-system.git
cd enterprise-rag-system

# 2. Gere uma SECRET_KEY
openssl rand -hex 32

# 3. Configure variáveis de ambiente
cp .env.example .env
# Edite .env e adicione a SECRET_KEY gerada

# 4. Inicie o sistema (primeira vez demora ~5 min)
docker-compose up -d

# 5. Acompanhe os logs
docker-compose logs -f

# Aguarde ver:
# ✅ Ollama is ready!
# ✅ Models downloaded successfully!
# ✅ Database initialized!
```

### Acesso

- 🔐 **Login:** http://localhost:8000/login.html
- 🌐 **Dashboard:** http://localhost:8000/dashboard/
- 📚 **API Docs:** http://localhost:8000/docs
- 💚 **Health Check:** http://localhost:8000/admin/health

### Primeiro Uso

1. Acesse http://localhost:8000/login.html
2. Clique em **"Sign up"**
3. Preencha seus dados (senha mínimo 8 caracteres)
4. Será redirecionado para o dashboard
5. Selecione um template e comece a conversar! 🤖

---

## 📊 Screenshots

### Login Page
![Login](screenshots/login.png)
*Sistema de autenticação JWT com validação*

### Dashboard
![Dashboard](screenshots/dashboard.png)
*Chat com RAG e 5 templates especializados*

### Analytics
![Analytics](screenshots/analytics.png)
*Dashboard com métricas em tempo real*

---

## 🏗️ Arquitetura
```
enterprise-rag-system/
├── src/
│   ├── api/
│   │   ├── main.py              # FastAPI application
│   │   └── routes/              # API endpoints
│   │       ├── chat.py          # Chat & RAG
│   │       ├── documents.py     # Upload & management
│   │       └── admin.py         # Health & stats
│   ├── auth/                    # JWT Authentication
│   │   ├── schemas.py           # Pydantic models
│   │   ├── utils.py             # Password hashing, JWT
│   │   ├── dependencies.py      # Auth middleware
│   │   └── router.py            # Auth endpoints
│   ├── database/                # PostgreSQL
│   │   ├── models.py            # SQLAlchemy models
│   │   └── session.py           # DB connection
│   └── services/                # Business logic
│       ├── rag_engine.py        # RAG implementation
│       ├── conversation_manager.py
│       └── document_processor.py
├── frontend/                    # UI (HTML/JS/CSS)
│   ├── login.html               # Login/Register page
│   ├── index.html               # Main dashboard
│   └── app.js                   # Frontend logic
├── templates/                   # Knowledge base (46 docs)
│   ├── ecommerce/               # 10 documents
│   ├── healthcare/              # 10 documents
│   ├── saas/                    # 8 documents
│   ├── hr/                      # 9 documents
│   └── financeiro/              # 9 documents
├── docker-compose.yml           # Multi-container setup
├── Dockerfile                   # API container
└── requirements.txt             # Python dependencies
```

---

## 🔧 Comandos Úteis
```bash
# Ver logs em tempo real
docker-compose logs -f api

# Ver status dos containers
docker-compose ps

# Reiniciar serviços
docker-compose restart

# Parar tudo
docker-compose down

# Limpar tudo (cuidado: apaga banco!)
docker-compose down -v

# Acessar shell da API
docker-compose exec api bash

# Acessar PostgreSQL
docker-compose exec postgres psql -U postgres -d rag_system

# Ver tabelas do banco
docker-compose exec postgres psql -U postgres -d rag_system -c "\dt"
```

---

## 📚 Documentação da API

Após iniciar o sistema, acesse:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Endpoints Principais
```bash
# Autenticação
POST   /auth/register        # Criar conta
POST   /auth/login           # Login
GET    /auth/me              # Usuário atual

# Chat
POST   /chat/message         # Enviar mensagem
GET    /chat/history/{id}    # Histórico
DELETE /chat/session/{id}    # Limpar sessão

# Documentos
POST   /documents/upload     # Upload arquivo
GET    /documents/collections # Listar coleções
DELETE /documents/{id}       # Deletar documento

# Admin
GET    /admin/health         # Status do sistema
GET    /admin/stats          # Estatísticas
```

---

## 🎯 Como Funciona o RAG

1. **Indexação** - 46 documentos são carregados no ChromaDB
2. **Embedding** - Textos convertidos em vetores (nomic-embed-text)
3. **Query** - Usuário faz pergunta
4. **Retrieval** - Sistema busca documentos relevantes (similarity search)
5. **Augmentation** - Contexto + pergunta enviados ao LLM
6. **Generation** - Ollama (llama3.2) gera resposta contextualizada

---

## 📈 Roadmap

### ✅ Implementado (v1.0)
- [x] Autenticação JWT
- [x] Multi-tenancy
- [x] 5 Templates especializados
- [x] Analytics dashboard
- [x] Docker setup completo

### 🔄 Em desenvolvimento (v1.1)
- [ ] Testes automatizados (pytest)
- [ ] CI/CD com GitHub Actions
- [ ] Deploy na nuvem (Railway)

### 🎯 Futuro (v2.0)
- [ ] Rate limiting
- [ ] Admin panel
- [ ] Mais templates (Banking, Legal, Education)
- [ ] Integração WhatsApp/Telegram
- [ ] Suporte a múltiplos LLMs
- [ ] Export de conversas (PDF/JSON)
- [ ] Theme switcher (light/dark)

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Se você quiser melhorar este projeto:

1. Fork o repositório
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFeature`)
3. Commit suas mudanças (`git commit -m 'Add: Nova feature incrível'`)
4. Push para a branch (`git push origin feature/NovaFeature`)
5. Abra um Pull Request

### Guidelines

- Escreva testes para novas features
- Mantenha o código limpo e documentado
- Siga as convenções de código Python (PEP 8)
- Atualize o README se necessário

---

## 🐛 Troubleshooting

### Porta 5432 já em uso
```bash
# Mude a porta no docker-compose.yml:
ports:
  - "5433:5432"  # Use 5433 no host

# Atualize .env:
DATABASE_URL=postgresql://postgres:rag_password_2025@postgres:5432/rag_system
```

### Modelos do Ollama não baixam
```bash
# Aguarde ~3-5 minutos na primeira execução
docker-compose logs -f ollama-init

# Se falhar, tente manualmente:
docker-compose exec ollama ollama pull llama3.2:3b
docker-compose exec ollama ollama pull nomic-embed-text
```

### Erro "relation users does not exist"
```bash
# Recrie as tabelas:
docker-compose exec api python -c "from src.database.session import init_db; init_db()"
```

### API não inicia
```bash
# Ver logs detalhados:
docker-compose logs api | tail -50

# Rebuild limpo:
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

---

## 📝 License

MIT License

Copyright (c) 2025 Pedro Abreu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## 👤 Autor

**Pedro Abreu**

- 🐙 GitHub: [@pedromarsch](https://github.com/pedromarsch)
- 💼 LinkedIn: [Pedro Marsch](https://linkedin.com/in/pedromarsch)
- 📧 Email: pedroabreu6497@gmail.com
- 🌐 Portfolio: [Em breve]

---

## 🙏 Agradecimentos

- [Ollama](https://ollama.ai/) - LLM local incrível
- [Langchain](https://python.langchain.com/) - Framework RAG completo
- [FastAPI](https://fastapi.tiangolo.com/) - Framework Python moderno
- [ChromaDB](https://www.trychroma.com/) - Vector database open-source

---

<div align="center">

### ⭐ Se este projeto te ajudou, deixe uma estrela!

**Feito com ❤️ e muito ☕ por Pedro Abreu**

</div>
