# 🔧 Comandos Úteis

Referência rápida de comandos para desenvolvimento.

---

## 📦 Poetry

### Setup Inicial

```bash
# Instalar Poetry (se necessário)
curl -sSL https://install.python-poetry.org | python3 -

# Instalar dependências
poetry install

# Ativar ambiente virtual
poetry shell
```

### Gerenciamento de Dependências

```bash
# Adicionar dependência
poetry add nome-do-pacote

# Adicionar dependência de desenvolvimento
poetry add --group dev nome-do-pacote

# Atualizar dependências
poetry update

# Atualizar pacote específico
poetry update nome-do-pacote

# Remover dependência
poetry remove nome-do-pacote

# Listar dependências instaladas
poetry show

# Ver árvore de dependências
poetry show --tree

# Exportar requirements.txt
poetry export -f requirements.txt --output requirements.txt --without-hashes
```

---

## 🚀 Executar Aplicação

```bash
# Método 1: Direto
poetry run python src/main.py

# Método 2: Via uvicorn
poetry run uvicorn src.main:app --reload

# Método 3: Com configurações específicas
poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# Método 4: Dentro do shell Poetry
poetry shell
python src/main.py
```

---

## 🧪 Testes

```bash
# Executar todos os testes
poetry run pytest

# Com output verboso
poetry run pytest -v

# Com coverage
poetry run pytest --cov=src

# Coverage com relatório HTML
poetry run pytest --cov=src --cov-report=html

# Testar arquivo específico
poetry run pytest tests/test_api.py

# Testar função específica
poetry run pytest tests/test_tools.py::test_calculator_tool

# Executar apenas testes marcados
poetry run pytest -m "not slow"

# Ver prints durante testes
poetry run pytest -s

# Parar no primeiro erro
poetry run pytest -x

# Re-executar apenas testes que falharam
poetry run pytest --lf
```

---

## 🎨 Code Quality

### Formatação

```bash
# Formatar código com Black
poetry run black .

# Verificar sem modificar
poetry run black --check .

# Formatar arquivo específico
poetry run black src/main.py
```

### Linting

```bash
# Verificar com Ruff
poetry run ruff check .

# Com autofix
poetry run ruff check --fix .

# Ignorar cache
poetry run ruff check --no-cache .

# Arquivo específico
poetry run ruff check src/api/routes.py
```

### Type Checking

```bash
# Verificar tipos com mypy
poetry run mypy src

# Mais estrito
poetry run mypy src --strict

# Arquivo específico
poetry run mypy src/main.py
```

### Tudo de uma vez

```bash
# Formatar, lint e testar
poetry run black . && poetry run ruff check --fix . && poetry run pytest
```

---

## 🛠️ Scripts Utilitários

```bash
# Testar chat via CLI
poetry run python scripts/test_chat.py "Sua mensagem aqui"

# Exemplos:
poetry run python scripts/test_chat.py "Olá!"
poetry run python scripts/test_chat.py "Quanto é 5 + 3?"
poetry run python scripts/test_chat.py "O que é Python?"

# Ingerir documentos
poetry run python scripts/ingest_documents.py /caminho/para/documentos

# Exemplos de uso programático
poetry run python examples/basic_usage.py
poetry run python examples/api_client.py
```

---

## 🔍 Debugging

```bash
# Executar com debug de Python
poetry run python -m pdb src/main.py

# Com ipdb (mais amigável)
poetry run ipdb src/main.py

# Debug remoto com debugpy
poetry run python -m debugpy --listen 5678 src/main.py
```

---

## 📊 Análise de Código

```bash
# Contar linhas de código
find src -name "*.py" | xargs wc -l

# Complexidade ciclomática com radon
poetry add --group dev radon
poetry run radon cc src -a

# Maintainability index
poetry run radon mi src

# Análise de segurança com bandit
poetry add --group dev bandit
poetry run bandit -r src
```

---

## 🐳 Docker

