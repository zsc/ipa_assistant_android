from dataclasses import dataclass
from pathlib import Path
import os

@dataclass
class Config:
    zh_engine: str = "lexicon"  # "lexicon" or "pypinyin"
    zh_tone_sandhi: bool = True
    zh_ipa_style: str = "sample"  # "sample" or "raw"
    zh_neutral_tone: str = ""  # Default empty for neutral tone
    en_oov: str = "keep"  # "keep", "g2p_en", "drop"
    en_secondary_stress: str = "drop" # "keep" or "drop"
    keep_punct: bool = False
    
    # Paths
    RESOURCE_DIR = Path(__file__).parent / "resources"
    PHRASE_DICT_PATH = RESOURCE_DIR / "large_pinyin.txt"
    POLYPHONE_TSV_PATH = RESOURCE_DIR / "polyphones.tsv"
    PINYIN_IPA_MAP_PATH = RESOURCE_DIR / "pinyin_ipa_map.json"
