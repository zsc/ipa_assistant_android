import unicodedata
import re

def normalize(text: str) -> str:
    """
    Normalize text:
    1. Unicode NFKC normalization
    2. Collapse whitespace (but keep newlines if needed, though spec says 'single space connect tokens', 
       so usually we treat input as one line or preserve structure? 
       Spec 2.1 says: 'Use single space to connect tokens'. 
       So we probably want to collapse all whitespace to single spaces eventually, 
       but normalize might just clean up weird unicode chars.)
    3. Preserve Unicode math symbols (NFKC might decompose some, but usually safe for math symbols)
    """
    # NFKC is generally good, but check if it breaks specific math symbols required.
    # For now, use NFC to preserve fullwidth punctuation (like '，') so regex can split URLs correctly.
    text = unicodedata.normalize('NFC', text)
    
    # Replace various whitespace with standard space, but maybe handle newlines differently?
    # For 'phonemize', usually we process text stream. 
    # Let's replace all whitespace sequence with single space for simplicity as per "plain output" spec.
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()
