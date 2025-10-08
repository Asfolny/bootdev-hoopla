from .tokenizer import tokenize
import pickle
from pathlib import Path

class InvertedIndex():
    def __init__(self):
        self.index = dict()
        self.docmap = dict()

    def __add_document(self, doc_id: int, text: str) -> None:
        tokens = tokenize(text)
        for token in tokens:
            index = self.index.get(token, [])
            index.append(doc_id)
            self.index[token] = index

    def get_documents(self, term: str) -> list[int]:
        docs = self.index.get(term, [])
        docs.sort()
        return docs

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

    def load(self) -> None:
        cache_dir = Path(__file__).parent.parent.parent / 'cache' 

        with open(cache_dir / 'index.pkl', 'rb') as index_file:
            self.index = pickle.load(index_file)

        with open(cache_dir / 'docmap.pkl', 'rb') as docmap_file:
            self.docmap = pickle.load(docmap_file)
