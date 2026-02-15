import json
from typing import Any, Dict, List, Optional

from text2phoneme_ipa import Config, Text2PhonemeIPA


_t2p: Optional[Text2PhonemeIPA] = None


def _get_t2p() -> Text2PhonemeIPA:
    global _t2p
    if _t2p is None:
        _t2p = Text2PhonemeIPA(Config())
    return _t2p


def phonemize_sentences(sentences_json: str) -> str:
    """
    Args:
        sentences_json: JSON array of sentence strings.

    Returns:
        JSON array: [{"source": "...", "ipa": "..."}, ...]
    """
    try:
        sentences = json.loads(sentences_json)
        if not isinstance(sentences, list):
            raise TypeError("sentences_json must be a JSON array")
    except Exception as e:
        return json.dumps({"error": f"Invalid input: {e}"}, ensure_ascii=False)

    t2p = _get_t2p()
    results: List[Dict[str, Any]] = []

    for s in sentences:
        if not isinstance(s, str):
            continue
        source = s.strip()
        if not source:
            continue
        ipa = t2p.phonemize(source)
        results.append({"source": source, "ipa": ipa})

    return json.dumps(results, ensure_ascii=False)
