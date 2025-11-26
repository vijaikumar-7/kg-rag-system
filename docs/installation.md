# Installation Guide

## Prerequisites

- Python 3.9 or higher
- 16GB RAM minimum (32GB recommended)
- 20GB free disk space

## Quick Install

```bash
bash install.sh
```

## Manual Install

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download models
python -m spacy download en_core_web_sm

# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2
```

## Verify Installation

```bash
python examples/demo.py
```
