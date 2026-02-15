from typing import List
from .arpabet_to_ipa import get_ipa

def is_vowel(phone: str) -> bool:
    # Vowels in CMUdict end with a digit (0, 1, 2)
    return phone[-1].isdigit()

def syllabify_and_format(phones: List[str], secondary_stress_action: str = "drop") -> str:
    """
    Syllabify ARPAbet phones and convert to IPA.
    secondary_stress_action: 'keep' (ˌ) or 'drop' (ignore).
    """
    
    # 1. Identify Nuclei indices
    nuclei_indices = [i for i, p in enumerate(phones) if is_vowel(p)]
    
    if not nuclei_indices:
        # No vowels? Just output consonants mapped to IPA
        return "".join([get_ipa(p) for p in phones])
    
    syllables = []
    
    # 2. Grouping
    # Start of first syllable is 0
    # End of first syllable?
    # Strategy: 
    #   - Everything before first vowel belongs to first syllable.
    #   - Between vowel V1 and V2: Assign consonants to V2 (Onset Maximization).
    #   - Everything after last vowel belongs to last syllable.
    
    # Syllable structure: {'stress': int, 'ipa_parts': []}
    
    # Boundary indices between syllables (in terms of phone list)
    # boundary[i] is the starting index of syllable i+1 (and end of syllable i)
    boundaries = []
    
    for k in range(len(nuclei_indices) - 1):
        v1_idx = nuclei_indices[k]
        v2_idx = nuclei_indices[k+1]
        
        # Consonants between v1 and v2
        # Range (v1_idx + 1) to (v2_idx - 1)
        # Maximal Onset: All go to v2
        # So boundary is v1_idx + 1
        boundaries.append(v1_idx + 1)
        
    # Construct syllables
    syllable_objects = []
    
    # Start of current syllable
    start = 0
    
    for i in range(len(nuclei_indices)):
        # End of current syllable
        if i < len(boundaries):
            end = boundaries[i]
        else:
            end = len(phones)
            
        chunk = phones[start:end]
        
        # Determine stress from the vowel in this chunk
        # The vowel is at nuclei_indices[i] - start (relative index)
        # But we just need to find the phone with digit in this chunk
        stress = 0
        for p in chunk:
            if p[-1].isdigit():
                stress = int(p[-1])
                break
        
        # Convert chunk to IPA
        ipa_chunk = ""
        for p in chunk:
            ipa_char = get_ipa(p)
            # Special handling for AH/ER based on stress? 
            # Spec 7.3: AH->ʌ or ə.
            #   Let's refine get_ipa if possible, or handle here.
            #   For now simple map.
            ipa_chunk += ipa_char
            
        syllable_objects.append({'stress': stress, 'ipa': ipa_chunk})
        
        start = end
        
    # 3. Format Output
    output_parts = []
    for syl in syllable_objects:
        prefix = ""
        if syl['stress'] == 1:
            prefix = "ˈ"
        elif syl['stress'] == 2:
            if secondary_stress_action == "keep":
                prefix = "ˌ"
            # else drop
        
        output_parts.append(prefix + syl['ipa'])
        
    return ".".join(output_parts)
