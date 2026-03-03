import os
import json
from loguru import logger
import google.generativeai as genai
from pydantic import BaseModel, Field
from typing import List, Literal, Tuple, Optional
from utils.config import config

class IssueAnalysisResult(BaseModel):
    category: Literal["bug", "feature", "docs", "refactor", "question", "invalid"] = Field(
        ..., description="The category of the issue. Bug (crash/exception), feature (implement/allow), docs, refactor, question, or invalid."
    )
    severity: Literal["low", "medium", "high", "critical"] = Field(
        ..., description="Critical: runtime crash/data corruption/security. High: core broken. Medium: partial functionality. Low: cosmetic/UI."
    )
    complexity: Literal["easy", "moderate", "hard"] = Field(
        ..., description="Estimated complexity of the fix."
    )
    needs_more_info: bool = Field(
        ..., description="True if the issue lacks necessary reproduction steps, environment details, or expected behavior."
    )
    possible_files: List[str] = Field(
        ..., description="List of module names or file paths logically affected (e.g. ['qiskit/circuit/quantumcircuit.py'])."
    )
    reasoning: str = Field(
        ..., description="A brief human-readable explanation of why these estimations and categorizations were chosen."
    )

class RepositorySummary(BaseModel):
    overall_health: str = Field(..., description="High-level description of project health.")
    primary_risks: List[str] = Field(..., description="Top 3 technical risks identified from issues.")
    top_recommendation: str = Field(..., description="Most critical next step for maintainers.")
    sentiment: str = Field(..., description="Overall tone of recent community interactions (Positive/Neutral/Urgent/Frustrated).")

class LLMClassifier:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the LLM Classifier using the Google Gemini client.
        We will check both GEMINI_API_KEY and OPENAI_API_KEY from .env 
        since it was previously configured there.
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
        if not self.api_key or "your_" in self.api_key:
            logger.warning("No valid API_KEY environment variable found. Analysis will fail without an API key.")
        
        genai.configure(api_key=self.api_key)
        
    def analyze_issue(self, title: str, description: str) -> IssueAnalysisResult:
        """
        Uses Gemini to semantically analyze the issue title and description, 
        returning a heavily structured Pydantic object representing its understanding.
        """
        system_instruction = (
            "You are a Senior Staff Software Engineer and AI Agent Architect analyzing GitHub issues."
            "You must evaluate the issue semantically, exactly like a human maintainer."
            "Examine stack traces, requested features, and user intent."
        )
        
        user_prompt = f"Issue Title: {title}\n\nIssue Body:\n{description}"
        
        try:
            logger.debug(f"Sending issue to Gemini array for analysis...")
            model = genai.GenerativeModel(
                'gemini-2.0-flash', # Switching to Gemini model
                system_instruction=system_instruction
            )
            
            response = model.generate_content(
                user_prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=IssueAnalysisResult,
                    temperature=0.1,
                ),
            )
            
            parsed_result = IssueAnalysisResult.model_validate_json(response.text)
            
            return parsed_result
        except Exception as e:
            logger.error(f"Failed to analyze issue using LLM: {str(e)}")
            # Return a graceful fallback payload in case the LLM fails
            fallback_data = {
                "category": "invalid",
                "severity": "low",
                "complexity": "easy",
                "needs_more_info": True,
                "possible_files": [],
                "reasoning": f"Analysis failed due to LLM Error: {str(e)}"
            }
            return IssueAnalysisResult.model_validate(fallback_data)

    def summarize_repo(self, repo_name: str, issue_reports: List[dict]) -> RepositorySummary:
        """
        Synthesizes a high-level report from a batch of analyzed issues.
        """
        issue_context = json.dumps([{
            "title": i["title"],
            "severity": i["severity"],
            "category": i["category"],
            "needs_info": i["needs_more_info"]
        } for i in issue_reports], indent=2)
        
        prompt = f"Maintainer's Dashboard Request: Synthesize a tactical brief for repository '{repo_name}' based on these top analyzed issues:\n\n{issue_context}\n\nProvide clear, actionable insights for the lead maintainer."
        
        try:
            model = genai.GenerativeModel('gemini-2.0-flash')
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json",
                    response_schema=RepositorySummary,
                )
            )
            return RepositorySummary.model_validate_json(response.text)
        except Exception as e:
            logger.error(f"Failed to synthesize repo summary: {str(e)}")
            return RepositorySummary(
                overall_health="Analysis partially failed. System online but summary unavailable.",
                primary_risks=["LLM synthesis timeout or error"],
                top_recommendation="Contact administrator or retry synchronization.",
                sentiment="Neutral"
            )

    def chat_with_repo(self, query: str, repo_context: dict) -> str:
        """
        Provides conversational answers about the repository state.
        """
        prompt = f"User Question: {query}\n\nRepository State:\n{json.dumps(repo_context, indent=2)}\n\nAnswer the user like a helpful AI maintainer agent. Keep it concise (max 3 sentences)."
        
        try:
            model = genai.GenerativeModel('gemini-2.0-flash')
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"I'm sorry, I encountered an error while processing that: {str(e)}"
