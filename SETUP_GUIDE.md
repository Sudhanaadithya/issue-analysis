# 🛠️ Step-by-Step Setup Guide

Welcome to the **IssueIntel AI** setup guide! This document will help you get the GitHub Issue Analysis Agent and its Web Dashboard running on your local machine.

---

## 📋 Prerequisites

Before you begin, ensure you have:
1.  **Python 3.10 or higher** installed (`python3 --version`).
2.  **Pip** (Python package manager).
3.  **Active Internet Connection** (to fetch issues and talk to Gemini AI).

---

## 🚀 Step 1: Environment Setup

1.  **Clone / Open the project** in your terminal.
2.  **Create a Virtual Environment**:
    ```bash
    python3 -m venv venv
    ```
3.  **Activate the Environment**:
    *   **Mac / Linux**: `source venv/bin/activate`
    *   **Windows**: `venv\Scripts\activate`

---

## 📦 Step 2: Install Dependencies

Install all the necessary libraries (FastAPI, PyGithub, Sentence-Transformers, etc.):
```bash
pip install -r requirements.txt
```

---

## 🔑 Step 3: Configure API Keys

The agent needs two keys to function properly:
1.  **GITHUB_TOKEN**: To read issues from public or private repositories.
    *   Get one at: [GitHub Settings > Tokens](https://github.com/settings/tokens) (Classic, select `repo` scope).
2.  **GEMINI_API_KEY**: To perform AI reasoning.
    *   Get one at: [Google AI Studio](https://aistudio.google.com/app/apikey).

**Create a `.env` file** in the root directory and add them:
```text
GITHUB_TOKEN=your_token_here
GEMINI_API_KEY=your_gemini_key_here
```

---

## 🖥️ Step 4: Run the Web Dashboard (Recommended)

The easiest way to use the agent is via the **Modern Web UI**:

1.  **Start the API Server**:
    ```bash
    python3 -m uvicorn api:app --reload
    ```
2.  **Open your browser** and go to:
    [http://localhost:8000](http://localhost:8000)
3.  **Analyze**: Paste any GitHub repo (e.g., `facebook/react`) and hit Analyze!

---

## ⚙️ Step 5: Advanced Usage (CLI)

If you prefer using the command line for bulk analysis:
```bash
python3 main.py --repo "python/cpython" --limit 10 --output "report.json"
```

---

## 🧩 Key Functions of the Agent

This agent isn't just a basic script; it performs complex triage:

*   **Semantic Categorization**: Detects if an issue is a Bug, Feature, Refactor, or Documentation using LLM reasoning.
*   **Duplicate Detection**: Uses **Sentence-Transformers** (Semantic Embeddings) to find similar past issues and flag potential duplicates.
*   **Structural Parsing**: Automatically extracts **Stack Traces** and **Code Snippets** to help developers find the root cause.
*   **Intelligent Scoring**: Calculates a **Priority Score** based on severity, comments, and AI analysis.
*   **Missing Info Detection**: Flags issues as `NEEDS_MORE_INFO` if they lack reproduction steps or expected behavior.

---

## 📂 Project Structure

*   `/api.py`: FastAPI server for the Web Dashboard.
*   `/frontend/`: Beautiful Glassmorphism UI (HTML/CSS/JS).
*   `/analysis/`: Logic for parsing stacktraces and snippets.
*   `/classification/`: Core LLM reasoning engine (Gemini).
*   `/embeddings/`: Semantic similarity engine for duplicate detection.
*   `/connectors/`: GitHub API interface.
*   `/scoring/`: Priority and Severity formula logic.

---

## 🆘 Troubleshooting

*   **API Rate Limits**: If you are using a free Gemini key, avoid high `--limit` values (keep it under 5-10 per request).
*   **ModuleNotFoundError**: Ensure you have activated the `venv` (`source venv/bin/activate`).
*   **GitHub 401 Error**: Check if your `GITHUB_TOKEN` is correct and has not expired.

---
*Happy Coding!* 🚀
