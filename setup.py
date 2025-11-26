from setuptools import setup, find_packages

setup(
    name="kg-rag-system",
    version="1.0.0",
    description="Knowledge Graph-Enhanced RAG System",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Your Name",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "langchain>=0.1.0",
        "ollama>=0.1.6",
        "chromadb>=0.4.22",
        "sentence-transformers>=2.2.2",
        "spacy>=3.7.2",
        "networkx>=3.2.1",
        "fastapi>=0.109.0",
    ],
    extras_require={
        "dev": ["pytest>=7.4.3", "pytest-cov>=4.1.0"],
    },
)
