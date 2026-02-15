from typing import List

def get_tone(pinyin: str) -> int:
    if pinyin and pinyin[-1].isdigit():
        return int(pinyin[-1])
    return 5 # Neutral

def set_tone(pinyin: str, new_tone: int) -> str:
    if pinyin and pinyin[-1].isdigit():
        return pinyin[:-1] + str(new_tone)
    return pinyin + str(new_tone)

def apply_sandhi(syllables: List[str]) -> List[str]:
    """
    Apply tone sandhi rules to a list of pinyin syllables.
    1. 3rd tone sandhi: 3+3 -> 2+3.
       (Iterative: 3 3 3 -> 2 2 3)
    2. bu4 + 4 -> bu2 + 4.
    3. yi1 rules.
    """
    if not syllables:
        return []
        
    result = syllables.copy()
    n = len(result)
    
    # We iterate from left to right? 
    # For 3 3 3:
    # Pair 0-1: 3 3 -> 2 3. Result: 2 3 3.
    # Pair 1-2: 3 3 -> 2 3. Result: 2 2 3.
    # Yes, left-to-right greedy usually works for 333->223.
    
    # However, standard mandarin sandhi for 333 is often grouping dependent.
    # But simplified rule: "Change all non-final 3s to 2s if followed by 3".
    
    for i in range(n - 1):
        curr = result[i]
        next_syl = result[i+1]
        
        curr_base = curr[:-1] if curr[-1].isdigit() else curr
        curr_tone = get_tone(curr)
        next_tone = get_tone(next_syl)
        
        # Rule 1: 3rd tone sandhi
        if curr_tone == 3 and next_tone == 3:
            result[i] = set_tone(curr, 2)
            continue # Processed this syllable
            
        # Rule 2: bu4
        if curr_base == "bu" and curr_tone == 4:
            if next_tone == 4:
                result[i] = set_tone(curr, 2)
            continue
            
        # Rule 3: yi1
        if curr_base == "yi" and (curr_tone == 1):
            # yi1 + 4 -> yi2
            if next_tone == 4:
                result[i] = set_tone(curr, 2)
            # yi1 + 1/2/3 -> yi4
            elif next_tone in [1, 2, 3]:
                result[i] = set_tone(curr, 4)
                
    return result
