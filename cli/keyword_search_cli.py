#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from lib.tokenizer import tokenize
from lib.inverted_index import InvertedIndex

def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("build", help="Build inverted index")
    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    args = parser.parse_args()

    match args.command:
        case "search":
            index = InvertedIndex()
            index.load()
            matches = keyword_search(index, args.query)
            for doc_id in matches:
                print(f"{doc_id}. {index.docmap[doc_id]['title']}")
        case "build":
            index = InvertedIndex()
            index.build(load_data()['movies'])
            index.save()
        case _:
            parser.print_help()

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
