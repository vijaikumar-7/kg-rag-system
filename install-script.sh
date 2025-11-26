#!/bin/bash

# ============================================================================
# KG-RAG System - Complete Installation Script
# Save as: kg-rag-system/install.sh
# Run: bash install.sh
# ============================================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_step() { echo -e "${BLUE}[$1]${NC} $2"; }
print_success() { echo -e "${GREEN}✓${NC} $1"; }
print_error() { echo -e "${RED}✗${NC} $1"; }
print_warning() { echo -e "${YELLOW}⚠${NC} $1"; }

echo ""
echo "============================================================"
echo "  KG-RAG SYSTEM - COMPLETE INSTALLATION"
echo "============================================================"
echo ""

# Check Python
print_step "1/10" "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 not found!"
    echo "Install Python 3.9+ from python.org"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
print_success "Python $PYTHON_VERSION found"

# Create virtual environment
print_step "2/10" "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment exists"
fi

# Activate
source venv/bin/activate || {
    print_error "Failed to activate venv"
    exit 1
}
print_success "Virtual environment activated"

# Upgrade pip
print_step "3/10" "Upgrading pip..."
pip install --upgrade pip --quiet
print_success "Pip upgraded"

# Create requirements.txt
print_step "4/10" "Creating requirements.txt..."
cat > requirements.txt << 'EOF'
langchain==0.1.0
langchain-community==0.0.13
ollama==0.1.6
chromadb==0.4.22
sentence-transformers==2.2.2
spacy==3.7.2
transformers==4.36.2
torch==2.1.2
networkx==3.2.1
pypdf==3.17.4
python-docx==1.1.0
numpy==1.24.3
pandas==2.0.3
tqdm==4.66.1
fastapi==0.109.0
uvicorn==0.27.0
pydantic==2.5.3
pytest==7.4.3
pytest-cov==4.1.0
EOF
print_success "requirements.txt created"

# Install packages
print_step "5/10" "Installing Python packages (5-10 min)..."
pip install -r requirements.txt --quiet
print_success "Packages installed"

# Download spaCy model
print_step "6/10" "Downloading spaCy model..."
python -m spacy download en_core_web_sm --quiet
print_success "spaCy model downloaded"

# Check Ollama
print_step "7/10" "Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    print_warning "Ollama not found. Installing..."
    if [[ "$OSTYPE" == "linux-gnu"* ]] || [[ "$OSTYPE" == "darwin"* ]]; then
        curl -fsSL https://ollama.com/install.sh | sh
        print_success "Ollama installed"
    else
        print_error "Unsupported OS"
        echo "Install Ollama from: https://ollama.com/download"
        exit 1
    fi
else
    print_success "Ollama found"
fi

# Start Ollama
print_step "8/10" "Starting Ollama service..."
mkdir -p logs
if pgrep -x "ollama" > /dev/null; then
    print_warning "Ollama already running"
else
    nohup ollama serve > logs/ollama.log 2>&1 &
    sleep 3
    if pgrep -x "ollama" > /dev/null; then
        print_success "Ollama started"
    else
        print_warning "Start manually: ollama serve"
    fi
fi

# Download LlaMA
print_step "9/10" "Downloading LlaMA model (10-20 min, ~4GB)..."
if ollama list 2>/dev/null | grep -q "llama3.2"; then
    print_success "LlaMA model exists"
else
    echo "  Downloading llama3.2..."
    ollama pull llama3.2
    print_success "LlaMA downloaded"
fi

# Create structure
print_step "10/10" "Setting up project..."
mkdir -p data/{documents,processed,graphs,papers,legal,medical,enterprise}
mkdir -p models/{embeddings,llm}
mkdir -p logs src examples tests docs
touch src/__init__.py tests/__init__.py

