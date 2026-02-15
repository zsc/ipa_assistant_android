from typing import List, Dict, Set, Optional
from pathlib import Path
from collections import defaultdict
import re
import csv

from .lexicon_build import load_phrase_dict

def get_toneless(pinyin: str) -> str:
    # "zhang3" -> "zhang"
    if pinyin and pinyin[-1].isdigit():
        return pinyin[:-1]
    return pinyin

def build_polyphone_table(phrase_dict_path: Path, output_path: Path):
    """
    Build polyphone table (tsv).
    Logic:
    1. Scan lexicon for chars with multiple readings.
    2. Collect examples.
    3. Write to TSV.
    """
    print(f"Loading lexicon from {phrase_dict_path}...")
    lexicon = load_phrase_dict(phrase_dict_path)
    
    # 1. Identify char -> set of readings
    char_readings: Dict[str, Set[str]] = defaultdict(set)
    # Also collect examples: char -> reading -> list of words
    char_reading_examples: Dict[str, Dict[str, List[str]]] = defaultdict(lambda: defaultdict(list))
    
    for phrase, pinyin_list in lexicon.items():
        if len(phrase) != len(pinyin_list):
            continue # Skip mismatch
            
        for i, char in enumerate(phrase):
            py = pinyin_list[i]
            char_readings[char].add(py)
            char_reading_examples[char][py].append(phrase)
            
    # 2. Filter for polyphones
    polyphones = []
    
    for char, readings in char_readings.items():
        if len(readings) > 1:
            polyphones.append(char)
            
    polyphones.sort()
    
    # 3. Write TSV
    print(f"Writing polyphones to {output_path}...")
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, delimiter='\t', lineterminator='\n')
        # Header
        writer.writerow(["char", "reading", "reading_toneless", "examples", "count"])
        
        for char in polyphones:
            readings = sorted(list(char_readings[char]))
            
            for reading in readings:
                toneless = get_toneless(reading)
                examples = char_reading_examples[char][reading]
                
                # Sort examples: Shortest first, then alphabetical
                examples.sort(key=lambda x: (len(x), x))
                
                # Take Top N (e.g. 10 for display)
                top_examples = examples[:10]
                example_str = ",".join(top_examples)
                
                count = len(examples)
                
                writer.writerow([char, reading, toneless, example_str, count])
                
    print(f"Done. Found {len(polyphones)} polyphonic characters.")

def inspect_polyphone(char: str, tsv_path: Path) -> List[Dict]:
    results = []
    if not tsv_path.exists():
        return results
        
    with open(tsv_path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        for row in reader:
            if row['char'] == char:
                results.append(row)
    return results