```bash
# Build da imagem
docker build -t langgraph-backend .

# Executar container
docker run -p 8000:8000 --env-file .env langgraph-backend

# Com docker-compose
docker-compose up

# Em background
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar
docker-compose down

# Rebuild
docker-compose up --build
```

---

## 🌐 API Testing

### cURL

```bash
# Health check
curl http://localhost:8000/api/health

# Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Olá!"}'

# Upload documento
curl -X POST http://localhost:8000/api/documents/upload \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Conteúdo do documento",
    "metadata": {"source": "test.txt"}
  }'

# Stats
curl http://localhost:8000/api/documents/stats

# Tools
curl http://localhost:8000/api/tools
```

### HTTPie (mais amigável)

```bash
# Instalar
pip install httpie

# Usar
http GET http://localhost:8000/api/health
http POST http://localhost:8000/api/chat message="Olá!"
```

---

## 📝 Git

```bash
# Ver status
git status

# Adicionar alterações
git add .

# Commit
git commit -m "feat: adiciona nova funcionalidade"

# Push
git push origin main

# Ver branches
git branch

# Criar e trocar de branch
git checkout -b feature/nova-feature

# Ver log bonito
git log --oneline --graph --all
```

---

## 🗄️ Banco de Dados

```bash
# Acessar SQLite
sqlite3 data/database.db

# Queries úteis
sqlite3 data/database.db "SELECT * FROM sqlite_master WHERE type='table';"
sqlite3 data/database.db ".tables"
sqlite3 data/database.db ".schema nome_tabela"
```

---

## 🧹 Limpeza

```bash
# Limpar cache Python
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# Limpar pytest cache
rm -rf .pytest_cache

# Limpar coverage
rm -rf htmlcov .coverage

# Limpar mypy cache
rm -rf .mypy_cache

# Limpar vector store (CUIDADO!)
rm -rf data/vectorstore

# Limpar tudo
find . -type d -name __pycache__ -exec rm -rf {} + && \
rm -rf .pytest_cache htmlcov .coverage .mypy_cache
```

---

## 📈 Performance

```bash
# Profiling com cProfile
poetry run python -m cProfile -s cumulative src/main.py

# Com py-spy (sampling profiler)
poetry add --group dev py-spy
poetry run py-spy record -o profile.svg -- python src/main.py

# Memory profiling
poetry add --group dev memory-profiler
poetry run python -m memory_profiler src/main.py
```

---

## 🔐 Segurança

```bash
# Verificar vulnerabilidades
poetry audit

# Safety check
poetry add --group dev safety
poetry run safety check

# Scan de secrets
poetry add --group dev detect-secrets
poetry run detect-secrets scan
```

---

## 📚 Documentação

```bash
# Gerar documentação com Sphinx
poetry add --group dev sphinx sphinx-rtd-theme
poetry run sphinx-quickstart docs
poetry run sphinx-build -b html docs docs/_build

# Servir docs localmente
cd docs/_build && python -m http.server 8080
```

---

## ⚡ Atalhos Úteis

### Criar alias no .bashrc ou .zshrc

```bash
# Adicionar ao ~/.bashrc ou ~/.zshrc
alias pr="poetry run"
alias ptest="poetry run pytest"
alias pformat="poetry run black . && poetry run ruff check --fix ."
alias prun="poetry run python src/main.py"

# Recarregar
source ~/.bashrc  # ou source ~/.zshrc
```

### Uso com aliases

```bash
pr pytest
ptest -v
pformat
prun
```

---

## 🎯 Workflow Recomendado

```bash
# 1. Desenvolvimento
poetry shell
python src/main.py

# 2. Fazer alterações...

# 3. Formatar e verificar
black .
ruff check --fix .
mypy src

# 4. Testar
pytest

# 5. Commit
git add .
git commit -m "tipo: descrição"
git push

# 6. Deploy (se aplicável)
docker-compose up --build -d
```

---

**💡 Dica:** Salve este arquivo e use como referência rápida!

