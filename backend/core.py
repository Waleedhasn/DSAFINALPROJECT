# backend/core.py

import hashlib
import math
import time
from typing import List, Dict, Tuple, Optional, Set
from collections import Counter, deque
import random


# ==================== AVL Tree Implementation ====================
class AVLNode:
    def __init__(self, key, data):
        self.key = key
        self.data = data
        self.left = None
        self.right = None
        self.height = 1
        self.children = []


class AVLTree:
    def __init__(self):
        self.root = None
    
    def _get_height(self, node):
        return node.height if node else 0
    
    def _get_balance(self, node):
        return self._get_height(node.left) - self._get_height(node.right) if node else 0
    
    def _rotate_right(self, z):
        y = z.left
        T3 = y.right
        y.right = z
        z.left = T3
        z.height = 1 + max(self._get_height(z.left), self._get_height(z.right))
        y.height = 1 + max(self._get_height(y.left), self._get_height(y.right))
        return y
    
    def _rotate_left(self, z):
        y = z.right
        T2 = y.left
        y.left = z
        z.right = T2
        z.height = 1 + max(self._get_height(z.left), self._get_height(z.right))
        y.height = 1 + max(self._get_height(y.left), self._get_height(y.right))
        return y
    
    def insert(self, key, data):
        self.root = self._insert_recursive(self.root, key, data)
    
    def _insert_recursive(self, node, key, data):
        if not node:
            return AVLNode(key, data)
        
        if key < node.key:
            node.left = self._insert_recursive(node.left, key, data)
        elif key > node.key:
            node.right = self._insert_recursive(node.right, key, data)
        else:
            node.data = data
            return node
        
        node.height = 1 + max(self._get_height(node.left), self._get_height(node.right))
        balance = self._get_balance(node)
        
        # Left-Left
        if balance > 1 and key < node.left.key:
            return self._rotate_right(node)
        # Right-Right
        if balance < -1 and key > node.right.key:
            return self._rotate_left(node)
        # Left-Right
        if balance > 1 and key > node.left.key:
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        # Right-Left
        if balance < -1 and key < node.right.key:
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        
        return node
    
    def search(self, key):
        return self._search_recursive(self.root, key)
    
    def _search_recursive(self, node, key):
        if not node or node.key == key:
            return node.data if node else None
        if key < node.key:
            return self._search_recursive(node.left, key)
        return self._search_recursive(node.right, key)
    
    def get_all(self):
        result = []
        self._inorder(self.root, result)
        return result
    
    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append((node.key, node.data))
            self._inorder(node.right, result)


# ==================== Hash Table Implementation ====================
class HashTableChaining:
    def __init__(self, size=1000):
        self.size = size
        self.table = [[] for _ in range(size)]
        self.count = 0
    
    def _hash(self, key):
        hash_value = 0
        prime = 31
        for char in str(key):
            hash_value = (hash_value * prime + ord(char)) % self.size
        return hash_value
    
    def insert(self, key, value):
        index = self._hash(key)
        for i, (k, v) in enumerate(self.table[index]):
            if k == key:
                self.table[index][i] = (key, value)
                return
        self.table[index].append((key, value))
        self.count += 1
    
    def search(self, key):
        index = self._hash(key)
        for k, v in self.table[index]:
            if k == key:
                return v
        return None
    
    def delete(self, key):
        index = self._hash(key)
        for i, (k, v) in enumerate(self.table[index]):
            if k == key:
                self.table[index].pop(i)
                self.count -= 1
                return True
        return False
    
    def get_all(self):
        result = []
        for bucket in self.table:
            result.extend(bucket)
        return result


