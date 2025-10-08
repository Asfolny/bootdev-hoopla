#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from string import punctuation
from nltk.stem import PorterStemmer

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

def keyword_search(data: dict[str, str], query: str):
    finds = [
        movie for movie in data['movies'] 
        if keyword_search_compare(query, movie['title'])
    ]
    return finds[:5]

def keyword_search_compare(query: str, name: str) -> bool:
    punctrans = str.maketrans('', '', punctuation)
    query_tokens = words_stem(filter_stopwords(query.lower().translate(punctrans).split()))
    name_tokens = words_stem(filter_stopwords(name.lower().translate(punctrans).split()))
    
    for query_token in query_tokens:
        for name_token in name_tokens:
            if query_token in name_token:
                return True
    return False

def filter_stopwords(to_be_stripped: list[str]) -> list[str]:
    stopwords_path = Path(__file__).parent.parent / 'data/stopwords.txt'
    with open(stopwords_path) as stopwords_file:
        stopwords = stopwords_file.read().splitlines()
    return [word for word in to_be_stripped if word not in stopwords]

def words_stem(words: list[str]) -> list[str]:
    stemmer = PorterStemmer()
    return [stemmer.stem(word) for word in words]


if __name__ == "__main__":
    main()
