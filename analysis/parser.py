import re

class IssueAnalyzer:
    """
    Parses issue text for structured metadata like stack traces or code snippets.
    """
    def __init__(self):
        # Basic regex for Python tracebacks (could be expanded for other languages)
        self.traceback_pattern = re.compile(r'Traceback \(most recent call last\):.*', re.DOTALL)
        self.code_block_pattern = re.compile(r'```(?:[a-zA-Z]*\n)?([\s\S]*?)```')

    def extract_stacktrace(self, text: str) -> str:
        match = self.traceback_pattern.search(text)
        return match.group(0) if match else ""

    def extract_code_snippets(self, text: str) -> list[str]:
        return self.code_block_pattern.findall(text)

    def analyze_content(self, title: str, body: str) -> dict:
        """
        Extracts key parts of the issue text before passing to the LLM.
        """
        traceback = self.extract_stacktrace(body)
        snippets = self.extract_code_snippets(body)
        
        # Slicing for safety and lint-friendliness
        tb_str = traceback[:1000] if traceback else ""
        limited_snippets = snippets[:3] if snippets else []
        
        return {
            "has_traceback": bool(traceback),
            "traceback": tb_str,
            "num_code_snippets": len(snippets),
            "snippets": limited_snippets
        }
