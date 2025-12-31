# plagiarism.py - Plagiarism Detection System

import math
from collections import Counter
from typing import List, Dict

class PlagiarismDetector:
    """Plagiarism detection using text similarity"""
    
    def __init__(self):
        self.stop_words = {'the', 'a', 'an', 'in', 'on', 'at', 'is', 'are', 'was', 'were', 'to', 'of', 'for'}
    
    def preprocess(self, text: str) -> List[str]:
        """Preprocess text"""
        text = text.lower()
        text = ''.join(c if c.isalnum() or c.isspace() else ' ' for c in text)
        tokens = text.split()
        tokens = [t for t in tokens if t not in self.stop_words and len(t) > 2]
        return tokens
    
    def generate_ngrams(self, tokens: List[str], n: int = 3) -> List[tuple]:
        """Generate n-grams"""
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngrams.append(tuple(tokens[i:i+n]))
        return ngrams
    
    def jaccard_similarity(self, set1: set, set2: set) -> float:
        """Calculate Jaccard similarity"""
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        return intersection / union if union > 0 else 0.0
    
    def cosine_similarity(self, vec1: dict, vec2: dict) -> float:
        """Calculate cosine similarity"""
        dot_product = sum(vec1.get(term, 0) * vec2.get(term, 0) for term in set(vec1) | set(vec2))
        mag1 = math.sqrt(sum(val**2 for val in vec1.values()))
        mag2 = math.sqrt(sum(val**2 for val in vec2.values()))
        return dot_product / (mag1 * mag2) if mag1 and mag2 else 0.0
    
    def compute_tfidf(self, documents: List[List[str]]) -> List[dict]:
        """Compute TF-IDF vectors"""
        tf = [Counter(doc) for doc in documents]
        df = Counter()
        
        for doc in documents:
            for term in set(doc):
                df[term] += 1
        
        idf = {term: math.log(len(documents) / count) for term, count in df.items()}
        
        tfidf_vectors = []
        for doc_tf in tf:
            vector = {term: freq * idf[term] for term, freq in doc_tf.items()}
            tfidf_vectors.append(vector)
        
        return tfidf_vectors
    
    def compare_documents(self, doc1: str, doc2: str) -> float:
        """Compare two documents"""
        tokens1 = self.preprocess(doc1)
        tokens2 = self.preprocess(doc2)
        
        if not tokens1 or not tokens2:
            return 0.0
        
        # N-gram similarity
        ngrams1 = set(self.generate_ngrams(tokens1))
        ngrams2 = set(self.generate_ngrams(tokens2))
        jaccard = self.jaccard_similarity(ngrams1, ngrams2)
        
        # TF-IDF similarity
        tfidf_vectors = self.compute_tfidf([tokens1, tokens2])
        cosine = self.cosine_similarity(tfidf_vectors[0], tfidf_vectors[1])
        
        # Combined score
        return (jaccard * 0.4 + cosine * 0.6)
    
    def analyze_submissions(self, submissions: List[dict], threshold: float = 0.7) -> List[dict]:
        """Analyze multiple submissions for plagiarism"""
        results = []
        n = len(submissions)
        
        for i in range(n):
            for j in range(i + 1, n):
                similarity = self.compare_documents(
                    submissions[i]['content'],
                    submissions[j]['content']
                )
                
                if similarity >= threshold:
                    results.append({
                        'student1_id': submissions[i]['student_id'],
                        'student2_id': submissions[j]['student_id'],
                        'similarity': similarity,
                        'status': 'high' if similarity > 0.85 else 'medium'
                    })
        
        return sorted(results, key=lambda x: x['similarity'], reverse=True)