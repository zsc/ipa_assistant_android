import jieba
from typing import List

# Initialize jieba (lazy load usually, but we can explicit initialize if needed)
# jieba.initialize() 

def load_user_dict(path: str):
    jieba.load_userdict(path)

def add_word(word: str):
    jieba.add_word(word)

def segment(text: str) -> List[str]:
    """
    Segment Chinese text into words.
    """
    # cut_all=False is default
    return list(jieba.cut(text))
