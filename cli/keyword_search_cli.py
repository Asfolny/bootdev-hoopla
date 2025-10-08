#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from string import punctuation

def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    search_parser = subparsers.add_parser("search", help="Search movies using BM25")
    search_parser.add_argument("query", type=str, help="Search query")

    args = parser.parse_args()

    match args.command:
        case "search":
            data = load_data()
            matches = keyword_search(data, args.query)
            for i in range(len(matches)):
                print(f"{i+1}. {matches[i]['title']}")
        case _:
            parser.print_help()

def load_data() -> dict[str, str]:
    data_path = Path(__file__).parent.parent / 'data/movies.json'
    with open(data_path) as data_file:
        data = json.load(data_file)
    return data

def keyword_search(data: dict[str, str], query):
    punctrans = str.maketrans('', '', punctuation)
    finds = [
        movie for movie in data['movies'] 
        if query.lower().translate(punctrans) in movie['title'].lower().translate(punctrans)
    ]
    return finds[:5]

if __name__ == "__main__":
    main()
