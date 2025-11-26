#!/bin/bash
echo "Downloading models..."
python -m spacy download en_core_web_sm
ollama pull llama3.2
echo "✓ Models downloaded"
