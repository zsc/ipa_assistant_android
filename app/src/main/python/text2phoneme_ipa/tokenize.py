import re
from dataclasses import dataclass
from typing import List, Literal

TokenType = Literal["url", "zh_chunk", "en_word", "number", "symbol", "punct", "space"]

@dataclass
class Token:
    type: TokenType
    text: str

def tokenize(text: str) -> List[Token]:
    """
    Tokenize text into typed tokens.
    Priority: URL > Chinese > English > Number > Others
    """
    tokens = []
    
    # Regex patterns
    # URL: https?://[^\s，。！？；、】【（）()]+  (From spec)
    # Note: Added more punctuation exclusions to be safe if needed, but sticking to spec suggestion + common sense
    url_pattern = r'https?://[^\s，。！？；、】【（）()]+'
    
    # Chinese: [\u4E00-\u9FFF]+ (Extension A/B can be added if needed, but starting with basic range)
    zh_pattern = r'[\u4E00-\u9FFF]+'
    
    # English: [A-Za-z]+(?:'[A-Za-z]+)?
    en_pattern = r"[A-Za-z]+(?:'[A-Za-z]+)?"
    
    # Number: \d+(?:\.\d+)? (Simple number, or just \d+ as per spec "type='number' default raw")
    # Spec says "Digital/Math... type='number' default raw". 
    num_pattern = r'\d+(?:\.\d+)?'
    
    # Compile a master pattern? Or iterate?
    # Master pattern is usually faster and handles priority by order.
    
    # Order matters!
    master_pattern = re.compile(
        f'(?P<url>{url_pattern})|'
        f'(?P<zh_chunk>{zh_pattern})|'
        f'(?P<en_word>{en_pattern})|'
        f'(?P<number>{num_pattern})|'
        f'(?P<other>.)', 
        re.DOTALL
    )
    
    # Punctuation set (simplified)
    punct_set = set("，。！？；、】【（）(),.:;!?\"'")

    pos = 0
    while pos < len(text):
        match = master_pattern.match(text, pos)
        if not match:
            # Should not happen with dotall .
            break
        
        kind = match.lastgroup
        value = match.group(kind)
        
        if kind == "other":
            if value.isspace():
                # We can skip spaces or emit them. Spec says "Use single space connect tokens". 
                # We might want to ignore source spaces or treat them as delimiters.
                # Let's emit them as 'space' so caller can decide, or just ignore if we want to normalize later.
                # However, normalize() already collapsed spaces.
                # Let's skip spaces in the token stream to avoid " double spaces " in output.
                pass
            elif value in punct_set:
                tokens.append(Token("punct", value))
            else:
                tokens.append(Token("symbol", value))
        else:
            tokens.append(Token(kind, value)) # type: ignore
        
        pos = match.end()
        
    return tokens
