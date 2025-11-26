#!/bin/bash
echo "Running tests..."
pytest tests/ -v --cov=src
echo "✓ Tests complete"
