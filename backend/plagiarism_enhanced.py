# backend/plagiarism_enhanced.py - Enhanced Plagiarism Detection System

import re
import math
from collections import Counter
from typing import List, Dict, Tuple, Set
import hashlib

class EnhancedPlagiarismDetector:
    """
    Enhanced plagiarism detector with multiple algorithms and file support
    """
    
    def __init__(self, threshold=0.30):  # Lowered threshold for better detection
        """
        Initialize detector with sensitivity threshold
        threshold: 0.0 to 1.0 (lower = more sensitive)
        """
        self.threshold = threshold
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these',
            'those', 'it', 'its', 'they', 'them', 'their'
        }
    
    def preprocess_text(self, text: str) -> List[str]:
        """Clean and tokenize text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        
        # Tokenize
        tokens = text.split()
        
        # Remove stop words and short tokens
        tokens = [t for t in tokens if t not in self.stop_words and len(t) > 2]
        
        return tokens
    
    def generate_shingles(self, tokens: List[str], k=3) -> Set[str]:
        """Generate k-shingles (overlapping sequences of k tokens)"""
        shingles = set()
        for i in range(len(tokens) - k + 1):
            shingle = ' '.join(tokens[i:i+k])
            shingles.add(shingle)
        return shingles
    
    def jaccard_similarity(self, set1: Set, set2: Set) -> float:
        """Calculate Jaccard similarity between two sets"""
        if not set1 or not set2:
            return 0.0
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        return intersection / union if union > 0 else 0.0
    
    def cosine_similarity(self, text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts"""
        tokens1 = self.preprocess_text(text1)
        tokens2 = self.preprocess_text(text2)
        
        # Create frequency vectors
        counter1 = Counter(tokens1)
        counter2 = Counter(tokens2)
        
        # Get all unique terms
        terms = set(counter1.keys()) | set(counter2.keys())
        
        # Calculate dot product and magnitudes
        dot_product = sum(counter1.get(term, 0) * counter2.get(term, 0) for term in terms)
        magnitude1 = math.sqrt(sum(count ** 2 for count in counter1.values()))
        magnitude2 = math.sqrt(sum(count ** 2 for count in counter2.values()))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def fingerprint_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity using fingerprinting (hash-based)"""
        tokens1 = self.preprocess_text(text1)
        tokens2 = self.preprocess_text(text2)
        
        # Generate fingerprints (hashes of 5-token windows)
        def get_fingerprints(tokens, window=5):
            fingerprints = set()
            for i in range(len(tokens) - window + 1):
                window_text = ' '.join(tokens[i:i+window])
                hash_val = hashlib.md5(window_text.encode()).hexdigest()
                fingerprints.add(hash_val)
            return fingerprints
        
        fp1 = get_fingerprints(tokens1)
        fp2 = get_fingerprints(tokens2)
        
        if not fp1 or not fp2:
            return 0.0
        
        matches = len(fp1 & fp2)
        total = max(len(fp1), len(fp2))
        
        return matches / total if total > 0 else 0.0
    
    def longest_common_subsequence(self, text1: str, text2: str) -> float:
        """Calculate LCS-based similarity"""
        tokens1 = self.preprocess_text(text1)
        tokens2 = self.preprocess_text(text2)
        
        if not tokens1 or not tokens2:
            return 0.0
        
        m, n = len(tokens1), len(tokens2)
        
        # Create DP table
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        # Fill DP table
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if tokens1[i-1] == tokens2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        lcs_length = dp[m][n]
        max_length = max(m, n)
        
        return lcs_length / max_length if max_length > 0 else 0.0
    
    def calculate_similarity(self, text1: str, text2: str) -> Dict[str, float]:
        """
        Calculate similarity using multiple algorithms and return combined score
        """
        # Preprocess
        tokens1 = self.preprocess_text(text1)
        tokens2 = self.preprocess_text(text2)
        
        # Generate shingles
        shingles1 = self.generate_shingles(tokens1, k=3)
        shingles2 = self.generate_shingles(tokens2, k=3)
        
        # Calculate different similarities
        jaccard = self.jaccard_similarity(shingles1, shingles2)
        cosine = self.cosine_similarity(text1, text2)
        fingerprint = self.fingerprint_similarity(text1, text2)
        lcs = self.longest_common_subsequence(text1, text2)
        
        # Weighted average (fingerprint and shingles are most reliable)
        final_score = (
            jaccard * 0.35 +
            cosine * 0.25 +
            fingerprint * 0.30 +
            lcs * 0.10
        )
        
        return {
            'jaccard': jaccard,
            'cosine': cosine,
            'fingerprint': fingerprint,
            'lcs': lcs,
            'final_score': final_score
        }
    
    def compare_documents(self, doc1: Dict, doc2: Dict) -> Dict:
        """
        Compare two documents and return detailed similarity report
        """
        text1 = doc1['content']
        text2 = doc2['content']
        
        similarities = self.calculate_similarity(text1, text2)
        final_score = similarities['final_score']
        
        # Determine severity
        if final_score >= 0.85:
            severity = 'CRITICAL'
            color = '#FF0000'
        elif final_score >= 0.70:
            severity = 'HIGH'
            color = '#FF6600'
        elif final_score >= 0.50:
            severity = 'MODERATE'
            color = '#FFAA00'
        elif final_score >= 0.30:
            severity = 'LOW'
            color = '#FFDD00'
        else:
            severity = 'MINIMAL'
            color = '#00CC00'
        
        return {
            'doc1_id': doc1['id'],
            'doc2_id': doc2['id'],
            'doc1_name': doc1['name'],
            'doc2_name': doc2['name'],
            'similarity': final_score,
            'similarity_percent': round(final_score * 100, 2),
            'severity': severity,
            'color': color,
            'details': similarities,
            'is_plagiarism': final_score >= self.threshold
        }
    
    def analyze_multiple_documents(self, documents: List[Dict]) -> List[Dict]:
        """
        Analyze multiple documents and find all pairs with suspicious similarity
        
        documents: List of dicts with 'id', 'name', and 'content' keys
        """
        results = []
        n = len(documents)
        
        # Compare all pairs
        for i in range(n):
            for j in range(i + 1, n):
                comparison = self.compare_documents(documents[i], documents[j])
                
                # Only include if above threshold
                if comparison['is_plagiarism']:
                    results.append(comparison)
        
        # Sort by similarity (highest first)
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return results
    
    def find_clusters(self, results: List[Dict]) -> List[List[str]]:
        """
        Find clusters of documents that are similar to each other
        Uses graph-based clustering
        """
        if not results:
            return []
        
        # Build adjacency list
        graph = {}
        
        for result in results:
            if result['is_plagiarism']:
                doc1 = result['doc1_id']
                doc2 = result['doc2_id']
                
                if doc1 not in graph:
                    graph[doc1] = set()
                if doc2 not in graph:
                    graph[doc2] = set()
                
                graph[doc1].add(doc2)
                graph[doc2].add(doc1)
        
        # Find connected components (clusters)
        visited = set()
        clusters = []
        
        def dfs(node, cluster):
            visited.add(node)
            cluster.append(node)
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    dfs(neighbor, cluster)
        
        for node in graph:
            if node not in visited:
                cluster = []
                dfs(node, cluster)
                if len(cluster) > 1:
                    clusters.append(sorted(cluster))
        
        return clusters
    
    def generate_report(self, documents: List[Dict]) -> Dict:
        """
        Generate comprehensive plagiarism report
        """
        results = self.analyze_multiple_documents(documents)
        clusters = self.find_clusters(results)
        
        # Statistics
        total_comparisons = len(documents) * (len(documents) - 1) // 2
        plagiarism_cases = len(results)
        
        critical_cases = len([r for r in results if r['severity'] == 'CRITICAL'])
        high_cases = len([r for r in results if r['severity'] == 'HIGH'])
        moderate_cases = len([r for r in results if r['severity'] == 'MODERATE'])
        low_cases = len([r for r in results if r['severity'] == 'LOW'])
        
        return {
            'total_documents': len(documents),
            'total_comparisons': total_comparisons,
            'plagiarism_cases': plagiarism_cases,
            'cases_by_severity': {
                'critical': critical_cases,
                'high': high_cases,
                'moderate': moderate_cases,
                'low': low_cases
            },
            'results': results,
            'clusters': clusters,
            'documents': documents
        }