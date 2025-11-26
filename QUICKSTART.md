# Quick Start Guide

## 1. Complete the Setup

You need to copy these files from the artifacts:

### From Artifact 1 (main.py):
Copy the entire content to: `src/main.py`

### From Artifact 6 (install.sh):
Copy the entire content to: `install.sh`
Then run: `chmod +x install.sh`

### From Artifact 8 (demo.py):
Copy the entire content to: `examples/demo.py`

## 2. Install

```bash
bash install.sh
```

## 3. Test

```bash
source venv/bin/activate
python examples/demo.py
```

## 4. Use

```python
from src.main import KGRAGSystem

system = KGRAGSystem()
system.add_documents(["your_file.pdf"])
result = system.query("Your question?")
print(result['response'])
```

## Need Help?

Check docs/troubleshooting.md or README.md