# ==================== Priority Queue Implementation ====================
class PriorityQueue:
    def __init__(self):
        self.heap = []
        self.entry_finder = {}
        self.counter = 0
    
    def push(self, item, priority):
        if item in self.entry_finder:
            self.remove(item)
        entry = [priority, self.counter, item]
        self.entry_finder[item] = entry
        self._heappush(entry)
        self.counter += 1
    
    def pop(self):
        while self.heap:
            priority, count, item = self._heappop()
            if item is not None:
                del self.entry_finder[item]
                return item, priority
        raise KeyError('pop from empty priority queue')
    
    def remove(self, item):
        entry = self.entry_finder.pop(item)
        entry[-1] = None
    
    def _heappush(self, item):
        self.heap.append(item)
        self._siftup(len(self.heap) - 1)
    
    def _heappop(self):
        lastelt = self.heap.pop()
        if self.heap:
            returnitem = self.heap[0]
            self.heap[0] = lastelt
            self._siftdown(0)
            return returnitem
        return lastelt
    
    def _siftup(self, pos):
        heap = self.heap
        newitem = heap[pos]
        while pos > 0:
            parentpos = (pos - 1) >> 1
            parent = heap[parentpos]
            if newitem < parent:
                heap[pos] = parent
                pos = parentpos
                continue
            break
        heap[pos] = newitem
    
    def _siftdown(self, pos):
        heap = self.heap
        endpos = len(heap)
        startpos = pos
        newitem = heap[pos]
        childpos = 2 * pos + 1
        while childpos < endpos:
            rightpos = childpos + 1
            if rightpos < endpos and not heap[childpos] < heap[rightpos]:
                childpos = rightpos
            heap[pos] = heap[childpos]
            pos = childpos
            childpos = 2 * pos + 1
        heap[pos] = newitem
        self._siftup(pos)
    
    def is_empty(self):
        return len(self.heap) == 0


# ==================== Graph Implementation ====================
class Graph:
    def __init__(self, directed=False):
        self.graph = {}
        self.directed = directed
    
    def add_vertex(self, vertex):
        if vertex not in self.graph:
            self.graph[vertex] = []
    
    def add_edge(self, u, v, weight=1):
        self.add_vertex(u)
        self.add_vertex(v)
        self.graph[u].append((v, weight))
        if not self.directed:
            self.graph[v].append((u, weight))
    
    def get_neighbors(self, vertex):
        return self.graph.get(vertex, [])
    
    def get_vertices(self):
        return list(self.graph.keys())
    
    def dfs_clusters(self):
        visited = set()
        clusters = []
        
        def dfs(vertex, cluster):
            visited.add(vertex)
            cluster.append(vertex)
            for neighbor, weight in self.get_neighbors(vertex):
                if neighbor not in visited:
                    dfs(neighbor, cluster)
        
        for vertex in self.get_vertices():
            if vertex not in visited:
                cluster = []
                dfs(vertex, cluster)
                if len(cluster) > 1:
                    clusters.append(cluster)
        
        return clusters
    
    def bfs_shortest_path(self, source, target):
        if source == target:
            return [source]
        
        queue = deque([(source, [source])])
        visited = {source}
        
        while queue:
            vertex, path = queue.popleft()
            for neighbor, weight in self.get_neighbors(vertex):
                if neighbor == target:
                    return path + [neighbor]
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None


# ==================== Sorting Algorithms ====================
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    
    return merge(left, right)


def merge(left, right):
    result = []
    i = j = 0
    
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quick_sort(left) + middle + quick_sort(right)


# ==================== Plagiarism Detection ====================
class TextPreprocessor:
    def __init__(self):
        self.stop_words = {'the', 'a', 'an', 'in', 'on', 'at', 'is', 'are', 'was', 'were'}
    
    def preprocess(self, text):
        text = text.lower()
        text = ''.join(c if c.isalnum() or c.isspace() else ' ' for c in text)
        tokens = text.split()
        tokens = [t for t in tokens if t not in self.stop_words]
        return tokens
    
    def generate_ngrams(self, tokens, n=3):
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngram = tuple(tokens[i:i+n])
            ngrams.append(ngram)
        return ngrams


