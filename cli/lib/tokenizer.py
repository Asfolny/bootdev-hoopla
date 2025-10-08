from pathlib import Path
from string import punctuation
from nltk.stem import PorterStemmer

def tokenize(text: str) -> list[str]:
    punctrans = str.maketrans('', '', punctuation)
    text = text.lower().translate(punctrans).split()
    text = filter_stopwords(text)
    text = words_stem(text)
    return text
    
def filter_stopwords(to_be_stripped: list[str]) -> list[str]:
    stopwords_path = Path(__file__).parent.parent.parent / 'data/stopwords.txt'
    with open(stopwords_path) as stopwords_file:
        stopwords = stopwords_file.read().splitlines()
    return [word for word in to_be_stripped if word not in stopwords]

def words_stem(words: list[str]) -> list[str]:
    stemmer = PorterStemmer()
    return [stemmer.stem(word) for word in words]

