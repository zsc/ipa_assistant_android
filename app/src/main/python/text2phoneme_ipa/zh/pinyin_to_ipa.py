import json
import os
from pathlib import Path
from .zh_ipa_normalize import normalize_zh_ipa
from .pinyin_ipa_rules import pinyin_base_to_ipa_with_spaces

# Chao tone letters
TONE_MAP = {
    '1': '˥˥',
    '2': '˧˥',
    '3': '˨˩˦',
    '4': '˥˩',
    '5': '', # Neutral (override via neutral_tone argument)
    '0': ''  # Neutral (override via neutral_tone argument)
}

# Minimal fallback map for the sample sentence and common words
FALLBACK_MAP = {
    'xi': 'ɕ i',
    'shuo': 'ʂ w o',
    'shu': 'ʂ u',
    'xue': 'ɕ ɥ e',
    'yong': 'j ʊ ŋ',
    'zheng': 'ʈʂ ə ŋ',
    'li': 'l i',
    'zui': 'ts w ei̯',
    'hou': 'x ou̯',
    'yao': 'j au̯',
    'dian': 't j ɛ n',
    'wei': 'w ei̯',
    'biao': 'p j au̯',
    'ge': 'k ɤ',
    'zhong': 'ʈʂ ʊ ŋ',
    'guo': 'k w o',
}

class PinyinToIPA:
    def __init__(self, map_path: Path):
        self.map = FALLBACK_MAP.copy()
        if map_path.exists():
            try:
                with open(map_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # The JSON might have keys like "shuo" (base) -> "ʂ w o"
                    # Or "shuo1" -> ...
                    # Spec says: "Use base key (without number)".
                    self.map.update(data)
            except Exception as e:
                print(f"Warning: Failed to load pinyin map from {map_path}: {e}")
        
    def convert(self, pinyin_tone3: str, style: str = "sample", neutral_tone: str = "") -> str:
        """
        Convert pinyin (e.g., "zheng3") to IPA (e.g., "ʈʂəŋ˨˩˦")
        """
        # 1. Split base and tone
        if not pinyin_tone3:
            return ""
            
        base = pinyin_tone3
        tone = "5" # Default neutral
        
        if pinyin_tone3[-1].isdigit():
            base = pinyin_tone3[:-1]
            tone = pinyin_tone3[-1]
            
        # 2. Lookup base
        ipa_raw = self.map.get(base)
        if ipa_raw is None:
            ipa_raw = pinyin_base_to_ipa_with_spaces(base) or base
        
        # 3. Normalize
        if style == "sample":
            ipa_norm = normalize_zh_ipa(ipa_raw)
        else:
            ipa_norm = ipa_raw.replace(" ", "")
            
        # 4. Append Tone
        if tone in {"5", "0"}:
            tone_suffix = neutral_tone
        else:
            tone_suffix = TONE_MAP.get(tone, "")
        
        return ipa_norm + tone_suffix
