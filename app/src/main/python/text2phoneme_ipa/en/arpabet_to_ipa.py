"""
ARPAbet to IPA mapping.
Based on common mappings (e.g., standard Wikipedia/Wiktionary or common linguist usage).
"""

ARPABET_TO_IPA = {
    # Consonants
    'P': 'p', 'B': 'b', 'T': 't', 'D': 'd', 'K': 'k', 'G': 'g',
    'M': 'm', 'N': 'n', 'NG': 'ŋ',
    'F': 'f', 'V': 'v', 'TH': 'θ', 'DH': 'ð', 'S': 's', 'Z': 'z',
    'SH': 'ʃ', 'ZH': 'ʒ',
    'CH': 'tʃ', 'JH': 'dʒ',
    'L': 'l', 'R': 'r', 'Y': 'j', 'W': 'w', 'HH': 'h',

    # Vowels (Monophthongs & Diphthongs)
    # Using Spec examples + standard extensions
    'AA': 'ɑ',   # odd
    'AE': 'æ',   # at
    'AH': 'ʌ',   # hut (stressed), often ə (unstressed) handled by stress logic? 
                 # Spec says: "AH->ʌ(or ə), AX->ə". CMUdict often uses AH0 for schwa.
    'AO': 'ɔ',   # ought
    'AW': 'aʊ',  # cow
    'AY': 'aɪ',  # hide
    'EH': 'ɛ',   # Ed
    'ER': 'ɝ',   # hurt (stressed), ɚ (unstressed)
    'EY': 'eɪ',  # ate
    'IH': 'ɪ',   # it
    'IY': 'iː',  # eat
    'OW': 'oʊ',  # oat
    'OY': 'ɔɪ',  # toy
    'UH': 'ʊ',   # hood
    'UW': 'uː',  # two
}

def get_ipa(arpabet_phone: str) -> str:
    # Remove stress digit if present for lookup
    phone = ''.join([c for c in arpabet_phone if not c.isdigit()])
    return ARPABET_TO_IPA.get(phone, phone) 
