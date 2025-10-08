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
            data = load_data()
            matches = keyword_search(data, args.query)
            for i in range(len(matches)):
                print(f"{i+1}. {matches[i]['title']}")
        case "build":
            index = InvertedIndex()
            index.build(load_data()['movies'])
            index.save()
            print(f"First document for token 'merida' = {index.get_documents('merida')[0]}")
        case _:
            parser.print_help()

def load_data() -> dict[str, str]:
    data_path = Path(__file__).parent.parent / 'data/movies.json'
    with open(data_path) as data_file:
        data = json.load(data_file)
    return data

def keyword_search(data: dict[str, str], query: str):
    finds = [
        movie for movie in data['movies'] 
        if keyword_search_compare(query, movie['title'])
    ]
    return finds[:5]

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
