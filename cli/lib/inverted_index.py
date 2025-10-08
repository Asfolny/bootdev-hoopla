from .tokenizer import tokenize
import pickle
from pathlib import Path
from collections import Counter

class InvertedIndex():
    def __init__(self):
        self.index: dict[str, list[int]] = dict()
        self.docmap: dict[int, str] = dict()
        self.term_frequencies: dict[int, Counter[str]] = dict()

    def __add_document(self, doc_id: int, text: str) -> None:
        tokens = tokenize(text)
        for token in tokens:
            index = self.index.get(token, [])
            index.append(doc_id)
            self.index[token] = index

            counter = self.term_frequencies.get(doc_id, Counter())
            counter[token] = counter.get(token, 1)
            self.term_frequencies[doc_id] = counter

    def get_documents(self, term: str) -> list[int]:
        docs = self.index.get(term, [])
        docs.sort()
        return docs

    def get_tf(self, doc_id: int, term: str) -> int:
        return self.term_frequencies.get(doc_id, Counter())[term]

    def build(self, docs) -> None:
        doc_id = 0
        for doc in docs:
            doc_id += 1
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

    def load(self) -> None:
        cache_dir = Path(__file__).parent.parent.parent / 'cache' 

        with open(cache_dir / 'index.pkl', 'rb') as index_file:
            self.index = pickle.load(index_file)

        with open(cache_dir / 'docmap.pkl', 'rb') as docmap_file:
            self.docmap = pickle.load(docmap_file)

        with open(cache_dir / 'term_frequencies.pkl', 'rb') as freq_file:
            self.term_frequencies = pickle.load(freq_file)
