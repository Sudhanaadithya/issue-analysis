from typing import List
from classification.classifier import IssueAnalysisResult

class PriorityScorer:
    def __init__(self):
        # Base multipliers
        self.severity_weights = {
            "critical": 10.0,
            "high": 7.0,
            "medium": 4.0,
            "low": 1.0,
            "pending_analysis": 0.0
        }

    def calculate_score(self, analysis: IssueAnalysisResult, comments_count: int, labels: List[str]) -> float:
        """
        Creates a formulaic priority score combining AI severity estimation and GitHub social signals.
        """
        base_score = self.severity_weights.get(analysis.severity, 0.0)
        
        # Social momentum multiplier (0.5 points per comment to indicate active struggle)
        social_score = comments_count * 0.5
        
        # If it's labeled already as a blocker or urgent by human members, bump up 
        label_bump = 0.0
        label_names = [L.lower() for L in labels]
        if any("urgent" in L for L in label_names) or any("blocker" in L for L in label_names):
            label_bump = 5.0

        # Total Calculation
        total_score = base_score + social_score + label_bump
        
        # Capping the max priority at 100 for normalization
        return min(round(total_score, 2), 100.0)
