from sentence_transformers import SentenceTransformer, util
import torch
import numpy as np
from loguru import logger

class DuplicateDetector:
    """
    Uses semantic embeddings to detect duplicate or highly similar issues.
    """
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        # Small, fast model
        try:
            self.model = SentenceTransformer(model_name)
            logger.info(f"Loaded embedding model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to load sentence-transformer model: {str(e)}")
            self.model = None

    def calculate_similarities(self, current_issue_text: str, past_issues: list[dict]) -> dict:
        """
        Compares the current issue text with a list of past issues' titles and summaries.
        Returns the ID of the most similar duplicate if a threshold is met.
        """
        if not self.model or not past_issues:
            return {"duplicate_of": None, "confidence": 0.0}

        # Encode current issue
        current_embedding = self.model.encode(current_issue_text, convert_to_tensor=True)

        # Prepare candidates for comparison (titles + short descriptions)
        candidate_texts = [f"{issue['title']} {issue['description'][:200]}" for issue in past_issues]
        candidate_embeddings = self.model.encode(candidate_texts, convert_to_tensor=True)

        # Compute cosine similarity
        cosine_scores = util.cos_sim(current_embedding, candidate_embeddings)
        
        # Get the highest score
        max_idx = torch.argmax(cosine_scores).item()
        confidence = cosine_scores[0][max_idx].item()

        # Threshold for duplication (usually > 0.85 for "very likely duplicate")
        if confidence > 0.85:
            return {
                "duplicate_of": past_issues[max_idx]["issue_id"],
                "confidence": confidence
            }
        
        return {"duplicate_of": None, "confidence": confidence}
