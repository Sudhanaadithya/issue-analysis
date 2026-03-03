from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import List, Optional
from pydantic import BaseModel
import os
from github import Github
from loguru import logger
from connectors.github_client import GitHubClient
from classification.classifier import LLMClassifier
from scoring.scorer import PriorityScorer
from analysis.parser import IssueAnalyzer
from embeddings.duplicate_detector import DuplicateDetector
from datetime import datetime
import json

# In-memory storage for recently analyzed issues (duplicate detection)
ANALYSIS_CACHE = []
LAST_ANALYSIS = {"repo": None, "data": [], "summary": None}

class IssueReport(BaseModel):
    issue_id: int
    title: str
    state: str
    url: str
    created_at: str
    description: str
    category: str
    severity: str
    priority_score: float
    complexity: str
    needs_more_info: bool
    possible_files: List[str]
    duplicate_of: Optional[int] = None
    reasoning: str

class ChatRequest(BaseModel):
    query: str
    repo: str

app = FastAPI(title="GitHub Issue Analysis API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/repo-info")
async def get_repo_info(repo: str):
    logger.info(f"API Request: Metadata for {repo}")
    try:
        github_client = GitHubClient()
        gh_repo = github_client.client.get_repo(repo)
        
        return {
            "name": gh_repo.full_name,
            "description": gh_repo.description or "No description provided.",
            "stars": gh_repo.stargazers_count,
            "forks": gh_repo.forks_count,
            "language": gh_repo.language or "Unknown",
            "open_issues": gh_repo.open_issues_count,
            "created_at": gh_repo.created_at.isoformat(),
            "url": gh_repo.html_url
        }
    except Exception as e:
        logger.error(f"Metadata Error: {str(e)}")
        if "404" in str(e):
             raise HTTPException(status_code=404, detail="Repository not found. Please use 'owner/repo' format.")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analyze")
async def analyze_repo(repo: str, limit: int = Query(5, ge=1, le=20)):
    logger.info(f"API Request: Analyzing {repo} with limit {limit}")
    try:
        github_client = GitHubClient()
        try:
            issues = github_client.fetch_open_issues(repo, limit=limit)
        except Exception as e:
            if "404" in str(e):
                raise HTTPException(status_code=404, detail="Repository not found. Please check the name.")
            raise
        
        if not issues:
            return {"message": "No issues found", "data": []}
            
        classifier = LLMClassifier()
        scorer = PriorityScorer()
        parser = IssueAnalyzer()
        detector = DuplicateDetector()
        
        report = []
        
        for issue in issues:
            body_text = issue.body or ""
            labels = [label.name for label in issue.labels]
            
            # 1. Structural Analysis (Stacktraces, etc.)
            structure = parser.analyze_content(issue.title, body_text)
            
            # 2. Duplicate Detection
            dup_result = detector.calculate_similarities(f"{issue.title} {body_text[:300]}", ANALYSIS_CACHE)
            
            # 3. LLM Semantic Analysis
            analysis = classifier.analyze_issue(title=issue.title, description=body_text)
            
            # 4. Scoring
            priority_score = scorer.calculate_score(analysis=analysis, comments_count=issue.comments, labels=labels)
            
            issue_data = {
                "issue_id": issue.number,
                "title": issue.title,
                "state": issue.state,
                "url": issue.html_url,
                "created_at": issue.created_at.isoformat(),
                "description": (body_text[:500] + "...") if len(body_text) > 500 else body_text,
                "category": analysis.category,
                "severity": analysis.severity,
                "priority_score": priority_score,
                "complexity": analysis.complexity,
                "needs_more_info": analysis.needs_more_info,
                "possible_files": analysis.possible_files,
                "duplicate_of": dup_result["duplicate_of"],
                "reasoning": analysis.reasoning
            }
            report.append(issue_data)
            
            # Add to cache for future duplicate detection
            ANALYSIS_CACHE.append(issue_data)
            if len(ANALYSIS_CACHE) > 50: ANALYSIS_CACHE.pop(0)
            
        # 5. Synthesize Repo Summary
        summary = classifier.summarize_repo(repo, report)
        
        # Update global state for Chat context
        global LAST_ANALYSIS
        summary_dict = summary.model_dump() if hasattr(summary, 'model_dump') else summary
        LAST_ANALYSIS = {
            "repo": repo,
            "data": report,
            "summary": summary_dict
        }
        
        return {
            "repo": repo, 
            "data": report,
            "summary": summary_dict
        }
    except Exception as e:
        logger.error(f"API Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    logger.info(f"Chat Request for {request.repo}: {request.query}")
    
    if not LAST_ANALYSIS["repo"] or LAST_ANALYSIS["repo"] != request.repo:
        raise HTTPException(status_code=400, detail="Please sync the repository first before chatting.")
        
    try:
        classifier = LLMClassifier()
        response = classifier.chat_with_repo(request.query, LAST_ANALYSIS)
        return {"response": response}
    except Exception as e:
        logger.error(f"Chat Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Serve Frontend
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
