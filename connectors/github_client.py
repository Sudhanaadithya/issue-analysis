import os
from github import Github
from github.Issue import Issue
from loguru import logger
from typing import List

class GitHubClient:
    def __init__(self, token: str = None):
        """
        Initializes the GitHub client. 
        If no token is provided, it tries to read GITHUB_TOKEN from the environment.
        """
        self.token = token or os.getenv("GITHUB_TOKEN")
        if not self.token or self.token == "your_github_token_here":
            logger.warning("No valid GITHUB_TOKEN environment variable found. API rate limits will be restricted to 60 requests/hr.")
            self.client = Github()
        else:
            self.client = Github(self.token)
        
    def fetch_open_issues(self, repo_name: str, limit: int = 10) -> List[Issue]:
        """
        Fetches up to `limit` open issues from the specified repository.
        Skips Pull Requests since the GitHub API returns them together.
        """
        logger.info(f"Fetching up to {limit} open issues from '{repo_name}'...")
        try:
            repo = self.client.get_repo(repo_name)
            # Fetch issues that are open, sorted by creation date
            issues = repo.get_issues(state="open", sort="created", direction="desc")
            
            result = []
            for issue in issues:
                if issue.pull_request:
                    continue  # Skip PRs, we only want real issues
                
                result.append(issue)
                if len(result) >= limit:
                    break
                    
            logger.info(f"Successfully fetched {len(result)} pure issues.")
            return result
        except Exception as e:
            logger.error(f"Failed to fetch issues from {repo_name}: {str(e)}")
            raise
