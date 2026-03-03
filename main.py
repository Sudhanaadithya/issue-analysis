import argparse
import sys
import json
import os
from loguru import logger
from utils.config import config
from connectors.github_client import GitHubClient
from classification.classifier import LLMClassifier
from scoring.scorer import PriorityScorer

def validate_environment():
    """Ensure environment is somewhat loaded properly."""
    from dotenv import load_dotenv
    load_dotenv()

def main():
    validate_environment()
    
    parser = argparse.ArgumentParser(description="GitHub Issue Analysis Agent")
    parser.add_argument("--repo", type=str, required=True, help="GitHub repository to analyze (e.g., 'Qiskit/qiskit')")
    parser.add_argument("--limit", type=int, default=10, help="Number of issues to analyze")
    parser.add_argument("--output", type=str, default="issues_report.json", help="Output JSON file path")
    
    args = parser.parse_args()
    
    repo_name = args.repo
    logger.info(f"Starting GitHub Issue Analysis Agent for repo: {repo_name}")
    
    # 1. Connect to GitHub and fetch the requested issues
    github_client = GitHubClient()
    issues = github_client.fetch_open_issues(repo_name, limit=args.limit)
    
    # Optional early exit if no issues
    if not issues:
        logger.warning(f"No issues found in {repo_name} to process.")
        sys.exit(0)
    
    # 2. Extract Data
    report = []
    classifier = LLMClassifier()
    scorer = PriorityScorer()
    
    for issue in issues:
        logger.info(f"Analyzing Issue #{issue.number} - {issue.title}")
        
        body_text = issue.body or ""
        short_body = body_text[:500] + " [TRUNCATED]..." if len(body_text) > 500 else body_text
        labels = [label.name for label in issue.labels]
        
        # Ask LLM to reason about the issue
        analysis = classifier.analyze_issue(title=issue.title, description=body_text)
        
        # Score the issue dynamically
        priority_score = scorer.calculate_score(analysis=analysis, comments_count=issue.comments, labels=labels)
        
        issue_data = {
            "issue_id": issue.number,
            "title": issue.title,
            "state": issue.state,
            "url": issue.html_url,
            "created_at": issue.created_at.isoformat(),
            "description": short_body,
            "category": analysis.category,
            "severity": analysis.severity,
            "priority_score": priority_score,
            "complexity": analysis.complexity,
            "needs_more_info": analysis.needs_more_info,
            "possible_files": analysis.possible_files,
            "duplicate_of": None, # (Embedding system to resolve duplicate_of will come next)
            "reasoning": analysis.reasoning
        }
        report.append(issue_data)
        
    # 3. Save JSON Report
    with open(args.output, "w", encoding='utf-8') as f:
        json.dump(report, f, indent=4)
        
    logger.info(f"Process completed successfully. Check '{args.output}' for the fetched results.")

if __name__ == "__main__":
    main()
