def normalize_zh_ipa(ipa_with_spaces: str) -> str:
    """
    Normalize Chinese IPA to match sample output style.
    1. Remove spaces.
    2. Normalize diphthongs.
    3. Handle 'uo' -> 'wɔ'.
    4. Handle 'ue' -> 'ɥɛ'.
    5. Normalize ü-series 'ɥi' -> 'y'.
    """
    # 1. Remove spaces
    ipa = ipa_with_spaces.replace(" ", "")

    # 1.1 ü-series: ɥi -> y  (e.g. yun -> yn, jun -> tɕyn)
    ipa = ipa.replace("ɥi", "y")
    
    # 2. Diphthongs
    # ai̯ -> aɪ
    ipa = ipa.replace("ai̯", "aɪ")
    # ei̯ -> eɪ
    ipa = ipa.replace("ei̯", "eɪ")
    # au̯ -> aʊ
    ipa = ipa.replace("au̯", "aʊ")
    # ou̯ -> oʊ
    ipa = ipa.replace("ou̯", "oʊ")
    
    # 3. uo -> wɔ (This is tricky, it depends on context, but map usually gives 'wo' or 'w o')
    # If the map gave 'ʂ w o', we stripped to 'ʂwo'.
    # Spec says: "uo series: end 'wo' -> 'wɔ'"
    # We should match 'wo' at the end of the string (since it's per syllable).
    if ipa.endswith("wo"):
        ipa = ipa[:-2] + "wɔ"
        
    # 4. ue -> ɥɛ
    # Usually 'xue' map gives 'ɕ y e' -> 'ɕye' or 'ɕɥe'
    # Spec says: "ue (actual üe): ɥe -> ɥɛ"
    ipa = ipa.replace("ɥe", "ɥɛ")
    
    return ipa
