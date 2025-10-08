import math
import pickle
from pathlib import Path
from collections import Counter, defaultdict
from .tokenizer import tokenize

BM25_K1 = 1.5
BM25_B = 0.75
DEFAULT_SEARCH_LIMIT = 5

class InvertedIndex():
    def __init__(self):
        self.index = defaultdict(set)
        self.docmap: dict[str, str] = dict()
        self.term_frequencies = defaultdict(Counter)
        self.doc_lengths = {}

    def __add_document(self, doc_id: int, text: str) -> None:
        tokens = tokenize(text)
        for token in set(tokens):
            self.index[token].add(doc_id)
        self.term_frequencies[doc_id].update(tokens)
        self.doc_lengths[doc_id] = len(tokens)

    def __get_avg_doc_length(self) -> float:
        if len(self.doc_lengths) < 1:
            return 0.0
        return sum([length for length in self.doc_lengths.values()]) / len(self.doc_lengths)

    def get_documents(self, term: str) -> list[int]:
        token = tokenize(term)[0]
        docs = self.index.get(token, set())
        docs.sort()
        return docs

    def get_tf(self, doc_id: str, term: str) -> int:
        token = tokenize(term)[0]
        return self.term_frequencies[doc_id][token]

    def get_idf(self, term: str) -> float:
        token = tokenize(term)[0]
        doc_count = len(self.docmap)
        term_doc_count = len(set(self.index[token]))
        return math.log((doc_count + 1) / (term_doc_count + 1))

    def get_tf_idf(self, doc_id: int, term: str) -> float:
        idf = index.get_idf(term)
        tf = index.get_tf(doc_id, term)
        return idf * tf

    def get_bm25_tf(self, doc_id: int, term: str, k1: float = BM25_K1, b: float = BM25_B) -> float:
        length_norm = 1 - b + b * (self.doc_lengths[doc_id] / self.__get_avg_doc_length())
        raw_tf = self.get_tf(doc_id, term)
        bm25_tf = (raw_tf * (k1 + 1) / (raw_tf + k1 * length_norm))
        return bm25_tf

    def get_bm25_idf(self, term: str) -> float:
        tokens = tokenize(term)
        if len(tokens) != 1:
            raise ValueError("Term must result in one token")
        token = tokens[0]
        numerator = (len(self.docmap) - len(self.index[token]) + .5)
        denominator = (len(self.index[token]) + .5)
        return math.log((numerator / denominator) + 1)

    def bm25(self, doc_id: int, term: str) -> float:
        return self.get_bm25_tf(doc_id, term) * self.get_bm25_idf(term)

    def bm25_search(self, query: str, limit: int = DEFAULT_SEARCH_LIMIT) -> list[dict]:
        query_tokens = tokenize(query)

        scores = {}
        for doc_id in self.docmap:
            score = 0.0
            for token in query_tokens:
                score += self.bm25(doc_id, token)
            scores[doc_id] = score

        sorted_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        results = []
        for doc_id, score in sorted_docs[:limit]:
            doc = self.docmap[doc_id]
            formatted_result = {
                "id": doc['id'],
                "title": doc['title'],
                "document": doc['description'],
                "score": round(score, 3)
            }

            results.append(formatted_result)

        return results

    def build(self, docs) -> None:
        for doc in docs:
            doc_id = doc['id']
            self.docmap[doc_id] = doc
            self.__add_document(doc_id, f"{doc['title']} {doc['description']}")

    def save(self) -> None:
        cache_dir = Path(__file__).parent.parent.parent / 'cache' 
        if cache_dir.exists() is False:
            cache_dir.mkdir()

        with open(cache_dir / 'index.pkl', 'wb') as index_file:
            pickle.dump(self.index, index_file)

        with open(cache_dir / 'docmap.pkl', 'wb') as docmap_file:
            pickle.dump(self.docmap, docmap_file)

        with open(cache_dir / 'term_frequencies.pkl', 'wb') as freq_file:
            pickle.dump(self.term_frequencies, freq_file)

        with open(cache_dir / 'doc_lengths.pkl', 'wb') as freq_file:
            pickle.dump(self.doc_lengths, freq_file)

    def load(self) -> None:
        cache_dir = Path(__file__).parent.parent.parent / 'cache' 

        with open(cache_dir / 'index.pkl', 'rb') as index_file:
            self.index = pickle.load(index_file)

        with open(cache_dir / 'docmap.pkl', 'rb') as docmap_file:
            self.docmap = pickle.load(docmap_file)

        with open(cache_dir / 'term_frequencies.pkl', 'rb') as freq_file:
            self.term_frequencies = pickle.load(freq_file)

        with open(cache_dir / 'doc_lengths.pkl', 'rb') as freq_file:
            self.doc_lengths = pickle.load(freq_file)
