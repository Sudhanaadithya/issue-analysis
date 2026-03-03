You are a senior staff-level Software Engineer and AI Agent Architect.

Your task is to design and implement a production-quality **GitHub Issue Analysis Agent** for a multi-agent Software Engineering system inspired by SWE-bench.

The agent must not be a demo script.
It must be written as a modular, maintainable, scalable project that could realistically run on a real open-source repository (example: Qiskit, Kubernetes, PyTorch).

---

## PROJECT GOAL

The agent automatically reads issues from a GitHub repository and performs intelligent software engineering triage.

The agent must:

1. Fetch issues from GitHub using official APIs
2. Understand issue text semantically
3. Detect whether the issue is:

   * bug
   * feature request
   * documentation
   * refactor
   * question
   * duplicate
   * invalid
4. Estimate severity (low, medium, high, critical)
5. Estimate fix complexity (easy, moderate, hard)
6. Decide priority score
7. Detect missing information
8. Suggest required files/components affected
9. Output a structured JSON report usable by downstream agents

This is NOT simple keyword classification.
The agent must perform reasoning similar to a human maintainer.

---

## TECHNICAL REQUIREMENTS

Use Python.

Architecture must follow clean engineering practices:

* layered architecture
* separation of concerns
* reusable modules
* logging
* configuration files
* environment variables

Use:

GitHub Integration:

* PyGithub or GitHub REST API

LLM reasoning:

* OpenAI / local LLM (interface-based so model can be swapped)

NLP preprocessing:

* embeddings for semantic similarity
* duplicate detection

---

## CORE FEATURES

1. GitHub Connector

* authenticate using token
* fetch open issues
* ignore pull requests
* pagination support
* rate limit handling

2. Issue Understanding
   Extract:

* summary
* description
* stack traces
* error messages
* mentioned files
* code snippets
* labels

3. Intelligent Classification
   The agent must reason about issue content.
   Example:
   crash, exception, traceback → bug
   "add support", "implement", "allow users" → feature
   "docs", "readme", "typo" → documentation

4. Severity Detection
   Critical if:

* runtime crash
* data corruption
* security issue
  High if:
* core functionality broken
  Medium:
* partial functionality
  Low:
* cosmetic/UI

5. Priority Scoring
   Create a formula combining:

* severity
* number of comments
* reactions
* affected module importance

6. Duplicate Detection
   Use embeddings to compare issues and detect similar past issues.

7. Missing Information Detection
   Detect if issue lacks:

* reproduction steps
* environment
* version
* expected behavior

If missing → mark as NEEDS_INFO

---

## OUTPUT FORMAT

For each issue produce:

{
"issue_id": int,
"title": str,
"category": "bug|feature|docs|refactor|question|invalid",
"severity": "low|medium|high|critical",
"priority_score": float,
"complexity": "easy|moderate|hard",
"needs_more_info": bool,
"possible_files": [list of modules likely affected],
"duplicate_of": issue_id or null,
"reasoning": "human readable explanation"
}

---

## PROJECT STRUCTURE

The project must be structured:

/issue_agent
/connectors
/analysis
/classification
/embeddings
/scoring
/utils
main.py
config.yaml
requirements.txt

---

## EXPECTED BEHAVIOR

The agent should be runnable like:

python main.py --repo "Qiskit/qiskit"

And produce triage results for all open issues.

Include:

* README
* setup instructions
* example output
* logging

---

## IMPORTANT

Do NOT write a single monolithic script.
Implement a clean, extensible, real software project.

Think and behave like you are building a tool for maintainers of a large open-source project.
