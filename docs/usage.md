# Usage Guide

## Basic Usage

```python
from src.main import KGRAGSystem

# Initialize
system = KGRAGSystem()

# Add documents
system.add_documents(["data/documents/your_file.pdf"])

# Query
result = system.query("Your question?")
print(result['response'])
```

## Advanced Usage

See `examples/advanced_examples.py` for more examples.

## API Server

```bash
python examples/api_server.py
# Visit http://localhost:8000/docs
```