class RabinKarp:
    def __init__(self, base=256, modulus=10**9+7):
        self.base = base
        self.modulus = modulus
    
    def compute_hash(self, text):
        hash_val = 0
        for i, char in enumerate(text):
            hash_val = (hash_val + ord(char) * pow(self.base, i, self.modulus)) % self.modulus
        return hash_val
    
    def rolling_hash(self, text, pattern_len):
        if len(text) < pattern_len:
            return []
        
        hashes = []
        current_hash = self.compute_hash(text[:pattern_len])
        hashes.append(current_hash)
        
        base_power = pow(self.base, pattern_len - 1, self.modulus)
        
        for i in range(pattern_len, len(text)):
            current_hash = (current_hash - ord(text[i - pattern_len]) * base_power) % self.modulus
            current_hash = (current_hash * self.base + ord(text[i])) % self.modulus
            hashes.append(current_hash)
        
        return hashes


class PlagiarismDetector:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.rabin_karp = RabinKarp()
    
    def jaccard_similarity(self, set1, set2):
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        return intersection / union if union > 0 else 0.0
    
    def cosine_similarity(self, vec1, vec2):
        dot_product = sum(vec1.get(term, 0) * vec2.get(term, 0) for term in set(vec1) | set(vec2))
        mag1 = math.sqrt(sum(val**2 for val in vec1.values()))
        mag2 = math.sqrt(sum(val**2 for val in vec2.values()))
        return dot_product / (mag1 * mag2) if mag1 and mag2 else 0.0
    
    def compute_tfidf(self, documents):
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
    
    def compare_documents(self, doc1, doc2):
        tokens1 = self.preprocessor.preprocess(doc1)
        tokens2 = self.preprocessor.preprocess(doc2)
        
        ngrams1 = set(self.preprocessor.generate_ngrams(tokens1))
        ngrams2 = set(self.preprocessor.generate_ngrams(tokens2))
        
        jaccard = self.jaccard_similarity(ngrams1, ngrams2)
        
        tfidf_vectors = self.compute_tfidf([tokens1, tokens2])
        cosine = self.cosine_similarity(tfidf_vectors[0], tfidf_vectors[1])
        
        final_score = (jaccard * 0.4 + cosine * 0.6)
        
        return final_score
    
    def analyze_batch(self, submissions):
        n = len(submissions)
        similarity_matrix = [[0.0] * n for _ in range(n)]
        results = []
        
        for i in range(n):
            for j in range(i + 1, n):
                similarity = self.compare_documents(
                    submissions[i]['content'],
                    submissions[j]['content']
                )
                similarity_matrix[i][j] = similarity
                similarity_matrix[j][i] = similarity
                
                if similarity > 0.7:
                    results.append({
                        'student1': submissions[i]['student_id'],
                        'student2': submissions[j]['student_id'],
                        'similarity': similarity
                    })
        
        return results, similarity_matrix
    
    def build_plagiarism_graph(self, submissions, threshold=0.7):
        results, matrix = self.analyze_batch(submissions)
        graph = Graph(directed=False)
        
        for result in results:
            if result['similarity'] >= threshold:
                graph.add_edge(
                    result['student1'],
                    result['student2'],
                    weight=result['similarity']
                )
        
        clusters = graph.dfs_clusters()
        
        return {
            'results': results,
            'clusters': clusters,
            'graph': graph
        }


# ==================== Domain Models ====================
class Student:
    def __init__(self, student_id, name, email, department):
        self.student_id = student_id
        self.name = name
        self.email = email
        self.department = department
        self.submissions = []
    
    def to_dict(self):
        return {
            'student_id': self.student_id,
            'name': self.name,
            'email': self.email,
            'department': self.department
        }


class Course:
    def __init__(self, course_id, course_name, department, instructor):
        self.course_id = course_id
        self.course_name = course_name
        self.department = department
        self.instructor = instructor
        self.assignments = []
    
    def to_dict(self):
        return {
            'course_id': self.course_id,
            'course_name': self.course_name,
            'department': self.department,
            'instructor': self.instructor
        }


class Assignment:
    def __init__(self, assignment_id, course_id, title, description, due_date, max_score):
        self.assignment_id = assignment_id
        self.course_id = course_id
        self.title = title
        self.description = description
        self.due_date = due_date
        self.max_score = max_score
        self.submissions = []
    
    def to_dict(self):
        return {
            'assignment_id': self.assignment_id,
            'course_id': self.course_id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date,
            'max_score': self.max_score
        }


