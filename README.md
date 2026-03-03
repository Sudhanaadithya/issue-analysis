# GitHub Issue Analysis Agent

A production-ready AI agent for parsing, understanding, tracking, and prioritizing GitHub issues.
Inspired by SWE-bench.

## Architecture

This project strictly follows a layered architecture using Python:
- `connectors`: GitHub API communication.
- `analysis`: NLP parsing (stacktraces, labels, etc).
- `classification`: LLM classification logic (Bug, Feature, etc.).
- `embeddings`: Semantic deduplication functionality.
- `scoring`: Formulaic severity & priority calculators.
- `utils`: Configuration and bootstrapping.

## Getting Started

> **🆕 Are you a beginner or need more detailed setup instructions?**
> Please check out our [Step-by-Step Setup Guide](SETUP_GUIDE.md) for a very detailed walkthrough.

**Quick Start:**
1. Set up a virtual env and install dependencies from `requirements.txt`
2. Populate `.env` with API keys (`GITHUB_TOKEN`, `OPENAI_API_KEY`, etc.)
3. Run the agent natively:

```bash
python main.py --repo "Qiskit/qiskit" --limit 10
```
