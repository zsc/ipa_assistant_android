from typing import List, Union, Dict
from .config import Config
from .normalize import normalize
from .tokenize import tokenize, Token
from .zh import segment, pinyin_engine, tone_sandhi, pinyin_to_ipa
from .en import cmudict_backend, syllabify, arpabet_to_ipa

class Text2PhonemeIPA:
    def __init__(self, config: Config = None):
        self.config = config or Config()
        
        # Initialize engines
        self.zh_pinyin = pinyin_engine.PinyinEngine(
            self.config.PHRASE_DICT_PATH, 
            mode=self.config.zh_engine
        )
        self.zh_ipa = pinyin_to_ipa.PinyinToIPA(self.config.PINYIN_IPA_MAP_PATH)
        
        # Inject lexicon into jieba
        if self.zh_pinyin.lexicon:
            for word in self.zh_pinyin.lexicon:
                segment.add_word(word)

        # Load user dicts if configured (not implemented in config yet but place is here)
        
    def phonemize(self, text: str) -> Union[str, Dict]:
        # 1. Normalize
        norm_text = normalize(text)
        
        # 2. Tokenize
        tokens = tokenize(norm_text)
        
        output_tokens = []
        
        for t in tokens:
            ipa_res = t.text # Default fallback
            
            if t.type == "url":
                # Spec: Keep raw
                ipa_res = t.text
                
            elif t.type == "zh_chunk":
                # 3. Chinese pipeline
                # Segment
                words = segment.segment(t.text)
                
                chunk_ipa_parts = []
                for word in words:
                    # Pinyin
                    # TODO: handle tone sandhi cross-word? Config says default intra-word (in get_pinyin/tone_sandhi logic)
                    # Currently we do word-by-word sandhi
                    py_list = self.zh_pinyin.get_pinyin(word)
                    
                    if self.config.zh_tone_sandhi:
                        py_list = tone_sandhi.apply_sandhi(py_list)
                        
                    # Pinyin to IPA
                    # Spec 2.1: "Chinese token internal syllables directly concatenated"
                    word_ipa_parts = []
                    for py in py_list:
                        # Convert
                        # zh_ipa_style check
                        ipa = self.zh_ipa.convert(
                            py,
                            style=self.config.zh_ipa_style,
                            neutral_tone=self.config.zh_neutral_tone,
                        )
                        word_ipa_parts.append(ipa)
                        
                    chunk_ipa_parts.append("".join(word_ipa_parts))
                    
                # Join words with space?
                # Spec 2.1: "Connect tokens with single space".
                # A "zh_chunk" is a token in OUR tokenizer?
                # Wait, "zh_chunk" might contain multiple words.
                # If "zh_chunk" is "细说", segment -> ["细说"]. IPA -> "xi4shuo1".
                # If "zh_chunk" is "细说数学", segment -> ["细说", "数学"].
                # Should we space them?
                # Spec 2.1: "Use single space to connect tokens."
                # Does "token" mean the tokenizer's token or the semantic token?
                # Sample output: "xi...shuo... shu...xue..." (space between words).
                # Sample: "细说" -> "ɕi˥˩ʂwɔ˥˥" (joined).
                # Sample: "数学" -> "ʂu˥˩ɕɥɛ˧˥" (joined).
                # Sample: "细说 ... 数学" -> Space between them.
                # So yes, space between Chinese words.
                ipa_res = " ".join(chunk_ipa_parts)
                
            elif t.type == "en_word":
                # 4. English pipeline
                # Lookup
                # variant default 0
                phones = cmudict_backend.lookup(t.text)
                
                if phones:
                    # Syllabify
                    ipa_res = syllabify.syllabify_and_format(
                        phones, 
                        secondary_stress_action=self.config.en_secondary_stress
                    )
                else:
                    # OOV
                    if self.config.en_oov == "keep":
                        ipa_res = t.text
                    elif self.config.en_oov == "drop":
                        ipa_res = ""
                    elif self.config.en_oov == "g2p_en":
                        # Not implemented fallback
                        ipa_res = t.text 
            
            elif t.type == "number":
                ipa_res = t.text
            
            elif t.type == "punct":
                if not self.config.keep_punct:
                    continue # Skip
                ipa_res = t.text
                
            elif t.type == "symbol":
                ipa_res = t.text
                
            # Add to result
            if ipa_res:
                output_tokens.append({
                    "type": t.type,
                    "raw": t.text,
                    "ipa": ipa_res
                })
                
        # Format output
        plain_output = " ".join([t["ipa"] for t in output_tokens])
        
        return plain_output

def phonemize(text: str, **kwargs) -> str:
    # Quick helper
    cfg = Config()
    # Update config from kwargs
    for k, v in kwargs.items():
        if hasattr(cfg, k):
            setattr(cfg, k, v)
            
    t2p = Text2PhonemeIPA(cfg)
    return t2p.phonemize(text)
