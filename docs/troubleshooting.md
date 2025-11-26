# Troubleshooting

## Common Issues

### Ollama Connection Error
```bash
ollama serve
```

### Module Not Found
```bash
pip install -r requirements.txt
```

### Out of Memory
Reduce batch size in config:
```python
CHUNK_SIZE = 300
BATCH_SIZE = 16
```

### Model Not Found
```bash
ollama pull llama3.2
python -m spacy download en_core_web_sm
```
