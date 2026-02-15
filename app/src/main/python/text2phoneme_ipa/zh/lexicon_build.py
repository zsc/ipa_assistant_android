from pathlib import Path
from typing import Dict, List

def load_phrase_dict(path: Path) -> Dict[str, List[str]]:
    """
    Load phrase-pinyin-data style dictionary.
    Format: "phrase: pinyin_with_spaces"
    E.g.: "中国人: zhong1 guo2 ren2"
    """
    lexicon = {}
    if not path.exists():
        return lexicon
        
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            
            parts = line.split(":")
            if len(parts) != 2:
                continue
                
            phrase = parts[0].strip()
            pinyin_str = parts[1].strip()
            
            # Pinyin is space separated
            pinyin_list = pinyin_str.split(" ")
            
            lexicon[phrase] = pinyin_list
            
    return lexicon
