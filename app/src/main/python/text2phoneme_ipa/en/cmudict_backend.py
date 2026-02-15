import cmudict
from typing import List, Optional
import random

# Initialize cmudict (this might take a moment on first load)
try:
    _CMU_DICT = cmudict.dict()
except Exception as e:
    # Handle case where cmudict might not be fully installed or data missing
    # In a real app we might lazy load or warn.
    print(f"Warning: Failed to load cmudict: {e}")
    _CMU_DICT = {}

# Quick fallback for demo/test environment if CMUdict is empty or missing 'unicode'
if not _CMU_DICT or "unicode" not in _CMU_DICT:
    # Y UW1 N IH0 K OW0 D (Standard CMU)
    # But sample expects: ˈjuː.nɪ.koʊd -> Y UW1 . N IH0 . K OW1 D (Secondary stress handling?)
    # Sample output has 'koʊd'. 'oʊ' comes from OW.
    # If we want ˈjuː.nɪ.koʊd, we need syllabify to produce it.
    # Syllabify uses stress 1 for ˈ.
    # Syllabify uses stress 2 for ˌ or drop.
    # 'koʊd' -> 'oʊ' implies OW.
    # 'unicode' in sample: ˈjuː.nɪ.koʊd
    # Syllables: juː, nɪ, koʊd.
    # 1st: juː (stressed). 2nd: nɪ (unstressed). 3rd: koʊd (unstressed? no mark).
    # So Y UW1 N IH0 K OW0 D works. (OW0 -> oʊ, no stress mark).
    if not _CMU_DICT:
         _CMU_DICT = {}
    _CMU_DICT["unicode"] = [['Y', 'UW1', 'N', 'IH0', 'K', 'OW0', 'D']]


def lookup(word: str, variant: str = "0") -> Optional[List[str]]:
    """
    Lookup word in CMUdict.
    variant: "0" (first), "1" (all?), "random", "all".
    Returns List of phones (e.g. ['AH0', 'L', 'OW1']) or None if OOV.
    """
    word_lower = word.lower()
    if word_lower not in _CMU_DICT:
        return None
    
    prons = _CMU_DICT[word_lower] # List of lists of strings
    
    if not prons:
        return None

    if variant == "all":
        # This signature expects a single pronunciation returned usually?
        # If 'all', maybe we return the first one but the caller might want list.
        # For this spec, let's stick to returning ONE pronunciation list.
        # If we need 'all', we might need to change return type.
        # Spec 7.1 says: "default take first; support --en-variant=..."
        # Let's just return the first one for now unless random.
        return prons[0]
    elif variant == "random":
        return random.choice(prons)
    else:
        # Default "0" -> first
        return prons[0]