class Submission:
    def __init__(self, submission_id, assignment_id, student_id, content, submission_time):
        self.submission_id = submission_id
        self.assignment_id = assignment_id
        self.student_id = student_id
        self.content = content
        self.submission_time = submission_time
        self.grade = None
        self.feedback = ""
    
    def to_dict(self):
        return {
            'submission_id': self.submission_id,
            'assignment_id': self.assignment_id,
            'student_id': self.student_id,
            'content': self.content,
            'submission_time': self.submission_time,
            'grade': self.grade,
            'feedback': self.feedback
        }


# ==================== Assignment Portal Backend ====================
class AssignmentPortal:
    def __init__(self):
        self.students_tree = AVLTree()
        self.students_hash = HashTableChaining()
        self.courses_tree = AVLTree()
        self.assignments_hash = HashTableChaining()
        self.submissions_hash = HashTableChaining()
        self.grading_queue = PriorityQueue()
        self.plagiarism_detector = PlagiarismDetector()
    
    # Student Management
    def add_student(self, student: Student):
        self.students_tree.insert(student.student_id, student)
        self.students_hash.insert(student.student_id, student)
    
    def get_student(self, student_id):
        return self.students_hash.search(student_id)
    
    def get_all_students(self):
        return [data for key, data in self.students_tree.get_all()]
    
    # Course Management
    def add_course(self, course: Course):
        self.courses_tree.insert(course.course_id, course)
    
    def get_course(self, course_id):
        return self.courses_tree.search(course_id)
    
    def get_all_courses(self):
        return [data for key, data in self.courses_tree.get_all()]
    
    # Assignment Management
    def add_assignment(self, assignment: Assignment):
        self.assignments_hash.insert(assignment.assignment_id, assignment)
        course = self.get_course(assignment.course_id)
        if course:
            course.assignments.append(assignment)
    
    def get_assignment(self, assignment_id):
        return self.assignments_hash.search(assignment_id)
    
    def get_all_assignments(self):
        return [data for key, data in self.assignments_hash.get_all()]
    
    # Submission Management
    def submit_assignment(self, submission: Submission):
        self.submissions_hash.insert(submission.submission_id, submission)
        assignment = self.get_assignment(submission.assignment_id)
        if assignment:
            assignment.submissions.append(submission)
        
        priority = self.calculate_priority(submission)
        self.grading_queue.push(submission.submission_id, priority)
    
    def get_submission(self, submission_id):
        return self.submissions_hash.search(submission_id)
    
    def get_submissions_by_assignment(self, assignment_id):
        return [data for key, data in self.submissions_hash.get_all() 
                if data.assignment_id == assignment_id]
    
    def calculate_priority(self, submission):
        return int(time.time()) - int(submission.submission_time)
    
    # Plagiarism Detection
    def check_plagiarism(self, assignment_id):
        submissions = self.get_submissions_by_assignment(assignment_id)
        
        if len(submissions) < 2:
            return {'results': [], 'clusters': []}
        
        submission_data = [{
            'student_id': sub.student_id,
            'content': sub.content
        } for sub in submissions]
        
        return self.plagiarism_detector.build_plagiarism_graph(submission_data)
    
    # Grading
    def grade_submission(self, submission_id, grade, feedback=""):
        submission = self.get_submission(submission_id)
        if submission:
            submission.grade = grade
            submission.feedback = feedback
            return True
        return False
    
    def auto_grade_simple(self, submission_id, keywords):
        submission = self.get_submission(submission_id)
        if not submission:
            return None
        
        content = submission.content.lower()
        matches = sum(1 for keyword in keywords if keyword.lower() in content)
        
        assignment = self.get_assignment(submission.assignment_id)
        max_score = assignment.max_score if assignment else 100
        
        grade = min((matches / len(keywords)) * max_score, max_score)
        
        self.grade_submission(submission_id, grade, f"Auto-graded: {matches}/{len(keywords)} keywords found")
        
        return grade