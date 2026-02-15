from typing import List, Dict, Optional
from pathlib import Path
try:
    from pypinyin import pinyin, Style, load_phrases_dict
    HAS_PYPINYIN = True
except ImportError:
    HAS_PYPINYIN = False

from .lexicon_build import load_phrase_dict

class PinyinEngine:
    def __init__(self, phrase_dict_path: Optional[Path] = None, mode: str = "lexicon"):
        self.mode = mode
        self.lexicon: Dict[str, List[str]] = {}
        if phrase_dict_path:
            self.lexicon = load_phrase_dict(phrase_dict_path)
            
        # Hardcoded sample fallback for "Path A" demo without files
        self.lexicon["细说"] = ["xi4", "shuo1"]
        self.lexicon["整理"] = ["zheng3", "li3"]
        self.lexicon["数学"] = ["shu4", "xue2"]
        self.lexicon["最后"] = ["zui4", "hou4"]
        self.lexicon["要点"] = ["yao4", "dian3"]
        self.lexicon["表格"] = ["biao3", "ge2"]
        self.lexicon["为"] = ["wei2"]

        if self.mode == "pypinyin" and HAS_PYPINYIN:
            # Register lexicon to pypinyin
            # lexicon format: "phrase": ["py1", "py2"]
            # pypinyin format: "phrase": [["py1"], ["py2"]]
            pp_dict = {}
            for k, v in self.lexicon.items():
                pp_dict[k] = [[p] for p in v]
            load_phrases_dict(pp_dict)
        
    def get_pinyin(self, word: str) -> List[str]:
        """
        Get pinyin for a word (phrase).
        Returns list of tone3 strings.
        """
        if self.mode == "lexicon":
            # 1. Lexicon Lookup
            if word in self.lexicon:
                return self.lexicon[word]
                
            # 2. Fallback: Char by Char
            result = []
            for char in word:
                if char in self.lexicon:
                    result.extend(self.lexicon[char])
                    continue
                    
                # 3. Pypinyin Fallback
                if HAS_PYPINYIN:
                    # heteronym=False by default (takes first)
                    try:
                        py_res = pinyin(char, style=Style.TONE3, heteronym=False)
                        if py_res and py_res[0]:
                            result.append(py_res[0][0])
                        else:
                            result.append(char)
                    except:
                        result.append(char)
                else:
                    result.append(char) 
            return result
            
        elif self.mode == "pypinyin":
            if not HAS_PYPINYIN:
                # Fallback to simple logic if pypinyin missing
                return list(word) # Just return chars? Or fail.
            
            # Use pypinyin for the whole word
            # It should handle the user dicts we loaded
            py_res = pinyin(word, style=Style.TONE3, heteronym=False)
            # py_res is [[p1], [p2], ...]
            return [item[0] for item in py_res]
            
        return list(word)