import re
from langchain_core.runnables import RunnableLambda

class DeleteChain:
    def __init__(self):
        # A simple, hardcoded dictionary of toxic words for demonstration.
        # In a real system, this would be much larger and loaded from a file.
        self.toxic_words = [
            "ахмак", "дурак", "хайван", "чучка", "бук", "тинтәк"
        ]
        # Create a regex pattern to match whole words, case-insensitively.
        # The `\b` ensures we match whole words only (e.g., won't match 'ass' in 'class').
        self.pattern = re.compile(
            r'\b(' + '|'.join(self.toxic_words) + r')\b', 
            re.IGNORECASE
        )

    def _detoxify(self, text: str) -> str:
        """
        Removes toxic words from the text and cleans up extra spaces.
        """
        # Replace matched toxic words with an empty string
        detoxified_text = self.pattern.sub("", text)
        # Clean up potential multiple spaces left after deletion
        cleaned_text = re.sub(r'\s+', ' ', detoxified_text).strip()
        return cleaned_text

    def get_chain(self):
        """
        Returns a LangChain runnable for the deletion logic.
        """
        return RunnableLambda(self._detoxify)
