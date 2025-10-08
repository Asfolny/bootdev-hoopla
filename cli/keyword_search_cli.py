#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from lib.tokenizer import tokenize
from lib.inverted_index import InvertedIndex, BM25_K1, BM25_B

def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("build", help="Build inverted index")

    tf_parser = subparsers.add_parser("tf", help="Find term frequency by document id")
    tf_parser.add_argument("doc_id", help="Document ID, must be integer")
    tf_parser.add_argument("term", help="The term to look for")

    idf_parser = subparsers.add_parser("idf", help="Calculate the IDF value for term")
    idf_parser.add_argument("term", help="The term to look for")

    bm25idf_parser = subparsers.add_parser("bm25idf", help="Calculate the IDF value for term using BM25")
    bm25idf_parser.add_argument("term", help="The term to look for")

    bm25tf_parser = subparsers.add_parser("bm25tf", help="Calculate the TF value for term using BM25 improvemnts")
    bm25tf_parser.add_argument("doc_id", help="Document ID, must be integer")
    bm25tf_parser.add_argument("term", help="The term to look for")
    bm25tf_parser.add_argument("k1", type=float, nargs="?", default=BM25_K1, help="K1 BM25 modifier")
    bm25tf_parser.add_argument("b", type=float, nargs="?", default=BM25_B, help="BM25 length normalization modifier")

    tfidf_parser = subparsers.add_parser("tfidf", help="Find TF-IDF value for document and term")
    tfidf_parser.add_argument("doc_id", help="Document ID, must be integer")
    tfidf_parser.add_argument("term", help="The term to look for")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    bm25search_parser = subparsers.add_parser("bm25search", help="Search movies using full BM25 scoring")
    bm25search_parser.add_argument("query", type=str, help="Search query")

    args = parser.parse_args()
    index = InvertedIndex()

    match args.command:
        case "search":
            index.load()
            matches = keyword_search(index, args.query)
            for doc_id in matches:
                print(f"{doc_id}. {index.docmap[doc_id]['title']}")

        case "build":
            index.build(load_data()['movies'])
            index.save()

        case "tf":
            index.load()
            tf = index.get_tf(int(args.doc_id), args.term)
            print(f"{args.term} in {args.doc_id} was found {tf} time(s)")

        case "idf":
            index.load()
            idf = index.get_idf(args.term)
            print(f"Inverse document frequency of '{args.term}': {idf:.2f}")

        case "tfidf":
            index.load()
            tf_idf = index.tf_idf(int(args.doc_id), args.term)
            print(f"TF-IDF score of '{args.term}' in document '{args.doc_id}': {tf_idf:.2f}")

        case "bm25idf":
            index.load()
            bm25idf = index.get_bm25_idf(args.term)
            print(f"BM25 IDF score of '{args.term}': {bm25idf:.2f}")

        case "bm25tf":
            index.load()
            bm25tf = index.get_bm25_tf(int(args.doc_id), args.term, args.k1, args.b)
            print(f"BM25 TF score of '{args.term}' in document '{args.doc_id}': {bm25tf:.2f}")
        
        case "bm25search":
            index.load()
            print("Searching for:", args.query)
            results = index.bm25_search(args.query)
            for i, res in enumerate(results, 1):
                print(f"{i}. ({res['id']}) {res['title']} - Score: {res['score']:.2f}")

        case _:
            parser.print_help()

def load_data() -> dict[str, str]:
    data_path = Path(__file__).parent.parent / 'data/movies.json'
    with open(data_path) as data_file:
        data = json.load(data_file)
    return data

def keyword_search(index: InvertedIndex, query: str):
    res = []

    for token in tokenize(query):
        docs = index.get_documents(token)

        if len(docs) >= 5:
            return docs[:5]
        res = res + docs

        if len(res) >= 5:
            return res[:5]

    return res[:5]

def keyword_search_compare(query: str, name: str) -> bool:
    query_tokens = tokenize(query)
    name_tokens = tokenize(name)
    
    for query_token in query_tokens:
        for name_token in name_tokens:
            if query_token in name_token:
                return True
    return False


if __name__ == "__main__":
    main()
