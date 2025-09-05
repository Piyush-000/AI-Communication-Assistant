from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

class SimpleRAG:
    def __init__(self, kb_text: str):
        chunks = re.split(r'\n\s*##\s+', kb_text)
        self.sections = [c.strip() for c in chunks if c.strip()]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.sections)

    def retrieve(self, query: str, k: int = 2):
        if not query:
            return []
        q_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self.matrix).ravel()
        idxs = sims.argsort()[::-1][:k]
        return [self.sections[i] for i in idxs if sims[i] > 0.05]