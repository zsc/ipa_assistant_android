"""
Rule-based Pinyin(base) -> IPA mapping.

This module encodes the compositional rules described in `IPA.md`:
- initials -> IPA
- finals -> IPA
- orthography rules (y/w zero-initial, j/q/x + u == ü, iu/ui/un abbreviations)

Output format is a space-separated IPA segment string (compatible with
`zh_ipa_normalize.normalize_zh_ipa`).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple


_INITIALS_ORDERED: List[str] = [
    # 2-letter initials first
    "zh",
    "ch",
    "sh",
    # 1-letter initials
    "b",
    "p",
    "m",
    "f",
    "d",
    "t",
    "n",
    "l",
    "g",
    "k",
    "h",
    "j",
    "q",
    "x",
    "r",
    "z",
    "c",
    "s",
]

_INITIAL_TO_IPA: Dict[str, List[str]] = {
    "": [],
    "b": ["p"],
    "p": ["pʰ"],
    "m": ["m"],
    "f": ["f"],
    "d": ["t"],
    "t": ["tʰ"],
    "n": ["n"],
    "l": ["l"],
    "g": ["k"],
    "k": ["kʰ"],
    "h": ["x"],
    "j": ["tɕ"],
    "q": ["tɕʰ"],
    "x": ["ɕ"],
    "zh": ["ʈʂ"],
    "ch": ["ʈʂʰ"],
    "sh": ["ʂ"],
    "r": ["ʐ"],
    "z": ["t", "s"],
    "c": ["t", "sʰ"],
    "s": ["s"],
    # w/y are handled via orthography rules
    "w": ["w"],
}

_FINAL_TO_IPA: Dict[str, List[str]] = {
    # Simple finals
    "a": ["a"],
    "ai": ["a", "i̯"],
    "an": ["a", "n"],
    "ang": ["a", "ŋ"],
    "ao": ["a", "u̯"],
    "e": ["ɤ"],
    "ei": ["e", "i̯"],
    "en": ["ə", "n"],
    "eng": ["ə", "ŋ"],
    "er": ["a", "ɻ"],
    "o": ["o"],
    "ou": ["o", "u̯"],
    "u": ["u"],
    # i- series
    "i": ["i"],
    "ia": ["j", "a"],
    "ie": ["j", "e"],
    "iao": ["j", "a", "u̯"],
    "iu": ["j", "o", "u̯"],  # iou -> iu
    "ian": ["j", "ɛ", "n"],
    "iang": ["j", "a", "ŋ"],
    "in": ["i", "n"],
    "ing": ["i", "ŋ"],
    "iong": ["j", "ʊ", "ŋ"],
    # u- series
    "ua": ["w", "a"],
    "uo": ["w", "o"],
    "uai": ["w", "a", "i̯"],
    "ui": ["w", "e", "i̯"],  # uei -> ui
    "uan": ["w", "a", "n"],
    "uang": ["w", "a", "ŋ"],
    "un": ["w", "ə", "n"],  # uen -> un
    "ong": ["ʊ", "ŋ"],
    # ü- series (pypinyin uses 'v' for ü)
    "v": ["y"],
    "ve": ["ɥ", "e"],
    "van": ["ɥ", "ɛ", "n"],
    "vn": ["ɥ", "i", "n"],
    # rare spelling (yo)
    "io": ["j", "o"],
}


def _split_initial_final(base: str) -> Tuple[str, str]:
    for ini in _INITIALS_ORDERED:
        if base.startswith(ini):
            return ini, base[len(ini) :]
    return "", base


def _normalize_umlaut_spelling(initial: str, final: str) -> str:
    # j/q/x + u == ü  (ju/jue/juan/jun)
    if initial in {"j", "q", "x"} and final.startswith("u"):
        if final == "u":
            return "v"
        if final == "ue":
            return "ve"
        if final == "uan":
            return "van"
        if final == "un":
            return "vn"
        # Best-effort fallback (should be rare)
        return "v" + final[1:]
    return final


def pinyin_base_to_ipa_with_spaces(base: str) -> Optional[str]:
    """
    Convert a toneless pinyin syllable (e.g. 'zheng', 'xue', 'yun', 'lv')
    into a space-separated IPA segment string.
    Returns None if the syllable cannot be parsed.
    """
    if not base:
        return None

    b = base.strip().lower()
    b = b.replace("u:", "v").replace("ü", "v")

    # w- zero-initial spelling: wu == u
    if b == "wu":
        return "u"

    # y- zero-initial spelling special-cases
    if b in {"yi", "yin", "ying"}:
        # yi -> i ; yin -> in ; ying -> ing
        final = {"yi": "i", "yin": "in", "ying": "ing"}[b]
        ipa_final = _FINAL_TO_IPA.get(final)
        if not ipa_final:
            return None
        return " ".join(ipa_final)

    if b in {"yu", "yue", "yuan", "yun"}:
        final = {"yu": "v", "yue": "ve", "yuan": "van", "yun": "vn"}[b]
        ipa_final = _FINAL_TO_IPA.get(final)
        if not ipa_final:
            return None
        return " ".join(ipa_final)

    # y- i-medial series (ya/ye/yao/you/yan/yang/yong/yo)
    if b.startswith("y"):
        y_map = {
            "ya": "ia",
            "ye": "ie",
            "yao": "iao",
            "you": "iu",
            "yan": "ian",
            "yang": "iang",
            "yong": "iong",
            "yo": "io",
        }
        final = y_map.get(b)
        if not final:
            return None
        ipa_final = _FINAL_TO_IPA.get(final)
        if not ipa_final:
            return None
        return " ".join(ipa_final)

    # w- forms: treat w as an initial (wa/wo/wai/wei/wan/wang/wen/weng)
    if b.startswith("w"):
        initial = "w"
        final = b[1:]
        ipa_initial = _INITIAL_TO_IPA.get(initial)
        ipa_final = _FINAL_TO_IPA.get(final)
        if ipa_initial is None or not ipa_final:
            return None
        return " ".join(ipa_initial + ipa_final)

    initial, final = _split_initial_final(b)
    if not final:
        return None

    # Orthography normalization
    final = _normalize_umlaut_spelling(initial, final)
    if final == "o" and initial in {"b", "p", "m", "f"}:
        final = "uo"

    # Special apical/retroflex 'i' in zhi/chi/shi/ri/zi/ci/si
    if final == "i" and b in {"zhi", "chi", "shi", "ri", "zi", "ci", "si"}:
        ipa_final = ["ɨ"]
    else:
        ipa_final = _FINAL_TO_IPA.get(final)
        if not ipa_final:
            return None

    ipa_initial = _INITIAL_TO_IPA.get(initial)
    if ipa_initial is None:
        return None

    return " ".join(ipa_initial + ipa_final)