# Sample document
cat > data/documents/sample.txt << 'EOF'
Artificial Intelligence (AI) simulates human intelligence in machines.
Machine Learning (ML) is a subset of AI enabling data-driven learning.
Deep Learning uses neural networks with multiple layers.
Natural Language Processing (NLP) applies AI to understand language.
The Transformer architecture revolutionized NLP in 2017.
BERT and GPT are transformer-based models for text processing.
Retrieval-Augmented Generation (RAG) combines retrieval with generation.
Knowledge graphs store structured entity relationships.
EOF

# README
cat > README.md << 'EOF'
# Knowledge Graph-Enhanced RAG System

## Quick Start
```bash
source venv/bin/activate
python examples/demo.py
```

## Usage
```python
from src.main import KGRAGSystem

system = KGRAGSystem()
system.add_documents(['data/documents/file.pdf'])
result = system.query('Your question?')
print(result['response'])
```

## Features
- Advanced entity extraction with spaCy
- Knowledge graph construction with NetworkX
- Hybrid vector + graph retrieval
- Local LLM with Ollama LlaMA
- Multi-hop reasoning
- Graph visualization

## Requirements
- Python 3.9+
- 16GB RAM (32GB recommended)
- Ollama with llama3.2

## Project Structure
- src/main.py - Core system
- examples/demo.py - Demo with 5 use cases
- data/documents/ - Your documents
- data/papers/ - Academic papers
- data/legal/ - Legal documents
- data/medical/ - Medical documents
- data/enterprise/ - Enterprise docs

## Troubleshooting
**Ollama not running:** `ollama serve`
**Missing deps:** `pip install -r requirements.txt`
**Model not found:** `ollama pull llama3.2`
**spaCy model:** `python -m spacy download en_core_web_sm`
EOF

# .gitignore
cat > .gitignore << 'EOF'
__pycache__/
*.py[cod]
venv/
*.log
data/processed/*
data/graphs/*
chroma/
models/*
.DS_Store
.coverage
htmlcov/
.pytest_cache/
*.pyc
EOF

# Verification
print_step "Verify" "Running checks..."
python3 << 'EOFPYTHON'
checks = []
try:
    import spacy
    checks.append(("spaCy", True))
except:
    checks.append(("spaCy", False))
try:
    import chromadb
    checks.append(("ChromaDB", True))
except:
    checks.append(("ChromaDB", False))
try:
    import langchain
    checks.append(("LangChain", True))
except:
    checks.append(("LangChain", False))
try:
    from sentence_transformers import SentenceTransformer
    checks.append(("SentenceTransformers", True))
except:
    checks.append(("SentenceTransformers", False))
try:
    import networkx
    checks.append(("NetworkX", True))
except:
    checks.append(("NetworkX", False))
all_ok = all(ok for _, ok in checks)
for name, ok in checks:
    print(f"  {'✓' if ok else '✗'} {name}")
import sys
sys.exit(0 if all_ok else 1)
EOFPYTHON

if [ $? -eq 0 ]; then
    print_success "All dependencies verified"
else
    print_error "Some dependencies missing"
    exit 1
fi

# Complete
echo ""
echo "============================================================"
echo "  ✓ INSTALLATION COMPLETE!"
echo "============================================================"
echo ""
echo "📁 Project Structure:"
echo "  src/main.py          - Main KG-RAG system"
echo "  examples/demo.py     - Advanced examples (5 use cases)"
echo "  data/documents/      - Your documents"
echo "  data/papers/         - Academic papers"
echo "  data/legal/          - Legal documents"
echo "  data/medical/        - Medical documents"
echo "  data/enterprise/     - Enterprise docs"
echo "  requirements.txt     - Dependencies"
echo ""
echo "🚀 Quick Start:"
echo "  source venv/bin/activate"
echo "  python examples/demo.py"
echo ""
echo "💡 Commands:"
echo "  Check Ollama:    ollama list"
echo "  View logs:       tail -f logs/ollama.log"
echo "  Stop Ollama:     pkill ollama"
echo "  Restart:         ollama serve"
echo ""
echo "📚 Documentation: README.md"
echo ""
echo "============================================================"
echo ""