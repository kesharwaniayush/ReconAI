from typing import List, Optional, Tuple, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Financial category keywords for semantic enrichment
FINANCE_SYNONYMS = {
    "cloud": "cloud aws azure hosting server infrastructure saas ec2 compute compute storage compute",
    "hosting": "server datacenter aws azure web hosting domain dns cloud",
    "subscription": "license software saas monthly recurring renewal seat",
    "travel": "flight hotel airline airfare trip booking accommodation travel mmt uber taxi",
    "food": "meals lunch catering dinner snacks pantry refreshment swiggy zomato food",
    "hardware": "laptop computer monitor keyboard mouse dell hp apple hardware device",
    "consulting": "advisory consulting legal audit professional services advisory retainer fees",
    "marketing": "advertising ads campaign google ads promotion marketing pr branding",
    "logistics": "courier shipping freight delivery transport logistics dispatch",
    "telecom": "mobile internet broadband telecom phone airtel jio line",
}

def enrich_text_semantics(text: str) -> str:
    if not text:
        return ""
    words = text.lower().split()
    expanded = list(words)
    for w in words:
        if w in FINANCE_SYNONYMS:
            expanded.append(FINANCE_SYNONYMS[w])
    return " ".join(expanded)

def compute_semantic_similarity_matrix(corpus_a: List[str], corpus_b: List[str]) -> np.ndarray:
    if not corpus_a or not corpus_b:
        return np.zeros((len(corpus_a), len(corpus_b)))
        
    enriched_a = [enrich_text_semantics(t) for t in corpus_a]
    enriched_b = [enrich_text_semantics(t) for t in corpus_b]
    
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), token_pattern=r'(?u)\b\w+\b')
    all_texts = enriched_a + enriched_b
    try:
        tfidf_matrix = vectorizer.fit_transform(all_texts)
        matrix_a = tfidf_matrix[:len(enriched_a)]
        matrix_b = tfidf_matrix[len(enriched_a):]
        similarity = cosine_similarity(matrix_a, matrix_b)
        return similarity * 100.0
    except Exception:
        return np.zeros((len(corpus_a), len(corpus_b)))

def compute_pair_semantic_similarity(text1: str, text2: str) -> float:
    if not text1 or not text2:
        return 0.0
    mat = compute_semantic_similarity_matrix([text1], [text2])
    if mat.size > 0:
        return round(float(mat[0][0]), 2)
    return 0.0
